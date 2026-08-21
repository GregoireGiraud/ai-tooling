---
name: documentation
description: Create, update, or restructure project documentation from the real codebase. Use for architecture docs, onboarding pages, technical references, functional documentation, navigation, and documentation maintenance.
---

# Documentation workflow

Use this workflow when documentation is the requested deliverable or when existing documentation
must be brought back into agreement with the implementation.

## Procedure

1. Read the relevant documentation in `docs/` and nearby README files first.
2. Read the nearest `AGENTS.md` files that apply to the target path.
3. Inspect the implementation, configuration, tests, and automation that establish the facts being documented.
4. Write or update the smallest coherent set of Markdown files.
5. Update navigation indexes and internal links when the documentation tree changes.
6. Verify the result against the code and report any inconsistency that remains.

## Rules

- Document implemented behavior, not an aspirational architecture.
- Keep prose concise, specific, practical, and honest.
- Use real repository-relative paths and commands.
- Use kebab-case for new Markdown filenames unless the repository has an established exception.
- Use English unless the repository explicitly requires another language.
- Use Mermaid only when a diagram makes a flow or relationship materially clearer.
- Keep documentation-only work scoped to documentation unless the user explicitly requests code changes.
- If code and documentation disagree, treat code as the source of truth and call out the discrepancy.

## Output checklist

- summarize the documented behavior or correction
- list created or modified files
- list validation performed
- mention remaining documentation gaps or code/documentation inconsistencies
