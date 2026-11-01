---
name: documentation
description: Write, revise, or audit repository documentation against its sources. Use when documentation is requested or a change may make existing documentation inaccurate.
---

# Documentation workflow

For deployment impact or release preparation, use `documentation:deployment-notes`
to determine the extra manual actions required in production and maintain the operator brief.

1. Identify the reader's question and the relevant repository conventions. Locate the existing page, if any, and inspect the code, tests, configuration, or operational evidence needed to answer it.
2. Decide whether repository documentation adds durable value. Record the answer in an existing page when possible; create a page only when the topic needs its own reference. A code change can require no documentation edit.
3. If an edit is warranted, keep the answer and its rationale together. Link to the authoritative implementation or reference for details that readers can retrieve there. Update navigation only when the route to the answer changes.
4. Check factual claims, examples, commands, and affected links. Report the documentation decision, evidence checked, edits made, and unresolved contradictions. When no edit is needed, state why.

## Placement

- Current behavior is established by implementation, tests, and configuration. A tracker item describes requested behavior; a merge request records delivery and verification. Explain durable contracts, decisions, constraints, limits, and procedures in repository documentation when those facts are hard to reconstruct from the other sources.
- Give each durable fact one maintained home. Use short links from related pages instead of repeating its explanation. Treat an existing page's location and structure as the default until evidence supports moving it.
- Match the intended reader and the repository's language, naming, and documentation conventions. Keep identifiers, paths, commands, and API names exact.
- For an audit, record concrete examples with the reader's question, current location, authoritative source, duplication or drift, proposed action, and risk of losing useful knowledge. A recommendation to remove a page needs the same evidence as a recommendation to keep it.

## Writing and verification

- Prefer the smallest explanation that answers the question; retain examples when they reveal a contract or edge case that prose alone obscures. A long page is justified when its distinct contents remain useful.
- Document implemented behavior as current fact. Label planned behavior and unresolved discrepancies explicitly rather than presenting them as implemented.
- Use real repository-relative links and commands. Verify links affected by a move or edit and update indexes only where navigation changes.
- Keep documentation-only work within documentation unless the user requests implementation changes.
