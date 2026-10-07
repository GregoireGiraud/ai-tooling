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

    def test_copilot_converts_windows_root_for_wsl(self):
        bin_dir = self.root / 'bin'
        bin_dir.mkdir()
        fake = bin_dir / 'wslpath'
        fake.write_text(f'#!/usr/bin/env bash\n[[ "$1 $2" == "-u C:\\Users\\me\\plugin" ]] && printf %s "{self.plugin}"\n')
        fake.chmod(0o755)
        env = dict(os.environ, PLUGIN_ROOT='C:\\Users\\me\\plugin', PATH=f"{bin_dir}:{os.environ['PATH']}")
        result = subprocess.run(['bash', '-c', self.command('Copilot')], cwd=self.root, env=env, text=True,
                                input=json.dumps({'cwd': str(self.repo)}), capture_output=True, timeout=10)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('workspace repository is on branch main', json.loads(result.stdout)['additionalContext'])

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

    def test_shared_hook_has_lf_checkout_policy(self):
        script = 'plugins/git-workflow/hooks/bash/git-repo-status.sh'
        result = subprocess.run(
            ['git', 'check-attr', 'eol', '--', script],
            cwd=ROOT,
            check=True,
            text=True,
            capture_output=True,
        )
        self.assertEqual(f'{script}: eol: lf\n', result.stdout)
