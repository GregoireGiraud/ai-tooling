# Ticketing

**Version: 0.1.0** | [ai-tooling marketplace](../..)

Clarify, create, and revise tickets through the available issue tracker.

| Name                                           | Type  | Description                                               |
| ---------------------------------------------- | ----- | --------------------------------------------------------- |
| [create-ticket](skills/create-ticket/SKILL.md) | Skill | Clarify a request and create or revise its tracker ticket |

The workflow selects the available tracker adapter or tool. It requires neither Git Workflow
nor `glab` when another tracker tool can perform the requested operation. Missing tracker access
leaves the clarified request available and reports the exact blocker instead of claiming creation.
The optional `show-me` plugin supplies representation guidance; the ticket references retain the
content contract when that plugin is absent. Ticket content follows the requested or project
language and otherwise defaults to French.

See [installation and migration](../../README.md#git-workflow-migration) for the new namespace
`ticketing:create-ticket`.

## History

### v0.1.0

- Extract ticket creation, revision, and type-specific references from Git Workflow.
- Preserve tracker adapters, native clarification, saved-content verification, and optional visuals.
