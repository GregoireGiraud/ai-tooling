#!/usr/bin/env python3
"""Validate portable plugins and their client adapters and catalogs."""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml
from jsonschema import Draft202012Validator, ValidationError


ROOT = Path(__file__).resolve().parents[1]
PLUGINS_ROOT = ROOT / "plugins"
COPILOT_MARKETPLACE = ROOT / ".github" / "plugin" / "marketplace.json"
CODEX_MARKETPLACE = ROOT / ".agents" / "plugins" / "marketplace.json"
PLUGIN_SCHEMA = ROOT / "scripts" / "schemas" / "plugin.schema.json"
MCP_SCHEMA = ROOT / "scripts" / "schemas" / "mcp.schema.json"
CLAUDE_MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
UPSTREAM_PLUGINS = ROOT / "scripts" / "upstream-plugins.json"
BASE_REF = os.environ.get("VALIDATE_BASE_REF", "origin/main")
VERSION_RE = re.compile(r"\*\*Version:\s*([^*]+)\*\*")
SKILL_NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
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


class UniqueKeyLoader(yaml.SafeLoader):
    """Parse YAML without silently replacing duplicate mapping keys."""


def construct_unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode) -> dict[str, Any]:
    loader.flatten_mapping(node)
    seen: set[Any] = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node)
        if key in seen:
            raise ValueError(f"duplicate YAML key {key!r} at line {key_node.start_mark.line + 1}")
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node)


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_unique_mapping)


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


def parse_frontmatter(path: Path) -> dict[str, Any]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        raise ValueError(f"{path}: missing YAML frontmatter")
    closing = next((index for index, line in enumerate(lines[1:], 1) if line == "---"), None)
    if closing is None:
        raise ValueError(f"{path}: missing closing YAML frontmatter delimiter")
    try:
        metadata = yaml.load("\n".join(lines[1:closing]), Loader=UniqueKeyLoader)
    except (yaml.YAMLError, ValueError, TypeError) as error:
        raise ValueError(f"{path}: invalid YAML frontmatter: {error}") from error
    if not isinstance(metadata, dict):
        raise ValueError(f"{path}: YAML frontmatter must be a mapping")
    return metadata


def require_string(metadata: dict[str, Any], field: str, path: Path, *, maximum: int | None = None) -> str:
    value = metadata.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}: {field} must be a non-empty string")
    if maximum is not None and len(value) > maximum:
        raise ValueError(f"{path}: {field} exceeds {maximum} characters")
    return value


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


def validate_skill_metadata(plugin_root: Path, names: dict[str, Path]) -> None:
    skills_root = manifest_path(plugin_root, "./skills")
    if not skills_root.is_dir():
        raise ValueError(f"{plugin_root}: missing skills directory")

    for skill_root in sorted(path for path in skills_root.iterdir() if path.is_dir()):
        skill_file = manifest_path(plugin_root, f"./skills/{skill_root.name}/SKILL.md")
        if not skill_file.is_file():
            raise ValueError(f"{skill_root}: missing SKILL.md")
        metadata = parse_frontmatter(skill_file)
        unexpected_fields = sorted(set(metadata) - ALLOWED_SKILL_FIELDS)
        if unexpected_fields:
            raise ValueError(f"{skill_file}: unsupported frontmatter fields: {unexpected_fields}")

        name = require_string(metadata, "name", skill_file, maximum=64)
        require_string(metadata, "description", skill_file, maximum=1024)
        if SKILL_NAME_RE.fullmatch(name) is None:
            raise ValueError(f"{skill_file}: name must be at most 64 lowercase kebab-case characters")
        if name != skill_root.name:
            raise ValueError(f"{skill_file}: name must match its parent directory")
        if name in names:
            raise ValueError(f"{skill_file}: skill name {name!r} also exists at {names[name]}")
        names[name] = skill_file
        for field, maximum in (("license", None), ("compatibility", 500), ("allowed-tools", None), ("argument-hint", None)):
            if field in metadata:
                require_string(metadata, field, skill_file, maximum=maximum)
        for field in ("user-invocable", "disable-model-invocation"):
            if field in metadata and not isinstance(metadata[field], bool):
                raise ValueError(f"{skill_file}: {field} must be a boolean")
        if "metadata" in metadata:
            values = metadata["metadata"]
            if not isinstance(values, dict) or any(not isinstance(key, str) or not isinstance(value, str) for key, value in values.items()):
                raise ValueError(f"{skill_file}: metadata must map strings to strings")



