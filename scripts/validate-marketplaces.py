#!/usr/bin/env python3
"""Validate parity between the Copilot and Codex plugin catalogs."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
PLUGINS_ROOT = ROOT / "plugins"
COPILOT_MARKETPLACE = ROOT / ".github" / "plugin" / "marketplace.json"
CODEX_MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"
CODEX_BUNDLE = ROOT / ".codex-plugin" / "plugin.json"
VERSION_RE = re.compile(r"\*\*Version:\s*([^*]+)\*\*")
SKILL_NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FRONTMATTER_FIELD_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):(?:\s*(.*))?$")
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
ALLOWED_SKILL_FIELDS = {
    "allowed-tools",
    "argument-hint",
    "compatibility",
    "description",
    "disable-model-invocation",
    "license",
    "metadata",
    "name",
    "user-invocable",
}


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def source_path(entry: dict[str, Any], *, codex: bool) -> str:
    source = entry.get("source")
    if codex:
        if not isinstance(source, dict) or source.get("source") != "local":
            raise ValueError("Codex marketplace sources must be local source objects")
        path = source.get("path")
    else:
        path = source
    if not isinstance(path, str) or not path:
        raise ValueError("marketplace source path must be a non-empty string")
    return path.removeprefix("./")


def manifest_path(plugin_root: Path, relative_path: str) -> Path:
    path = (plugin_root / relative_path).resolve()
    if not path.is_relative_to(plugin_root.resolve()):
        raise ValueError(f"component path escapes plugin root: {relative_path}")
    return path


def require_plugin_entry(entries: dict[str, dict[str, Any]], name: str) -> dict[str, Any]:
    try:
        return entries[name]
    except KeyError as error:
        raise ValueError(f"missing marketplace entry for {name}") from error


def parse_skill_frontmatter(skill_file: Path, content: str) -> dict[str, str]:
    if not content.startswith("---\n") or "\n---\n" not in content[4:]:
        raise ValueError(f"{skill_file}: missing YAML frontmatter")

    frontmatter = content[4 : content.index("\n---\n", 4)]
    metadata: dict[str, str] = {}
    for line in frontmatter.splitlines():
        if not line or line[0].isspace():
            continue
        match = FRONTMATTER_FIELD_RE.fullmatch(line)
        if match is None:
            raise ValueError(f"{skill_file}: invalid frontmatter line: {line}")
        key, value = match.groups()
        metadata[key] = (value or "").strip().strip('"\'')
    return metadata


def validate_markdown_references(skill_root: Path) -> None:
    for markdown_file in skill_root.rglob("*.md"):
        content = markdown_file.read_text(encoding="utf-8")
        for raw_target in MARKDOWN_LINK_RE.findall(content):
            target = raw_target.split(maxsplit=1)[0].split("#", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:")) or "<" in target:
                continue
            referenced_path = (markdown_file.parent / unquote(target)).resolve()
            if not referenced_path.is_relative_to(skill_root.resolve()):
                raise ValueError(f"{markdown_file}: reference escapes skill directory: {raw_target}")
            if not referenced_path.exists():
                raise ValueError(f"{markdown_file}: missing referenced file: {raw_target}")


def validate_skill_metadata(plugin_root: Path) -> None:
    skills_root = plugin_root / "skills"
    if not skills_root.is_dir():
        raise ValueError(f"{plugin_root}: missing skills directory")

    for skill_root in sorted(path for path in skills_root.iterdir() if path.is_dir()):
        skill_file = skill_root / "SKILL.md"
        if not skill_file.is_file():
            raise ValueError(f"{skill_root}: missing SKILL.md")
        content = skill_file.read_text(encoding="utf-8")
        metadata = parse_skill_frontmatter(skill_file, content)
        unexpected_fields = sorted(set(metadata) - ALLOWED_SKILL_FIELDS)
        if unexpected_fields:
            raise ValueError(f"{skill_file}: unsupported frontmatter fields: {unexpected_fields}")

        name = metadata.get("name", "")
        description = metadata.get("description", "")
        if not name or not description:
            raise ValueError(f"{skill_file}: name and description are required")
        if len(name) > 64 or SKILL_NAME_RE.fullmatch(name) is None:
            raise ValueError(f"{skill_file}: name must be at most 64 lowercase kebab-case characters")
        if name != skill_root.name:
            raise ValueError(f"{skill_file}: name must match its parent directory")
        if len(description) > 1024:
            raise ValueError(f"{skill_file}: description exceeds 1024 characters")
        compatibility = metadata.get("compatibility")
        if compatibility is not None and (not compatibility or len(compatibility) > 500):
            raise ValueError(f"{skill_file}: compatibility must contain 1 to 500 characters")
        if len(content.splitlines()) > 500:
            raise ValueError(f"{skill_file}: SKILL.md exceeds the recommended 500-line limit")

        validate_markdown_references(skill_root)


def validate_component_file(plugin_root: Path, manifest: dict[str, Any], field: str) -> None:
    raw_path = manifest.get(field)
    if raw_path is None:
        return
    if not isinstance(raw_path, str) or not manifest_path(plugin_root, raw_path).is_file():
        raise ValueError(f"{field} path is invalid for {plugin_root.name}")

    payload = load_json(manifest_path(plugin_root, raw_path))
    if field == "hooks" and "version" in payload and payload.get("version") != 1:
        raise ValueError(f"Copilot hooks version must be 1 for {plugin_root.name}")


def validate_default_codex_hooks(plugin_root: Path) -> None:
    hooks_path = plugin_root / "hooks" / "hooks.json"
    if hooks_path.is_file():
        payload = load_json(hooks_path)
        if not isinstance(payload.get("hooks"), dict):
            raise ValueError(f"Codex hooks must contain a hooks object for {plugin_root.name}")


def main() -> int:
    errors: list[str] = []
    try:
        copilot_marketplace = load_json(COPILOT_MARKETPLACE)
        codex_marketplace = load_json(CODEX_MARKETPLACE)
        codex_bundle = load_json(CODEX_BUNDLE)
        copilot_revision = copilot_marketplace.get("metadata", {}).get("version")
        codex_revision = codex_bundle.get("version")
        if not isinstance(copilot_revision, str) or not isinstance(codex_revision, str):
            raise ValueError("marketplace revision is missing from Copilot metadata or Codex bundle")
        if codex_revision != copilot_revision:
            raise ValueError(f"marketplace revisions differ: Copilot={copilot_revision}, Codex={codex_revision}")
        copilot_list = copilot_marketplace.get("plugins")
        codex_list = codex_marketplace.get("plugins")
        if not isinstance(copilot_list, list) or not isinstance(codex_list, list):
            raise ValueError("both marketplaces must contain a plugins array")

        copilot_names = [entry.get("name") for entry in copilot_list if isinstance(entry, dict)]
        codex_names = [entry.get("name") for entry in codex_list if isinstance(entry, dict)]
        if copilot_names != codex_names:
            raise ValueError(f"marketplace plugin order differs: Copilot={copilot_names}, Codex={codex_names}")

        copilot_entries = {entry["name"]: entry for entry in copilot_list if isinstance(entry, dict) and isinstance(entry.get("name"), str)}
        codex_entries = {entry["name"]: entry for entry in codex_list if isinstance(entry, dict) and isinstance(entry.get("name"), str)}
        manifest_dirs = sorted(path.name for path in PLUGINS_ROOT.iterdir() if path.is_dir() and (path / "plugin.json").is_file())
        if manifest_dirs != sorted(copilot_names):
            raise ValueError(f"plugin directories differ from Copilot catalog: {manifest_dirs}")

        for name in copilot_names:
            if not isinstance(name, str):
                raise ValueError("marketplace plugin names must be strings")
            copilot_entry = require_plugin_entry(copilot_entries, name)
            codex_entry = require_plugin_entry(codex_entries, name)
            expected_path = f"plugins/{name}"
            if source_path(copilot_entry, codex=False) != expected_path:
                raise ValueError(f"Copilot source for {name} must be {expected_path}")
            if source_path(codex_entry, codex=True) != expected_path:
                raise ValueError(f"Codex source for {name} must be {expected_path}")

            plugin_root = PLUGINS_ROOT / name
            copilot_manifest = load_json(plugin_root / "plugin.json")
            codex_manifest = load_json(plugin_root / ".codex-plugin" / "plugin.json")
            if copilot_manifest.get("name") != name or codex_manifest.get("name") != name:
                raise ValueError(f"manifest names do not match marketplace entry for {name}")

            copilot_version = copilot_manifest.get("version")
            codex_version = codex_manifest.get("version")
            if not isinstance(copilot_version, str) or not isinstance(codex_version, str):
                raise ValueError(f"missing version in {name} manifest")
            if codex_version.split("+", 1)[0] != copilot_version:
                raise ValueError(f"base versions differ for {name}: Copilot={copilot_version}, Codex={codex_version}")
            if copilot_entry.get("version") != copilot_version:
                raise ValueError(f"Copilot marketplace version differs for {name}")

            readme = (plugin_root / "README.md").read_text(encoding="utf-8")
            match = VERSION_RE.search(readme)
            if match is None or match.group(1).strip() != copilot_version:
                raise ValueError(f"README version differs for {name}")

            validate_skill_metadata(plugin_root)
            for manifest in (copilot_manifest, codex_manifest):
                skills = manifest.get("skills", "./skills/")
                if not isinstance(skills, str) or not manifest_path(plugin_root, skills).is_dir():
                    raise ValueError(f"skills path is invalid for {name}")
            agents = copilot_manifest.get("agents")
            if agents is not None and (not isinstance(agents, str) or not manifest_path(plugin_root, agents).is_dir()):
                raise ValueError(f"agents path is invalid for {name}")
            validate_component_file(plugin_root, copilot_manifest, "hooks")
            validate_component_file(plugin_root, copilot_manifest, "mcpServers")
            validate_component_file(plugin_root, codex_manifest, "mcpServers")
            validate_default_codex_hooks(plugin_root)

        print(f"Validated {len(copilot_names)} synchronized Copilot/Codex plugins.")
    except (OSError, ValueError, json.JSONDecodeError) as error:
        errors.append(str(error))

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
