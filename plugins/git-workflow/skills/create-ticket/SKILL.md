---
name: create-ticket
description: "Clarify, create, or revise feature, bug, and other issue tickets with native questions, useful visual explanations, and available tracker tools."
---

# Create Ticket

Use this skill when the user wants to turn a request into a clear issue and, by default, create it
in the available issue tracker. The skill orchestrates clarification, optional context retrieval,
type-specific formatting, and creation. A draft is an internal intermediate result, not the normal
final outcome.

When the user asks to revise an existing ticket, update that ticket instead of creating another
one. Preserve its settled requirements and tracker fields except for changes the user requests.

## Operating contract

1. Understand the request and classify it as a feature, bug, or another ticket type. If the type is
   ambiguous, ask a native clarifying question before choosing a format; do not classify silently.
   If several independent deliverables are mixed together, propose a split and group questions by
   candidate ticket. For another type, use the common format and only the information that is
   useful; do not force feature or bug sections onto it.
2. Trust the information the user supplied. Do not fetch external context by default. Fetch
   read-only context when the user asks for it or provides a ticket link/id, project history,
   similar-ticket clues, repository context, or another signal that makes lookup useful.
3. Identify only ambiguities that can change the behavior, scope, acceptance, security or
   permissions, migration or compatibility, design, or creation target. Prioritize the questions
   whose answers unblock implementation. Do not ask for information already present or for
   administrative confirmation that is not significant.
4. During clarification, prefer the host harness's native question facility (for example,
   `AskQuestion` or its Codex/Claude equivalent). Ask the smallest useful batch of questions. Treat
   every partial answer as progress: normalize it immediately, apply the resolved decision, and ask
   only the remaining unresolved questions in the next batch. Do not wait for every question to be
   answered before using the answers already received.
5. Continue clarification until every ambiguity in the categories from step 3 has either been
   answered or is explicitly accepted as an assumption. Stop and create once none of those
   unresolved ambiguities can change the ticket or its target. Keep genuinely non-blocking unknowns
   as explicit questions or assumptions in the ticket when useful. Never turn an assumption into a
   requirement silently.
6. Read the relevant format reference and write the ticket in French unless the user requests
   English or an explicit project convention requires it. If a type-specific reference cannot be
   read, state which file is unavailable and fall back to `common-format.md` without inventing
   type-specific sections. If the common reference is unavailable, stop before creation. Use only
   sections that add information; never leave empty sections. Apply the visual-selection rules in
   the common reference when a view would make the expected behavior easier to understand.
7. When the request is clear, create or update the ticket without an additional administrative approval
   step. The write goes through a **tracker adapter**: a skill dedicated to that tracker or its
   CLI. Load it before building the request and follow it for field IDs, payload shape, and
   validation; this skill hands it the settled content and fields. Without an adapter, read the
   tracker's project metadata (types, components, required fields) once, then build the request
   from it so that the first write is the one that lands. Do not claim creation when the required
   tool or authentication is unavailable.
8. Use values explicitly supplied by the user for tracker fields such as project, team, status,
   priority, labels, parent, due date, or assignee. Infer a value only when the request or its
   available context supports one unambiguous interpretation. If multiple values are plausible, or
   the value depends on a preference not stated by the user, leave it unset and ask a native
   question when the choice affects creation. Report the fields that were inferred or filled
   automatically after creation so the user can steer the next action.

## Context retrieval and duplicates

Fetch only when requested or signalled by the user's context. When fetching is appropriate, use
available read-only skills and tools to inspect repository documentation, existing tickets, project
conventions, and possible duplicates. Do not silently merge or replace a similar ticket. If a
probable duplicate changes what should be created, ask whether to update, link, split, or create a
new issue before mutating the tracker.

If a lookup is unavailable, say what was not checked and continue only when the missing information
does not block the request.

When repository context is available and relevant, trace the existing mechanism the change extends.
Identify its entry points, roles/contracts, and useful lifecycle rules such as creation, reset,
deletion, missing-input handling, ownership, and coexistence. Make the reuse and intended departures
explicit in the ticket; distinguish code observations from user decisions. Keep technical views
faithful to the decided design rather than introducing a new architecture through the diagram.

Before replacing an existing description, re-read it and reconcile concurrent changes. Keep
unresolved decisions visible when the user explicitly accepts leaving them open; a visual must
not silently turn them into requirements.

## References

- Read [common-format.md](references/common-format.md) for shared editorial rules and the metadata
  handoff.
- Read [feature-format.md](references/feature-format.md) for feature and product-evolution tickets.
- Read [bug-format.md](references/bug-format.md) for bug reports and their reproduction evidence.

Use the references as the canonical content contract. Tracker-specific rendering may adapt headings,
callouts, and fields while preserving the meaning of the ticket.

## Completion report

Read back the saved ticket to verify the content and any changed fields. Saved diagram source is
not evidence that the tracker rendered it correctly; report rendering verification only when done.

After creation or update, report the ticket type, title, tracker, identifier, URL when available, and any
automatically inferred or filled fields. If creation is blocked, report the exact missing capability
or decision and retain the completed clarification instead of presenting it as a created ticket.
