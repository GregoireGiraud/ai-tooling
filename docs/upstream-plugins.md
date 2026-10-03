# Upstream visual plugins

This marketplace offers [show-me](https://github.com/humanlayer/skills/tree/main/plugins/show-me) and [visual-pr](https://github.com/humanlayer/skills/tree/main/plugins/visual-pr) as separate upstream plugins. Their skill files stay in the HumanLayer repository; this repository only lists pinned sources in its client catalogs. Install either plugin with its name at `ai-tooling`, for example `show-me@ai-tooling` or `visual-pr@ai-tooling`.

`show-me` chooses a small visual representation for an explanation. `visual-pr` supplies a concise review-description template. `git-workflow` uses `visual-pr` description conventions when creating a GitLab MR; `visual-pr` already includes visual-outline guidance. The workflow retains sole ownership of commit, push, and MR creation. Install `show-me` separately when you want its visual explanations directly.

The selected upstream versions are `show-me` 1.0.1 and `visual-pr` 1.0.0 at commit `ca7c8088db69e315a8b2deea43820270457f8f3c`. `scripts/upstream-plugins.json` records the pinned upstream paths, versions, and descriptions. Copilot uses a GitHub source object, while Codex and Claude Code use their respective `git-subdir` source objects. These client adapters require separate catalog files.

To update a pin, inspect the upstream changes and manifests, update the registry and all three catalogs to the same 40-character commit, increment the matching Copilot and Claude catalog revision, then run `make format` and `make lint`. Validate an actual installation in each available client before claiming runtime compatibility.
