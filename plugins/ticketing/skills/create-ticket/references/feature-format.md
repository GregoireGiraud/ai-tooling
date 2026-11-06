# Feature Ticket Format

Use this format for a new capability, product evolution, integration, migration, or other planned
change with an observable delivery. Start with the shared rules in [common-format.md](common-format.md).

## Required content

After the title and `Summary` or `En bref`, include the required sections using labels that match
the ticket language:

### Expected behavior / Comportement attendu

Describe the business rules, priorities, significant scenarios, and exceptions. Use `User journey` / `Parcours
utilisateur` as a subsection only when a sequence genuinely improves understanding. Do not describe
an implementation plan as the product behavior.

Use the common reference's visual-selection rules inside this section. A journey, state diagram,
or decision table can carry the behavior without an equivalent prose list. When extending an
existing feature, identify the reused mechanism and the behavior deliberately changed.

### Acceptance criteria / Critères d’acceptation

Describe observable and verifiable outcomes. Use Given/When/Then only when it makes a scenario
clearer; ordinary precise bullets are often better. Criteria must express results, not tasks such as
"add a class" or "write a test".

## Optional content

Use only sections that add information:

- `Context` / `Contexte` for the current limitation and motivation;
- `Scope` / `Périmètre` with `Included` / `Inclus` and `Excluded` / `Non inclus` when boundaries need protection;
- `Open questions` / `Questions ouvertes` for decisions that are not part of the acceptance contract;
- `Technical options` / `Pistes techniques` when several solutions remain possible;
- `Technical design` / `Conception technique` when a direction is decided, including affected components, contracts,
  data model, security, integrations, compatibility, and useful risks;
- `Delivery` / `Livraison` for migration, backward compatibility, feature flags, observability, deployment,
  documentation, or communication;
- `References` / `Références` or a Mermaid diagram when they materially improve understanding.

Do not repeat the same rule in `Contexte`, `Comportement attendu`, and `Critères d’acceptation`.
Do not inflate a small change with optional sections merely to appear complete.
