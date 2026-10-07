# Symfony

**Version: 0.2.0** | [ai-tooling marketplace](../..)

Symfony conventions for external HTTP API integrations and console commands.

## Components

| Name                                                                           | Type  | Description                                                                       |
| ------------------------------------------------------------------------------ | ----- | --------------------------------------------------------------------------------- |
| [external-http-api-integration](skills/external-http-api-integration/SKILL.md) | Skill | Build an isolated integration with a typed client, DTOs, and dedicated exceptions |
| [symfony-console-commands](skills/symfony-console-commands/SKILL.md)           | Skill | Place, name, and write cron, ops, and oneShot commands with invokable syntax      |

Skills use portable Agent Plugins 1.0 packaging for Codex, Copilot, and Claude Code.

## History

### v0.2.0

- Add the `symfony-console-commands` skill: cron, ops, and oneShot layout, category-prefixed names, invokable syntax from Symfony 7.4, isolated one-shots, and schedule renames.
- One-shots only need to be safe to rerun; the `--dry-run` requirement is dropped.