def validate_package_symlinks(plugin_root: Path) -> None:
    for path in plugin_root.rglob("*"):
        if not path.is_symlink():
            continue
        try:
            target = path.resolve(strict=True)
        except (OSError, RuntimeError) as error:
            raise ValueError(f"{path}: broken or cyclic symlink") from error
        if not target.is_relative_to(plugin_root.resolve()):
            raise ValueError(f"{path}: symlink escapes plugin root")


def validate_mcp(plugin_root: Path, validator: Draft202012Validator) -> None:
    config = manifest_path(plugin_root, "./mcp.json")
    if not config.exists():
        return
    payload = load_json(config)
    validator.validate(payload)
    for name, server in payload["mcpServers"].items():
        if server["type"] != "stdio":
            continue
        cwd = server.get("cwd", "")
        if cwd.startswith("./"):
            directory = manifest_path(plugin_root, cwd)
        elif cwd.startswith("${PLUGIN_ROOT}/"):
            directory = manifest_path(plugin_root, "./" + cwd.removeprefix("${PLUGIN_ROOT}/"))
        else:
            directory = None
        if directory is not None and not directory.is_dir():
            raise ValueError(f"{config}: missing working directory for MCP server {name}: {cwd}")
        command = server["command"]
        if command.startswith("../") or ("/" in command and not command.startswith("./")) or any(char.isspace() for char in command):
            raise ValueError(f"{config}: MCP server {name} command must be a bare executable or plugin-relative token")
        if command.startswith("./"):
            path = manifest_path(plugin_root, command)
            if not path.is_file():
                raise ValueError(f"{config}: missing command for MCP server {name}: {command}")


COPILOT_WSL_PREFIX = r'root="${PLUGIN_ROOT}"; case "$root" in [A-Za-z]:[\\/]*) root="$(wslpath -u "$root")" ;; esac; '


def validate_hook_command(plugin_root: Path, command: str, client: str) -> None:
    if not isinstance(command, str) or not command.strip():
        raise ValueError(f"{plugin_root}: {client} hook command must be a non-empty string")
    # Windows-hosted VS Code passes a Windows plugin root to the WSL shell.
    if client == "Copilot" and command.startswith(COPILOT_WSL_PREFIX):
        command = command.removeprefix(COPILOT_WSL_PREFIX).replace('"$root/', '"${PLUGIN_ROOT}/', 1)
    try:
        words = shlex.split(command)
    except ValueError as error:
        raise ValueError(f"{plugin_root}: invalid {client} hook command: {error}") from error
    if len(words) != 2 or words[0] != "bash":
        raise ValueError(f"{plugin_root}: {client} hook must invoke bash and a plugin script")
    variable = "${CLAUDE_PLUGIN_ROOT}/" if client == "Claude" else "${PLUGIN_ROOT}/"
    if not words[1].startswith(variable):
        raise ValueError(f"{plugin_root}: {client} hook script must use {variable}")
    if command.strip() != f'bash "{words[1]}"':
        raise ValueError(f"{plugin_root}: {client} hook path must use double quotes for root expansion")
    path = manifest_path(plugin_root, "./" + words[1].removeprefix(variable))
    if not path.is_file():
        raise ValueError(f"{plugin_root}: missing {client} hook script: {path}")


