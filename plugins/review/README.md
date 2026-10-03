# review

**Version: 0.1.2** | [ai-tooling marketplace](../..)

The `review` plugin packages strongly opinionated code review workflows for structural quality, maintainability, and simplification pressure.

## Components

| Name                                                                                     | Type  | Description                                                                 |
| ---------------------------------------------------------------------------------------- | ----- | --------------------------------------------------------------------------- |
| [thermo-nuclear-code-quality-review](skills/thermo-nuclear-code-quality-review/SKILL.md) | Skill | Run an especially strict structural and maintainability-focused code review |

## Opinionation

This plugin is intentionally demanding.

It pushes hard on:

- structural simplification over local cleanup
- file-size growth and decomposition pressure
- spaghetti-branching detection
- boundary and abstraction clarity
- deleting unnecessary indirection instead of polishing it

## Portability

The bundled skill is written for cross-language reuse.

It is most natural in codebases that have explicit modules, layers, contracts, or typed boundaries, but it is not bound to a single language or framework.

Some guidance is sharper in ecosystems with strong typing or asynchronous orchestration, yet the review model stays applicable to backend, frontend, and general application code.
