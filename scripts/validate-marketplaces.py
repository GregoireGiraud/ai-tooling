#!/usr/bin/env python3
"""Validate portable plugins and their client adapters and catalogs."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from jsonschema import Draft202012Validator, ValidationError


ROOT = Path(__file__).resolve().parents[1]
PLUGINS_ROOT = ROOT / "plugins"
COPILOT_MARKETPLACE = ROOT / ".github" / "plugin" / "marketplace.json"
CODEX_MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"
PLUGIN_SCHEMA = ROOT / "scripts" / "schemas" / "plugin.schema.json"
CLAUDE_MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
UPSTREAM_PLUGINS = ROOT / "scripts" / "upstream-plugins.json"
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
    skills_root = manifest_path(plugin_root, "./skills")
    if not skills_root.is_dir():
        raise ValueError(f"{plugin_root}: missing skills directory")

    for skill_root in sorted(path for path in skills_root.iterdir() if path.is_dir()):
        skill_file = manifest_path(plugin_root, f"./skills/{skill_root.name}/SKILL.md")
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


def validate_client_adapters(plugin_root: Path, manifest: dict[str, Any]) -> None:
    claude_manifest = plugin_root / ".claude-plugin" / "plugin.json"
    if not claude_manifest.is_symlink() or claude_manifest.resolve() != (plugin_root / "plugin.json").resolve():
        raise ValueError(f"Claude manifest must link to the canonical manifest for {plugin_root.name}")
    if (plugin_root / ".codex-plugin").exists():
        raise ValueError(f"redundant Codex compatibility manifest for {plugin_root.name}")

    openai = manifest.get("extensions", {}).get("com.openai", {})
    hook_paths = [
        ("Copilot", "./com.github.copilot/hooks/hooks.json"),
        ("Claude", "./hooks/hooks.json"),
    ]
    if "hooks" in openai:
        raw_path = openai["hooks"]
        if not isinstance(raw_path, str) or not raw_path.startswith("./"):
            raise ValueError(f"OpenAI hooks must name a plugin-relative file for {plugin_root.name}")
        hook_paths.append(("Codex", raw_path))
    for client, raw_path in hook_paths:
        path = manifest_path(plugin_root, raw_path)
        if not path.exists():
            if client == "Codex":
                raise ValueError(f"missing Codex hooks for {plugin_root.name}")
            continue
        payload = load_json(path)
        if not isinstance(payload.get("hooks"), dict):
            raise ValueError(f"{client} hooks must contain a hooks object for {plugin_root.name}")
        if client == "Copilot" and payload.get("version") != 1:
            raise ValueError(f"Copilot hooks version must be 1 for {plugin_root.name}")


def main() -> int:
    try:
        copilot_marketplace = load_json(COPILOT_MARKETPLACE)
        codex_marketplace = load_json(CODEX_MARKETPLACE)
        claude_marketplace = load_json(CLAUDE_MARKETPLACE)
        upstream = load_json(UPSTREAM_PLUGINS).get("plugins", {})
        if not isinstance(upstream, dict):
            raise ValueError("upstream plugin registry must contain a plugins object")
        if not isinstance(copilot_marketplace.get("metadata", {}).get("version"), str):
            raise ValueError("marketplace revision is missing from Copilot metadata")
        if len({catalog.get("name") for catalog in (copilot_marketplace, codex_marketplace, claude_marketplace)}) != 1:
            raise ValueError("marketplace names differ")
        if claude_marketplace.get("metadata") != copilot_marketplace.get("metadata"):
            raise ValueError("Claude and Copilot marketplace revisions differ")
        validator = Draft202012Validator(load_json(PLUGIN_SCHEMA))
        copilot_list = copilot_marketplace.get("plugins")
        codex_list = codex_marketplace.get("plugins")
        claude_list = claude_marketplace.get("plugins")
        if not all(isinstance(entries, list) for entries in (copilot_list, codex_list, claude_list)):
            raise ValueError("all marketplaces must contain a plugins array")

        copilot_names = [entry.get("name") for entry in copilot_list if isinstance(entry, dict)]
        codex_names = [entry.get("name") for entry in codex_list if isinstance(entry, dict)]
        claude_names = [entry.get("name") for entry in claude_list if isinstance(entry, dict)]
        if copilot_names != codex_names or copilot_names != claude_names:
            raise ValueError("marketplace plugin order differs")
        if any(not isinstance(name, str) for name in copilot_names) or len(set(copilot_names)) != len(copilot_names):
            raise ValueError("marketplace plugin names must be unique strings")
        if any(len(names) != len(entries) for names, entries in ((copilot_names, copilot_list), (codex_names, codex_list), (claude_names, claude_list))):
            raise ValueError("marketplace entries must be objects")

        manifest_dirs = sorted(path.name for path in PLUGINS_ROOT.iterdir() if path.is_dir() and (path / "plugin.json").is_file())
        if manifest_dirs != sorted(set(copilot_names) - set(upstream)):
            raise ValueError(f"plugin directories differ from Copilot catalog: {manifest_dirs}")

        for copilot_entry, codex_entry, claude_entry in zip(copilot_list, codex_list, claude_list, strict=True):
            name = copilot_entry["name"]
            if name in upstream:
                info = upstream[name]
                if not isinstance(info, dict) or re.fullmatch(r"[0-9a-f]{40}", str(info.get("sha", ""))) is None:
                    raise ValueError(f"upstream plugin {name} requires a pinned 40-character SHA")
                expected = {
                    "Copilot": (copilot_entry, {"source": "github", "repo": info["repo"], "path": info["path"], "sha": info["sha"]}),
                    "Codex": (codex_entry, {"source": "git-subdir", "url": info["url"], "path": "./" + info["path"], "sha": info["sha"]}),
                    "Claude": (claude_entry, {"source": "git-subdir", "url": info["url"], "path": info["path"], "sha": info["sha"]}),
                }
                for client, (entry, source) in expected.items():
                    if entry.get("source") != source:
                        raise ValueError(f"{client} upstream source differs for {name}")
                continue
            if set(copilot_entry) != {"name", "source"} or set(claude_entry) != {"name", "source"}:
                raise ValueError(f"local catalogs must contain only name and source for {name}")
            expected_path = f"plugins/{name}"
            if source_path(copilot_entry, codex=False) != expected_path:
                raise ValueError(f"Copilot source for {name} must be {expected_path}")
            if source_path(codex_entry, codex=True) != expected_path:
                raise ValueError(f"Codex source for {name} must be {expected_path}")
            if source_path(claude_entry, codex=False) != expected_path:
                raise ValueError(f"Claude source for {name} must be {expected_path}")

            plugin_root = PLUGINS_ROOT / name
            manifest = load_json(manifest_path(plugin_root, "./plugin.json"))
            validator.validate(manifest)
            if manifest.get("name") != name:
                raise ValueError(f"manifest names do not match marketplace entry for {name}")

            version = manifest.get("version")
            if not isinstance(version, str) or re.fullmatch(r"\d+\.\d+\.\d+", version) is None:
                raise ValueError(f"missing version in {name} manifest")

            readme = (plugin_root / "README.md").read_text(encoding="utf-8")
            match = VERSION_RE.search(readme)
            if match is None or match.group(1).strip() != version:
                raise ValueError(f"README version differs for {name}")

            validate_skill_metadata(plugin_root)
            validate_client_adapters(plugin_root, manifest)

        print(f"Validated {len(manifest_dirs)} local packages and {len(upstream)} pinned upstream plugins for Copilot, Codex, and Claude Code.")
    except (OSError, ValueError, ValidationError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
