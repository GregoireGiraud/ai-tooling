# documentation

**Version: 0.1.3** | [ai-tooling marketplace](../..)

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
