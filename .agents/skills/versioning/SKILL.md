---
name: versioning
description: "Choose patch or minor versions for AI Tooling plugins and the marketplace when preparing a change, release, or MR amendment. Use for new skills, fixes, workflow evolutions, packaging changes, and catalog updates in this repository."
---

# AI Tooling versioning

Classify the user-visible effect of the change, independently for each affected local plugin
and for the marketplace. This policy belongs to this repository and stays outside published
plugins. For now, local plugin and marketplace releases stay on `0.x.y`: use patch or minor,
including for incompatible changes, and explain compatibility impacts explicitly.

## Choose the release level

| Scope           | Change                                                                                                    | Release level     |
| --------------- | --------------------------------------------------------------------------------------------------------- | ----------------- |
| Local plugin    | Add a published skill                                                                                     | Always minor      |
| Local plugin    | Significantly change a workflow, capability, default, dependency, or client support                       | Minor             |
| Local plugin    | Small behavior or packaging fix that preserves the established workflow                                   | Patch             |
| Marketplace     | Materially change installation, discovery, distribution, or the client catalog contract                   | Minor             |
| Marketplace     | Routine catalog entry, source correction, metadata edit, or upstream pin refresh preserving that contract | Patch             |
| Repository only | Documentation, agent instructions, or local skills with no distributed behavior or catalog change         | No version change |

A plugin minor does not imply a marketplace minor. Adding a skill inside an existing plugin
changes that plugin's version; bump the marketplace only if its catalog or distribution
contract also changes. A new local skill under `.agents/skills/` is repository tooling.

Judge significance by the consumer's contract: a new required dependency, a changed delivery
outcome, or newly supported client behavior warrants a plugin minor even if the diff is small.
An internal refactor or narrow reliability correction preserving that contract warrants a
patch. For an upstream pin refresh, inspect its installation and catalog impacts separately
from the upstream plugin's own version.

## Select and apply the version

1. Inspect the diff, affected manifests and catalogs, and the published base branch. Identify
   what consumers gain or must change, then select the highest applicable release level for
   each affected scope. Explain the decision with that concrete effect.
2. Calculate from the published version: patch increments `0.m.p` to `0.m.(p+1)`; minor
   increments it to `0.(m+1).0`. Select once per distinct published change and retain the
   selection through review refinements. An explicit correction of the release classification
   recalculates from the same published baseline rather than stacking increments.
3. Align each changed plugin's canonical `plugins/<name>/plugin.json` version with its README
   header and release history. Keep upstream plugins' original versions and pins intact
   unless their update is part of the task.
4. When the marketplace needs a release, align `metadata.version` in
   `.github/plugin/marketplace.json` and `.claude-plugin/marketplace.json`. The Codex catalog
   has no revision field; keep its names, order, source paths, and upstream pins aligned.
5. Run `make format` and `make lint` before publishing. Report each selected version and
   its reason, including any scope whose version needs no change.

For example, adding a skill to `git-workflow 0.9.5` selects `0.10.0`. Correcting a hook timeout
without changing its workflow selects `0.9.6`. Neither changes the marketplace revision when
its catalog and distribution contract are untouched.
