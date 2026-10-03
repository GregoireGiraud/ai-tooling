"""Execute distributed client commands from relocated packages without network access."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/git-workflow'
SPEC = importlib.util.spec_from_file_location('marketplaces', ROOT / 'scripts/validate-marketplaces.py')
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
EXPORT_SPEC = importlib.util.spec_from_file_location('vscode_export', ROOT / 'scripts/prepare-vscode-plugin.py')
exporter = importlib.util.module_from_spec(EXPORT_SPEC)
EXPORT_SPEC.loader.exec_module(exporter)


class ClientHookTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='hook contracts ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.plugin = self.root / 'installed plugin with spaces'
        shutil.copytree(PLUGIN, self.plugin, symlinks=True)
        self.repo = self.root / 'workspace repository'
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.repo)], check=True)

    def command(self, client, plugin=None):
        plugin = plugin or self.plugin
        path = {'Claude': 'hooks/hooks.json', 'Copilot': 'com.github.copilot/hooks/hooks.json', 'Codex': 'com.openai/hooks.json'}[client]
        config = json.loads((plugin / path).read_text())
        if client == 'Copilot':
            return config['hooks']['sessionStart'][0]['bash']
        return config['hooks']['SessionStart'][0]['hooks'][0]['command']

    def execute(self, client, plugin=None, file_input=False):
        plugin = plugin or self.plugin
        env = dict(os.environ)
        for name in ('PLUGIN_ROOT', 'CLAUDE_PLUGIN_ROOT'):
            env.pop(name, None)
        env['CLAUDE_PLUGIN_ROOT' if client == 'Claude' else 'PLUGIN_ROOT'] = str(plugin)
        command = self.command(client, plugin)
        payload = json.dumps({'cwd': str(self.repo)})
        kwargs = {'input': payload}
        with tempfile.TemporaryFile(mode='w+') as stream:
            if file_input:
                stream.write(payload)
                stream.seek(0)
                kwargs = {'stdin': stream}
            result = subprocess.run(['bash', '-c', command], cwd=self.root, env=env, text=True,
                                    capture_output=True, timeout=10, **kwargs)
        self.assertEqual(0, result.returncode, result.stderr)
        output = json.loads(result.stdout)
        context = output['hookSpecificOutput']['additionalContext']
        self.assertEqual('SessionStart', output['hookSpecificOutput']['hookEventName'])
        self.assertIn('workspace repository is on branch main', context)
        self.assertIn('1 repository detected.', context)
        if client == 'Copilot':
            self.assertEqual(context, output['additionalContext'])
        self.assertEqual('', result.stderr)

    def test_relocated_commands_for_all_clients(self):
        for client in ('Claude', 'Copilot', 'Codex'):
            with self.subTest(client=client):
                validator.validate_hook_command(self.plugin, self.command(client), client)
                self.execute(client)

    def test_regular_file_stdin(self):
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.root / 'decoy')], check=True)
        self.execute('Claude', file_input=True)

    def test_invalid_root_commands_are_rejected(self):
        for client in ('Claude', 'Copilot', 'Codex'):
            variable = 'CLAUDE_PLUGIN_ROOT' if client == 'Claude' else 'PLUGIN_ROOT'
            other = 'PLUGIN_ROOT' if client == 'Claude' else 'CLAUDE_PLUGIN_ROOT'
            for command in (
                f'bash "${{{other}}}/hooks/bash/git-repo-status.sh"',
                'bash "/tmp/cache/git-workflow/hooks/bash/git-repo-status.sh"',
                'bash "hooks/bash/git-repo-status.sh"',
                f'bash "${{{variable}}}/hooks/bash/missing.sh"',
                f'bash ${{{variable}}}/hooks/bash/git-repo-status.sh',
                f"bash '${{{variable}}}/hooks/bash/git-repo-status.sh'",
            ):
                with self.subTest(client=client, command=command):
                    with self.assertRaises(ValueError):
                        validator.validate_hook_command(self.plugin, command, client)

    def test_vscode_export_uses_claude_discovery_and_same_script(self):
        destination = self.root / 'VS Code compatibility plugin'
        exporter.export_plugin(destination)
        self.assertFalse((destination / 'plugin.json').exists())
        manifest = destination / '.claude-plugin/plugin.json'
        self.assertFalse(manifest.is_symlink())
        self.assertEqual('git-workflow', json.loads(manifest.read_text())['name'])
        self.assertEqual((PLUGIN / 'hooks/bash/git-repo-status.sh').read_bytes(),
                         (destination / 'hooks/bash/git-repo-status.sh').read_bytes())
        self.execute('Claude', destination)
        with self.assertRaises(ValueError):
            exporter.export_plugin(destination)


class VSCodeRuntimeCheckTest(unittest.TestCase):
    def test_runtime_diagnostics_distinguish_defect_and_unknown_format(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory) / 'runtime.js'
            for descriptor, expected in (
                ('{format:3,manifestPath:"plugin.json",componentPaths:{hooks:`${ns}/hooks`},pluginRootTokens:[],pluginRootEnvVars:[]}', 1),
                ('{format:3,manifestPath:"plugin.json",pluginRootTokens:["${PLUGIN_ROOT}"],pluginRootEnvVars:["PLUGIN_ROOT"]}', 0),
                ('{format:3,manifestPath:"plugin.json",pluginRootTokens:[],pluginRootEnvVars:[],hookPluginRoot:rootToken,parseHooks() {}}', 0),
                ('unrecognized bundle', 2),
            ):
                with self.subTest(descriptor=descriptor):
                    bundle.write_text(descriptor)
                    result = subprocess.run(['python3', str(ROOT / 'scripts/check-vscode-hook-runtime.py'), str(bundle)],
                                            capture_output=True, text=True, check=False)
                    self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
