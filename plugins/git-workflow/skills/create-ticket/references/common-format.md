# Common Ticket Format

This is the provider-neutral editorial contract. A tracker adapter may map the content to separate
summary, description, custom-field, label, or attachment fields, but it must preserve the meaning.

## Title

Use a concise, observable result. Prefer `[Domaine] Verbe + résultat` when the domain improves
scanning. Do not turn the title into a technical task list.

## En bref

This section is mandatory and appears immediately below the title as a Markdown callout:

```markdown
> **En bref** — Deux ou trois phrases permettant de comprendre rapidement le besoin.
```

Cover the affected user or system, the capability or problem, the reason it matters, and the main
constraint when those details are known. The semantic field may be called `summary` internally, but
`En bref` is the default French rendering. Do not duplicate the title or repeat the full ticket body.

## Contexte

Use only when the current behavior, limitation, history, or motivation helps understand the issue.
Keep product rules in the type-specific sections rather than hiding them here.

## Questions ouvertes

Use only when useful. Separate:

- decisions that remain unresolved;
- assumptions made by the author;
- non-blocking questions that can remain with the ticket.

Blocking questions should normally be answered during clarification, before the ticket is created.

## Références et preuves

Add links, screenshots, logs, videos, diagrams, or related tickets only when they are available and
relevant. Never fabricate evidence or a source.

## General rules

- Write in French by default, or follow the explicitly requested/project language.
- Do not impose a user-story sentence, a generic `Steps` section, or a fixed number of sections.
- Keep product requirements separate from technical solutions.
- Add optional sections only when they remove real ambiguity or help implementation.
- Keep tracker metadata outside the editorial body unless it is itself a product requirement.