def validate_hooks(plugin_root: Path, path: Path, client: str) -> None:
    payload = load_json(path)
    events = payload.get("hooks")
    if not isinstance(events, dict) or not events:
        raise ValueError(f"{path}: {client} hooks must contain a non-empty hooks object")
    if client == "Copilot" and payload.get("version") != 1:
        raise ValueError(f"{path}: Copilot hooks version must be 1")
    for event, groups in events.items():
        expected_event = "sessionStart" if client == "Copilot" else "SessionStart"
        if event != expected_event:
            raise ValueError(f"{path}: unsupported {client} hook event {event!r}")
        if not isinstance(event, str) or not isinstance(groups, list) or not groups:
            raise ValueError(f"{path}: invalid {client} hook event {event!r}")
        for group in groups:
            hooks = [group] if client == "Copilot" else group.get("hooks") if isinstance(group, dict) else None
            if not isinstance(hooks, list) or not hooks:
                raise ValueError(f"{path}: {client} event {event} requires hook commands")
            for hook in hooks:
                if not isinstance(hook, dict) or hook.get("type") != "command":
                    raise ValueError(f"{path}: {client} event {event} requires command hooks")
                field = "bash" if client == "Copilot" else "command"
                timeout = hook.get("timeoutSec" if client == "Copilot" else "timeout")
                if not isinstance(timeout, int) or isinstance(timeout, bool) or not 0 < timeout <= 600:
                    raise ValueError(f"{path}: {client} hook timeout must be 1–600 seconds")
                validate_hook_command(plugin_root, hook.get(field), client)


def validate_agents(plugin_root: Path) -> None:
    agents_root = plugin_root / "com.github.copilot" / "agents"
    if not agents_root.exists():
        return
    for agent in agents_root.glob("*.agent.md"):
        metadata = parse_frontmatter(manifest_path(plugin_root, str(agent.relative_to(plugin_root))))
        require_string(metadata, "name", agent)
        require_string(metadata, "description", agent)
        if "argument-hint" in metadata:
            require_string(metadata, "argument-hint", agent)


def validate_client_adapters(plugin_root: Path) -> None:
    claude_manifest = plugin_root / ".claude-plugin" / "plugin.json"
    if not claude_manifest.is_symlink() or claude_manifest.resolve() != (plugin_root / "plugin.json").resolve():
        raise ValueError(f"Claude manifest must link to the canonical manifest for {plugin_root.name}")
    if (plugin_root / ".codex-plugin").exists():
        raise ValueError(f"redundant Codex compatibility manifest for {plugin_root.name}")


def validate_plugin_hooks(plugin_root: Path) -> None:
    manifest = load_json(manifest_path(plugin_root, "./plugin.json"))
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
        validate_hooks(plugin_root, path, client)


def validate_catalogs() -> None:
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
        if not plugin_root.resolve().is_relative_to(PLUGINS_ROOT.resolve()):
            raise ValueError(f"plugin directory escapes plugins root: {plugin_root}")
        manifest = load_json(manifest_path(plugin_root, "./plugin.json"))
        if manifest.get("name") != name:
            raise ValueError(f"manifest names do not match marketplace entry for {name}")

        version = manifest.get("version")
        if not isinstance(version, str) or re.fullmatch(r"\d+\.\d+\.\d+", version) is None:
            raise ValueError(f"missing version in {name} manifest")

        readme = manifest_path(plugin_root, "./README.md").read_text(encoding="utf-8")
        match = VERSION_RE.search(readme)
        if match is None or match.group(1).strip() != version:
            raise ValueError(f"README version differs for {name}")

    print(f"Validated {len(manifest_dirs)} local packages and {len(upstream)} pinned upstream plugins for Copilot, Codex, and Claude Code.")


def local_plugin_roots() -> list[Path]:
    roots = sorted(path for path in PLUGINS_ROOT.iterdir() if path.is_dir() and (path / "plugin.json").is_file())
    for root in roots:
        if not root.resolve().is_relative_to(PLUGINS_ROOT.resolve()):
            raise ValueError(f"plugin directory escapes plugins root: {root}")
    return roots


def validate_schemas() -> None:
    plugin_schema = load_json(PLUGIN_SCHEMA)
    mcp_schema = load_json(MCP_SCHEMA)
    Draft202012Validator.check_schema(plugin_schema)
    Draft202012Validator.check_schema(mcp_schema)
    plugin_validator = Draft202012Validator(plugin_schema)
    mcp_validator = Draft202012Validator(mcp_schema)
    for root in local_plugin_roots():
        plugin_validator.validate(load_json(manifest_path(root, "./plugin.json")))
        validate_mcp(root, mcp_validator)


