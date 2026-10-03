"""Exercise the published package contract through the validation entry point."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


REPOSITORY = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("marketplaces", REPOSITORY / "scripts/validate-marketplaces.py")
marketplaces = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(marketplaces)


class MarketplaceContractTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.plugin = self.root / "plugins/example"
        self.manifest = self.plugin / "plugin.json"
        self.shared_catalog = self.root / ".github/plugin/marketplace.json"
        self.codex_catalog = self.root / ".agents/plugins/marketplace.json"
        self.claude_catalog = self.root / ".claude-plugin/marketplace.json"
        self.write_json(self.manifest, {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
            "name": "example",
            "version": "1.0.0",
        })
        self.write_json(self.shared_catalog, {
            "name": "example",
            "metadata": {"version": "1.0.0"},
            "plugins": [{"name": "example", "source": "./plugins/example"}],
        })
        self.write_json(self.codex_catalog, {
            "name": "example",
            "plugins": [{"name": "example", "source": {"source": "local", "path": "./plugins/example"}}],
        })
        self.claude_catalog.parent.mkdir()
        self.claude_catalog.symlink_to("../.github/plugin/marketplace.json")
        (self.plugin / ".claude-plugin").mkdir()
        (self.plugin / ".claude-plugin/plugin.json").symlink_to("../plugin.json")
        (self.plugin / "README.md").write_text("**Version: 1.0.0**\n")
        (self.plugin / "skills/example").mkdir(parents=True)
        (self.plugin / "skills/example/SKILL.md").write_text("---\nname: example\ndescription: Example workflow.\n---\n")
        self.patcher = patch.multiple(marketplaces,
            ROOT=self.root, PLUGINS_ROOT=self.root / "plugins",
            COPILOT_MARKETPLACE=self.shared_catalog, CODEX_MARKETPLACE=self.codex_catalog,
            CLAUDE_MARKETPLACE=self.claude_catalog,
        )
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def write_json(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def update_manifest(self, **fields):
        self.write_json(self.manifest, {**json.loads(self.manifest.read_text()), **fields})

    def validate(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
            result = marketplaces.main()
        return result, errors.getvalue()

    def test_portable_package_needs_no_legacy_discovery_fields(self):
        self.assertEqual((0, ""), self.validate())

    def test_legacy_skill_path_cannot_return_to_portable_manifest(self):
        self.update_manifest(skills="./skills/")
        result, error = self.validate()
        self.assertEqual(1, result)
        self.assertIn("Additional properties", error)

    def test_unsupported_schema_is_rejected(self):
        self.update_manifest(**{"$schema": "https://example.com/plugin.schema.json"})
        self.assertEqual(1, self.validate()[0])

    def test_redundant_codex_manifest_is_rejected(self):
        self.write_json(self.plugin / ".codex-plugin/plugin.json", {"name": "example"})
        self.assertIn("redundant Codex", self.validate()[1])

    def test_duplicate_catalog_entries_are_rejected(self):
        for path in (self.shared_catalog, self.codex_catalog):
            catalog = json.loads(path.read_text())
            catalog["plugins"] *= 2
            self.write_json(path, catalog)
        self.assertIn("unique strings", self.validate()[1])

    def test_skill_cannot_resolve_outside_plugin(self):
        skill = self.plugin / "skills/example/SKILL.md"
        outside = self.root / "outside.md"
        outside.write_text(skill.read_text())
        skill.unlink()
        skill.symlink_to(outside)
        self.assertIn("escapes plugin root", self.validate()[1])

    def test_explicit_openai_hook_must_exist(self):
        self.update_manifest(extensions={"com.openai": {"hooks": "./com.openai/missing.json"}})
        self.assertIn("missing Codex hooks", self.validate()[1])

    def test_claude_adapter_cannot_copy_identity(self):
        adapter = self.plugin / ".claude-plugin/plugin.json"
        adapter.unlink()
        self.write_json(adapter, json.loads(self.manifest.read_text()))
        self.assertIn("Claude manifest must link", self.validate()[1])


if __name__ == "__main__":
    unittest.main()
