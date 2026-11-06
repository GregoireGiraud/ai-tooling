# Feedback Knowledge Store Format

This reference defines the small, provider-neutral v0 storage format used by `feedback-inbox`,
`feedback-chronicle`, and `feedback-record`.

## Layout

```text
<knowledge-root>/
├── index.md
├── inbox.md
├── inbox-archives/
│   └── mr-0007-2026-09-06.md
└── rules/
    └── R-###-slug.md
```

For v0, the default store is an ignored `.git-workflow-feedback/` directory. It may later be moved
to a private Git repository without changing the file format. The store must not be discovered by
scanning the home directory.

GitLab remains the source of truth for raw comments. `inbox.md` is a temporary queue, not a second
complete review archive. `inbox-archives/` is a compact processed-MR ledger for auditability; it is
not a replacement for GitLab's raw review history.

## Processed-MR archive

Archive one file per processed MR only when that MR has at least one human comment. Use the filename
`mr-<zero-padded-IID>-<mr-date>.md`, for example:

```text
inbox-archives/mr-0007-2026-09-06.md
```

Use the same MR date selected for the MR heading. Do not group archive files by year or month, and do
not create an archive file for an MR with no human comments.

An archive file should remain compact and contain:

- the MR IID, title, date, and GitLab URL;
- the harvest scope and date;
- the count of human discussions captured;
- one source link and terminal outcome per processed discussion;
- any validated rule IDs receiving evidence.

Only create the archive file after every captured discussion for that MR has a terminal outcome such
as `recorded`, `answered`, `skipped`, or `no-action`. After the archive is written, the corresponding
inbox entries may be removed with processed-source tombstones.

## Store discovery and scope

Use these discovery rules:

1. If the current directory is inside one repository, the default store is
   `<repo-root>/.git-workflow-feedback/`.
2. If the current directory is a workspace root containing several repositories, inspect both
   `<workspace-root>/.git-workflow-feedback/` and the store of the repository being worked on.
3. When harvesting several repositories from a workspace root, keep each repository's inbox in its
   own store. The workspace-root store is for shared rules and explicit links.
4. When working inside a repository, do not inspect ancestor stores by default.
5. Follow an ancestor store only through an explicit relative Markdown link from the local
   `index.md`. Resolve the link from the index file's directory; do not guess parent paths.
6. If several stores could own a new rule or an evidence entry, ask the user with the host's native
   question facility when available. Otherwise ask one concise question.

An index may link a child repository to a shared parent rule without copying its body:

```text
R-001 => ../../.git-workflow-feedback/rules/R-001-shared-practice.md
```

The relative depth is illustrative. Links must be resolved from the actual child `index.md` path.

## Rule IDs and filenames

- Use one sequence within each knowledge store.
- Format IDs as `R-001`, `R-002`, and so on.
- Never reuse an ID, including after a rule is rejected or retired.
- Use a lowercase `kebab-case` slug after the ID.
- Keep the ID immutable. Treat slug changes as link-sensitive edits.

Examples:

```text
rules/R-001-complete-provider-tuples.md
rules/R-002-explicit-boundary.md
```

## Rule index

`index.md` is the compact catalog read by preflight. Keep one row per local or explicitly linked
rule and do not put the full rule body in the index.

```markdown
| ID                                                                     | Title                    | Status | Scope                   | Applicable when                       | Summary                                           |
| ---------------------------------------------------------------------- | ------------------------ | ------ | ----------------------- | ------------------------------------- | ------------------------------------------------- |
| R-001 => `rules/R-001-complete-provider-tuples.md`                     | Complete provider tuples | active | repository: repertorium | PHPUnit data providers                | Include every argument, including nullable values |
| R-001 => `../../.git-workflow-feedback/rules/R-001-shared-practice.md` | Shared practice          | active | workspace               | Applicable to both child repositories | ...                                               |
```

The ID must be the Markdown link. `Title`, `Status`, `Scope`, `Applicable when`, and `Summary` are
the discovery fields. The summary must be sufficient for preflight to decide whether to load the
full rule file. A linked parent rule remains owned by its target store; the child index only exposes
it to local discovery.

## Rule file