def validate_skills() -> None:
    names: dict[str, Path] = {}
    for root in local_plugin_roots():
        validate_skill_metadata(root, names)


def validate_references() -> None:
    for root in local_plugin_roots():
        skills_root = manifest_path(root, "./skills")
        for skill in sorted(path for path in skills_root.iterdir() if path.is_dir()):
            validate_markdown_references(skill)


def validate_packaging() -> None:
    for root in local_plugin_roots():
        validate_package_symlinks(root)
        validate_client_adapters(root)


def validate_hooks_all() -> None:
    for root in local_plugin_roots():
        validate_plugin_hooks(root)


def validate_agents_all() -> None:
    for root in local_plugin_roots():
        validate_agents(root)


def git_lines(*args: str) -> list[str]:
    result = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise ValueError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout.splitlines()


def base_blob(relative_path: str) -> str | None:
    result = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"{BASE_REF}:{relative_path}"], capture_output=True, text=True, check=False
    )
    return result.stdout if result.returncode == 0 else None


def changed_plugin_names() -> set[str]:
    if subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "--verify", "--quiet", f"{BASE_REF}^{{commit}}"],
        capture_output=True,
        check=False,
    ).returncode != 0:
        raise ValueError(f"base ref {BASE_REF} is unavailable; fetch it or set VALIDATE_BASE_REF")
    paths = git_lines("diff", "--name-only", BASE_REF, "--", "plugins")
    paths += git_lines("ls-files", "--others", "--exclude-standard", "--", "plugins")
    return {path.split("/")[1] for path in paths if len(path.split("/")) > 2 and path.startswith("plugins/")}


def parse_version(value: Any, label: str) -> tuple[int, ...]:
    if not isinstance(value, str) or re.fullmatch(r"\d+\.\d+\.\d+", value) is None:
        raise ValueError(f"{label} must have a MAJOR.MINOR.PATCH version")
    return tuple(int(part) for part in value.split("."))


def validate_version_bumps() -> None:
    changed = changed_plugin_names()
    catalog_changed = False
    for catalog in (COPILOT_MARKETPLACE, CODEX_MARKETPLACE, CLAUDE_MARKETPLACE):
        base_text = base_blob(catalog.relative_to(ROOT).as_posix())
        if base_text is not None and load_json(catalog) != json.loads(base_text):
            catalog_changed = True
            break
    if not changed and not catalog_changed:
        return
    for name in sorted(changed):
        manifest = PLUGINS_ROOT / name / "plugin.json"
        if not manifest.is_file():
            continue
        relative = manifest.relative_to(ROOT).as_posix()
        base_text = base_blob(relative)
        if base_text is None:
            continue
        current_text = load_json(manifest).get("version")
        previous_text = json.loads(base_text).get("version")
        if parse_version(current_text, relative) <= parse_version(previous_text, f"{BASE_REF}:{relative}"):
            raise ValueError(f"{name} changed; version {current_text} must be greater than {BASE_REF} version {previous_text}")

    for catalog in (COPILOT_MARKETPLACE, CLAUDE_MARKETPLACE):
        relative = catalog.relative_to(ROOT).as_posix()
        base_text = base_blob(relative)
        if base_text is None:
            continue
        current_text = load_json(catalog).get("metadata", {}).get("version")
        previous_text = json.loads(base_text).get("metadata", {}).get("version")
        if parse_version(current_text, relative) <= parse_version(previous_text, f"{BASE_REF}:{relative}"):
            raise ValueError(f"{relative} revision must be greater than {BASE_REF} when a plugin or catalog changes: {current_text}")


CHECKS = {
    "packaging": validate_packaging,
    "schemas": validate_schemas,
    "skills": validate_skills,
    "references": validate_references,
    "catalogs": validate_catalogs,
    "versions": validate_version_bumps,
    "hooks": validate_hooks_all,
    "agents": validate_agents_all,
}


def main() -> int:
    failed = False
    for name, validate in CHECKS.items():
        try:
            validate()
            print(f"Passed {name} checks.")
        except (OSError, ValueError, ValidationError) as error:
            print(f"ERROR ({name}): {error}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
