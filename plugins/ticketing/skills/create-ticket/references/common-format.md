# Common Ticket Format

This is the provider-neutral editorial contract. A tracker adapter may map the content to separate
summary, description, custom-field, label, or attachment fields, but it must preserve the meaning.

## Title

Use a concise, observable result. Prefer `[Domain] Verb + outcome` or `[Domaine] Verbe + résultat`
when the domain improves scanning. Do not turn the title into a technical task list.

## Summary / En bref

This section is mandatory and appears immediately below the title as a Markdown callout. Use the
English or French label to match the ticket language:

```markdown
> **Summary** — Two or three sentences explaining the need.
```

```markdown
> **En bref** — Deux ou trois phrases permettant de comprendre rapidement le besoin.
```

Cover the affected user or system, the capability or problem, the reason it matters, and the main
constraint when those details are known. Do not duplicate the title or repeat the full ticket body.

## Context / Contexte

Use only when the current behavior, limitation, history, or motivation helps understand the issue.
Keep product rules in the type-specific sections rather than hiding them here.

## Open questions / Questions ouvertes

Use only when useful. Separate:

- decisions that remain unresolved;
- assumptions made by the author;
- non-blocking questions that can remain with the ticket.

Blocking questions should normally be answered during clarification, before the ticket is created.

## References and evidence / Références et preuves

Add links, screenshots, logs, videos, diagrams, or related tickets only when they are available and
relevant. Never fabricate evidence or a source.

## Visual explanations

Choose a view automatically when it makes the expected behavior easier to understand, especially
for complex flows. A small, clear ticket can remain prose. Put the view next to the behavior it
explains, replacing the corresponding dense explanation rather than adding a second description.

| What the reader needs to understand | Useful view                                                |
| ----------------------------------- | ---------------------------------------------------------- |
| A journey or branching behavior     | Short flow or flowchart, including the important exception |
| A lifecycle                         | States and transitions                                     |
| Interactions                        | Sequence diagram                                           |
| Conditional rules or mappings       | Decision table                                             |
| A bug or changed behavior           | Actual/expected or before/after comparison                 |
| An interface                        | Simple screen sketch; a detailed mockup only when useful   |

Use the smallest view that carries the meaning. Keep acceptance criteria observable and unknowns
explicit. Label illustrative examples and mockups; only explicitly decided elements are
requirements. Mockups are optional. Show components, data, or implementation structure when their
design is already decided and the view helps explain the ticket.

Prefer content readable directly inside the ticket. Use ordinary Markdown tables or text sketches
as the portable baseline and native Mermaid when the destination supports it. If support is
uncertain or unavailable, keep the meaning in a readable fallback. Rich HTML is an optional
companion, not the ticket's only explanation; a relevant embedded image may illustrate a mockup.

When helpful and installed, explicitly invoke `show-me` for representation guidance. This format
remains the content contract and `create-ticket` owns tracker creation/update. If `show-me` is
unavailable, apply these rules directly.

Before saving, compare the view with the user's decisions and any inspected sources: branches,
roles, lifecycle rules, and assumptions must agree. Keep proposed solutions distinct from decided
requirements.

## General rules

- Write in French by default, or follow the explicitly requested/project language. Use English when
  requested or required by the target project's convention.
- Do not impose a user-story sentence, a generic `Steps` section, or a fixed number of sections.
- Keep product requirements separate from technical solutions.
- Add optional sections only when they remove real ambiguity or help implementation.
- Keep tracker metadata outside the editorial body unless it is itself a product requirement.
