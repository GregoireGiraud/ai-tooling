# Datadog

**Version: 0.1.0** | [ai-tooling marketplace](../..)

Decide, name, and write custom Datadog APM spans in PHP projects.

## Components

| Name                                                       | Type  | Description                                                                   |
| ---------------------------------------------------------- | ----- | ----------------------------------------------------------------------------- |
| [datadog-php-tracing](skills/datadog-php-tracing/SKILL.md) | Skill | Decide what to span, then name, enrich, and write ddtrace hooks in `datadog/` |

The skill is opinionated: hooks stay out of application code and spans carry no metadata by default. Its assets include
helpers, Doctrine, Symfony, API Platform, and MCP hooks, and user context.

Skills use portable Agent Plugins 1.0 packaging for Codex, Copilot, and Claude Code.
