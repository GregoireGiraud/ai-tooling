---
name: feedback-preflight
description: "Check an implementation plan or diff against relevant active feedback rules by selecting them from the compact catalog and running a bounded delegated audit. Use before implementation, during planning, or before a review when repeated feedback should be prevented."
argument-hint: "Optional plan, diff, repository, paths, or feedback knowledge store"
user-invocable: true
disable-model-invocation: false
---

# Feedback Preflight

Check whether a plan or code change respects the user's validated feedback rules. This is a focused
rule-adherence check, not a generic code review and not a mechanism for creating new rules.

## When to Use

- Before implementing a change that may touch known problem areas.
- During plan mode, when no implementation diff exists yet.
- Before asking for or addressing a review.
- When the user asks whether a known practice was applied.

## Procedure

1. Resolve stores using the discovery rules in
   `feedback-record/references/storage-format.md`.
   In a multi-repository workspace, inspect the workspace-root store and the store of the repository
   being worked on. Inside a repository, follow ancestor stores only through explicit links from its
   `index.md`. If ownership or scope is ambiguous, use the host's native question facility when
   available; otherwise ask one concise question.
2. Read each discovered `index.md` first. Do not load every rule file by default.
3. Select `active` rules using their scope, repository, path globs, stack, and `Applicable when`
   summary. Do not treat `candidate`, `rejected`, `waived`, or `retired` rules as active checks.
4. Follow selected relative links and load the detailed rule files for selected rules. If selection is uncertain, load the smallest
   additional set needed to resolve the uncertainty and report that uncertainty.
5. Determine the available target:
   - with a diff, inspect the changed files first;
   - without a diff, inspect the proposed plan, target paths, and relevant existing code;
   - if neither is available, report that the rules could not be checked.
6. Pass the selected rules and the bounded target context to a delegated sub-agent or isolated
   reviewer pass when the host supports it. Ask it to check only the selected rules and to cite
   concrete evidence from the plan or diff.
7. If delegation is unavailable, perform the same bounded second-pass check in the current agent.
8. Report the rule IDs considered and one result per rule.

## Delegated Audit Contract

The delegated reviewer must:

- check only the supplied active rules;
- inspect the diff or plan before unrelated files;
- inspect nearby or referenced code when needed to verify a rule;
- distinguish a violation from an uncheckable case;
- avoid proposing new rules or generic style feedback;
- avoid editing files, replying to GitLab, or resolving discussions.

The main workflow remains responsible for explaining results and deciding whether to create a task.

## Results

Use only these result labels:

- `PASS`: the available evidence satisfies the rule;
- `WARNING`: a risk or incomplete application deserves attention but is not a hard failure;
- `VIOLATION`: the evidence contradicts the rule;
- `UNCERTAIN`: the rule or target context is ambiguous;
- `NOT_APPLICABLE`: the rule does not apply to this target;
- `NOT_CHECKABLE`: there is not enough plan, diff, or code context.

Warnings and violations never fail CI. Offer a concrete fix or task when useful, but do not modify
the code or feedback store automatically.

## Plan Mode

When no diff exists, check whether the plan identifies:

- the rule-relevant files or boundaries;
- the behavior and edge cases covered by the rule;
- tests or validation that will make the rule checkable later;
- known exceptions or trade-offs.

Mark implementation-specific checks as `NOT_CHECKABLE` rather than pretending the plan proves the
final code will comply.

## Output

```text
Feedback preflight

Rules selected: R-001, R-004

- R-001: PASS — ...
- R-004: WARNING — ...
- R-009: NOT_APPLICABLE

Suggested task:
- ...
```

Record the selected rule IDs in the current workflow result when possible. This gives
`feedback-chronicle` evidence to distinguish an unavailable rule from a rule that was loaded but
not followed.

## Interactions

- `feedback-chronicle` owns rule interpretation and promotion.
- `feedback-record` owns validated knowledge-store writes.
- `address-mr-review` may use this skill before or after addressing feedback.
