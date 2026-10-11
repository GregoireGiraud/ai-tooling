# writing

**Version: 0.1.0** | [ai-tooling marketplace](../..)

Edit prose to remove AI writing patterns, with shared rules and English and French references.

| Name                             | Type  | Description                                                                       |
| -------------------------------- | ----- | --------------------------------------------------------------------------------- |
| [unslop](skills/unslop/SKILL.md) | Skill | Preserve meaning and tone while removing filler, vague claims, and mannered prose |

## Usage

The description requires agents to apply `unslop` whenever they write or edit prose,
including every reply, progress update, document, ticket, pull request description,
article, and message. Automatic invocation is enabled; explicit invocation remains available.
It edits prose; it does not create tickets, publish messages, or manage documentation placement.

The shared rules live in `SKILL.md`. It selects [English](skills/unslop/references/en.md)
or [French](skills/unslop/references/fr.md) examples from the language of each passage,
following any explicit output-language request. A bilingual document uses both references;
other languages use the shared rules without an invented language-specific reference.

```text
Use unslop on this README. Keep the text in English.
Use unslop on this French ticket. Preserve its technical identifiers and uncertainty.
```

Reference instructions are in English. French examples are intentionally in French so the
skill can recognize the requested language-specific patterns. Examples are contextual signals,
not banned words or a test of whether a person or model wrote the text. Already clear text
can remain unchanged.

The skill keeps poteto's opinionated style choices, including sentence-case headings, straight
quotes, and avoiding em dashes and parenthetical substitutes. Explicit user requests and the
target project's conventions take precedence.

## Upstream and license

Adapted from Lauren Tan's (`poteto`) [pstack unslop skill](https://github.com/cursor/plugins/blob/11713c683fe4add4fd403ea880580abbc9e0875f/pstack/skills/unslop/SKILL.md)
at revision `11713c683fe4add4fd403ea880580abbc9e0875f`, under the [MIT license](LICENSE).
This is a local adaptation, not an automatically synchronized upstream package.

The adaptation retains the shared rule numbers, moves the complete English examples and
explanations for language-specific entries into `references/en.md`,
and adds French examples in `references/fr.md`. Numbers are bold labels so formatters preserve
the upstream gaps. Meaning, tone, and material qualifications remain part of the editing contract;
the adaptation does not add the personality-writing step from the separate `noodle` version.
It also enables automatic invocation and makes the upstream "Must always apply" intent explicit
for every prose response and artifact, without requiring poteto-mode.

## History

### v0.1.0

- Add `unslop`, adapted from poteto's pstack skill, with the shared rules and their stable identifiers.
- Select English and French references by passage language, including bilingual text.
- Apply automatically to all prose, including user replies and progress updates.
- Publish the same skill for Codex, GitHub Copilot, and Claude Code, with upstream attribution and the MIT license.
