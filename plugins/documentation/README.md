# documentation

**Version: 0.4.0** | [ai-tooling marketplace](../..)

The `documentation` plugin packages a source-grounded documentation workflow as a reusable Copilot agent and portable skill,
plus stack-agnostic registries that keep feature flags, console commands, and deployment steps documented in the repository.

## Components

| Name                                                              | Type  | Description                                                                                     |
| ----------------------------------------------------------------- | ----- | ----------------------------------------------------------------------------------------------- |
| [documentation](skills/documentation/SKILL.md)                    | Skill | Decide when documentation adds value, then write or audit it against its sources                |
| [feature-flags-registry](skills/feature-flags-registry/SKILL.md)  | Skill | Classify feature flags and keep `docs/tech/feature-flags.md` current with retirement conditions |
| [commands-catalog](skills/commands-catalog/SKILL.md)              | Skill | Categorize console commands as cron, ops, or oneShot in `docs/tech/commands.md`                 |
| [deployment-notes](skills/deployment-notes/SKILL.md)              | Skill | Write actionable deployment instructions in `docs/deployments/` from each merge request         |
| [documentation](com.github.copilot/agents/documentation.agent.md) | Agent | Copilot-specific selectable documentation persona                                               |

## History

### v0.4.0

- Make deployment notes a concise human brief of extra manual actions in production, using checkboxes or environment-variable table rows.
- Provide four fixed sections by default and preserve repository customizations; inspect deployment automation before writing and review every line for necessity.
- Route deployment impact and release preparation from the documentation workflow to `deployment-notes`.
- Store the default template as a separate asset with its rules link and variable table scaffold.

### v0.3.0

- Rename `release-notes` to `deployment-notes`; update explicit invocations to `documentation:deployment-notes`.
- Store upcoming and unreleased deployment notes in `docs/deployments/`, separate from tag changelogs.
- Focus each note on required operator actions, verification, and recovery; preserve deployed archives and existing `REL-xx` citations.

### v0.2.2

- Start with the reader's question and source of truth; allow a justified decision to make no documentation edit.
- Audit duplication and drift with concrete evidence before moving or removing pages.

### v0.2.1

- Category tables in `feature-flags-registry` and `commands-catalog` show `None` instead of `permanent` for permanent items, matching their missing retirement column.

### v0.2.0

- Add the `feature-flags-registry`, `commands-catalog`, and `release-notes` skills.
- Registries use one table per category (release and ops flags; cron, ops, and one-shot commands), so no `Kind` or `Category` column is needed.
- `Retirement` is required only for release flags and one-shots; permanent items omit it.
- Flags and commands share a required `Added` column: the date it reached the default branch, with its merge request.
- Review-time columns such as a keep or remove decision are temporary and dropped once applied.
