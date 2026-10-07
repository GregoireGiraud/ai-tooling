# documentation

**Version: 0.2.1** | [ai-tooling marketplace](../..)

The `documentation` plugin packages a documentation-first workflow as a reusable Copilot agent and portable skill,
plus stack-agnostic registries that keep feature flags, console commands, and deployment steps documented in the repository.

## Components

| Name                                                              | Type  | Description                                                                                     |
| ----------------------------------------------------------------- | ----- | ----------------------------------------------------------------------------------------------- |
| [documentation](skills/documentation/SKILL.md)                    | Skill | Create, update, and restructure documentation                                                   |
| [feature-flags-registry](skills/feature-flags-registry/SKILL.md)  | Skill | Classify feature flags and keep `docs/tech/feature-flags.md` current with retirement conditions |
| [commands-catalog](skills/commands-catalog/SKILL.md)              | Skill | Categorize console commands as cron, ops, or oneShot in `docs/tech/commands.md`                 |
| [release-notes](skills/release-notes/SKILL.md)                    | Skill | Write operational release notes in `docs/releases/` from each merge request                     |
| [documentation](com.github.copilot/agents/documentation.agent.md) | Agent | Copilot-specific selectable documentation persona                                               |

## History

### v0.2.1

- Category tables in `feature-flags-registry` and `commands-catalog` show `None` instead of `permanent` for permanent items, matching their missing retirement column.

### v0.2.0

- Add the `feature-flags-registry`, `commands-catalog`, and `release-notes` skills.
- Registries use one table per category (release and ops flags; cron, ops, and one-shot commands), so no `Kind` or `Category` column is needed.
- `Retirement` is required only for release flags and one-shots; permanent items omit it.
- Flags and commands share a required `Added` column: the date it reached the default branch, with its merge request.
- Review-time columns such as a keep or remove decision are temporary and dropped once applied.