Each rule file contains one validated rule. YAML frontmatter is limited to stable metadata; prose,
examples, rationale, and evidence remain readable Markdown. IDs are unique within their store; a
linked parent rule is identified by its resolved file path as well as its ID.

```markdown
---
id: R-001
status: active
scope:
  level: repository
  repository: repertorium
visibility: private
kind: implicit-practice
severity: important
---

# Complete provider tuples

## Rule

...

## Applicable when

...

## Why

...

## Evidence

- GitLab: project `123`, MR `!456`, discussion `abc`, note `789`
```

Allowed statuses:

- `candidate`: proposed but not validated;
- `active`: validated and available to preflight;
- `rejected`: explicitly rejected;
- `waived`: valid but explicitly not applied in a known context;
- `retired`: no longer applicable.

Allowed scope levels are `personal`, `team`, `repository`, `path`, and `stack`. Scope values may
include repository names, path globs, technologies, or explicit exclusions. Do not make a rule
global merely because it occurred in more than one MR.

## Inbox entries

`inbox.md` contains untriaged or currently triaged entries grouped by merge request. Keep one
compact comment entry beneath the MR heading, including the complete human thread supplied by the
caller. The MR heading is the primary navigation aid; do not repeat machine metadata beside every
comment.

```markdown
## MR !456 - Add composer import - 2026-09-05

### Include nullable values in provider rows

Status: triaged
Scope: PHPUnit data providers
Source: https://gitlab.com/example/project/-/merge_requests/456#note_789

> Exact reviewer comment

> Exact author response

Assessment: Existing provider contract applies.
Action: Add the nullable argument to the provider tuple.

Reply: > Addressed in the amended commit.
Reply source: https://gitlab.com/example/project/-/merge_requests/456#note_800
```

Allowed inbox statuses are:

- `untriaged`: captured evidence not yet assessed;
- `triaged`: classified and assessed, with no final outcome yet;
- `waiting-user`: a decision or approval is still required;
- `answered`: the workflow posted or otherwise completed the recorded response;
- `skipped`: the user explicitly chose no action or no reply.

An entry may also contain `Classification`, `Assessment`, `Action`, `Outcome`, and `Validation`.
These fields are caller-supplied workflow state: `feedback-inbox` preserves them, while
`feedback-chronicle` and `address-mr-review` are responsible for the reasoning that produced them.
Updating an existing source URL must merge this state into the same comment entry rather than
create a second entry.

The source URL is the displayed identity and deduplication key for a comment. For a threaded
discussion, use the URL of the first human note; for a standalone note, use its note URL. Keep
provider IDs, note IDs, head SHAs, and locations out of the compact inbox unless they are needed
to recover from an unusual provider response. Use the source content or updated timestamp
internally to detect edits and new replies. File paths and line numbers are optional scope details,
not identity.

Only include a reply quote and reply URL after a reply was actually posted. Do not pre-write a
proposed reply as if it were a posted reply.

After a processed entry is removed, a tombstone may be kept as an HTML comment in `inbox.md`:

```html
<!-- processed: gitlab|gitlab.com|project=123|mr=456|discussion=abc|status=discarded -->
```

The tombstone is only a deduplication marker. The processed-MR archive is the local audit marker;
it is not a complete review history.

## Evidence references

Validated rules may retain compact references to their origin:

- provider and host;
- project ID or stable project path;
- merge request IID and URL;
- discussion ID and relevant note IDs;
- head SHA when the code context matters;
- optional related issue ID and URL;
- short explanation of what the evidence demonstrates.

Do not copy an entire review history into a rule file or processed-MR archive. Keep the raw thread in
the inbox until triage is complete, then rely on the external source link and stable IDs for
validated evidence.

## Lifecycle

```text
inbox → untriaged → candidate → active
                  ↘ rejected
processed inbox → inbox-archives/ + tombstone
active → waived or retired
```

`feedback-record` must update the rule or evidence before removing the corresponding inbox entry.
One-off, preference, and explicitly rejected feedback does not become a permanent rule. After
removing such an entry, a compact processed-source tombstone may remain in `inbox.md` so a later
harvest does not immediately recreate it; do not retain the discarded comment body.
