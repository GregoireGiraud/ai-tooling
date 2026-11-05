"""Verify the copied Make contract and the optional plugin hook on temporary repositories."""

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/worktrees"
ASSETS = PLUGIN / "skills/worktree-set-up/assets"
HOOK = PLUGIN / "hooks/bash/worktree-status.sh"
SPEC = importlib.util.spec_from_file_location("marketplaces", ROOT / "scripts/validate-marketplaces.py")
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
# Neutral Git configuration: user excludes (for example **/.make/worktree*) must not change the fixtures.
CLEAN_ENV = {key: value for key, value in os.environ.items() if not key.startswith(("GIT_", "WT_", "MAKE", "XDG_CONFIG_HOME"))}
CLEAN_ENV.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", XDG_CONFIG_HOME=os.devnull)
MAKEFILE = """\
include .make/worktree.mk
worktree-env-bootstrap:
\t@printf 'bootstrap %s %s\\n' "$(WT_ID)" "$(WT_BRANCH)" >> "$(LOG)"
worktree-env-up worktree-env-down worktree-env-rm:
\t@printf '%s %s\\n' "$@" "$(WT_ID)" >> "$(LOG)"
test:
\t@cat source.txt
"""


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, env=CLEAN_ENV, check=True, text=True, capture_output=True).stdout.strip()


class WorktreeFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="worktrees ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.log = self.root / "make.log"
        self.home = self.root / "worktree home"
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.fake_tool("glab", "exit 1")
        self.fake_tool("docker", 'echo unexpected-docker >> "$LOG"; exit 99')
        remote = self.root / "remote.git"
        git("init", "-q", "--bare", "-b", "main", str(remote), cwd=self.root)
        self.main = self.root / "app"
        git("clone", "-q", str(remote), str(self.main), cwd=self.root)
        git("config", "user.email", "t@example.com", cwd=self.main)
        git("config", "user.name", "Test", cwd=self.main)
        (self.main / ".make").mkdir()
        for name in ("worktree.mk", "worktree.sh"):
            shutil.copyfile(ASSETS / name, self.main / ".make" / name)
        (self.main / "Makefile").write_text(MAKEFILE)
        (self.main / "source.txt").write_text("main source\n")
        (self.main / ".worktree.conf").write_text("WT_MAX=5\n")
        git("add", "-A", cwd=self.main)
        git("commit", "-q", "-m", "init", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        git("remote", "set-head", "origin", "main", cwd=self.main)

    def fake_tool(self, name, body):
        path = self.bin / name
        path.write_text(f"#!/usr/bin/env bash\n{body}\n")
        path.chmod(0o755)

    def env(self):
        return dict(CLEAN_ENV, WT_HOME=str(self.home), LOG=str(self.log), PATH=f"{self.bin}:{os.environ['PATH']}")

    def run_make(self, command, branch=None, *, cwd=None, check=True, **settings):
        args = ["make", "--silent", "--no-print-directory", "-C", str(cwd or self.main), "worktree-" + command]
        if branch is not None:
            args.append("WT_BRANCH=" + branch)
        args.extend(f"{key}={value}" for key, value in settings.items())
        result = subprocess.run(args, env=self.env(), text=True, capture_output=True, timeout=30)
        if check:
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    def path(self, branch):
        digest = hashlib.sha256(branch.encode()).hexdigest()[:12]
        return self.home / "app" / (branch.replace("/", "-") + "-" + digest)

    def marker(self, path):
        return Path(git("rev-parse", "--absolute-git-dir", cwd=path), "worktree-bootstrapped")

    def commit_in(self, path, message="work"):
        git("commit", "-q", "--allow-empty", "-m", message, cwd=path)


class WorktreeMakeTest(WorktreeFixture):
    def test_standalone_cycle_runs_changed_worktree_source_without_plugin_or_docker(self):
        self.run_make("create", "feat/example")
        path = self.path("feat/example")
        self.assertEqual("feat/example", git("branch", "--show-current", cwd=path))
        self.assertNotIn(str(PLUGIN), (path / ".make/worktree.mk").read_text())
        (path / "source.txt").write_text("worktree source\n")
        self.run_make("up", "feat/example", cwd=path)
        test = subprocess.run(["make", "--silent", "-C", str(path), "test"], env=self.env(), check=True, text=True, capture_output=True)
        self.assertEqual("worktree source\n", test.stdout)
        self.assertEqual("main source\n", (self.main / "source.txt").read_text())
        self.run_make("down", "feat/example")
        self.run_make("rm", "feat/example", WT_FORCE=1)
        self.assertFalse(path.exists())
        self.assertNotIn("unexpected-docker", self.log.read_text())
        self.assertEqual("feat/example", git("branch", "--list", "feat/example", "--format=%(refname:short)", cwd=self.main))

    def test_git_only_environment_needs_no_recipes(self):
        (self.main / "Makefile").write_text("include .make/worktree.mk\n")
        git("add", "Makefile", cwd=self.main)
        git("commit", "-q", "-m", "git-only", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        self.run_make("create", "docs")
        self.run_make("up", "docs")
        self.run_make("down", "docs")
        self.run_make("rm", "docs")
        self.assertFalse(self.path("docs").exists())
        self.assertFalse(self.log.exists())

    def test_create_tracks_existing_remote_branch(self):
        git("push", "-q", "origin", "main:shared", cwd=self.main)
        self.run_make("create", "shared")
        self.assertEqual("origin/shared", git("rev-parse", "--abbrev-ref", "shared@{u}", cwd=self.main))

    def test_create_refuses_invalid_branch_limit_and_missing_contract(self):
        self.assertIn("WT_BRANCH_PATTERN", self.run_make("create", "Bad_Name", check=False).stderr)
        self.run_make("create", "one")
        self.assertIn("WT_MAX=1", self.run_make("create", "two", WT_MAX=1, check=False).stderr)
        (self.main / ".worktree.conf").unlink()
        self.assertIn("no worktree contract", self.run_make("create", "three", check=False).stderr)

    def test_settings_override_config_without_sourcing_it(self):
        (self.main / ".worktree.conf").write_text('WT_MAX=5\nUNKNOWN=$(touch owned)\nWT_BRANCH_PATTERN=^[a-z]+$\n')
        self.assertIn("^x-[0-9]+$", self.run_make("create", "one", WT_BRANCH_PATTERN="^x-[0-9]+$", check=False).stderr)
        self.assertFalse((self.main / "owned").exists())

    def test_branch_path_and_environment_ids_do_not_collide_after_normalization(self):
        for branch in ("a.b", "a-b", "feat/a", "feat-a"):
            self.run_make("create", branch)
        rows = [line.split() for line in self.log.read_text().splitlines()]
        self.assertEqual(4, len({row[1] for row in rows}))
        self.assertEqual(4, len({self.path(branch) for branch in ("a.b", "a-b", "feat/a", "feat-a")}))
        for row in rows:
            self.assertRegex(row[1], r"^wt-app-[a-f0-9]{12}$")

    def test_adopted_worktrees_have_distinct_ids_stable_after_branch_rename(self):
        for branch, folder in (("feat/a", "outside-one"), ("feat-a", "outside-two")):
            path = self.root / folder
            git("worktree", "add", "-q", "-b", branch, str(path), cwd=self.main)
            self.run_make("bootstrap", WT_PATH=path)
        rows = self.log.read_text().splitlines()
        first_id, second_id = (line.split()[1] for line in rows)
        self.assertNotEqual(first_id, second_id)
        path = self.root / "outside-one"
        git("branch", "-m", "renamed", cwd=path)
        self.run_make("up", "renamed")
        self.assertIn("worktree-env-up " + first_id, self.log.read_text())

    def test_failed_repair_invalidates_marker_and_blocks_up_until_recovery(self):
        self.run_make("create", "repair")
        path = self.path("repair")
        self.assertTrue(self.marker(path).exists())
        (self.main / "Makefile").write_text(MAKEFILE.replace('@printf \'bootstrap', '@false\n\t@printf \'bootstrap'))
        self.assertNotEqual(0, self.run_make("bootstrap", "repair", check=False).returncode)
        self.assertFalse(self.marker(path).exists())
        self.assertIn("is not bootstrapped", self.run_make("up", "repair", check=False).stderr)
        self.assertIn("Not bootstrapped (environment not isolated): repair", self.run_make("check").stdout)
        (self.main / "Makefile").write_text(MAKEFILE)
        self.run_make("bootstrap", "repair")
        self.run_make("up", "repair")
        self.assertTrue(self.marker(path).exists())

    def test_up_refuses_unprepared_worktree_and_rm_skips_environment(self):
        external = self.root / "external"
        git("worktree", "add", "-q", "-b", "ext", str(external), cwd=self.main)
        self.assertNotEqual(0, self.run_make("up", "ext", check=False).returncode)
        self.run_make("rm", "ext")
        self.assertFalse(self.log.exists())

    def test_rm_refuses_dirty_and_locked_worktree_before_environment_teardown(self):
        self.run_make("create", "busy")
        path = self.path("busy")
        (path / "wip.txt").write_text("wip")
        self.assertIn("uncommitted changes", self.run_make("rm", "busy", check=False).stderr)
        self.assertIn("uncommitted changes", self.run_make("rm", "busy", FORCE=1, DRY_RUN=1, check=False).stderr)
        git("worktree", "lock", str(path), cwd=self.main)
        self.assertIn("locked", self.run_make("rm", "busy", WT_FORCE=1, check=False).stderr)
        self.assertNotIn("worktree-env-rm", self.log.read_text())

    def test_advise_reports_git_and_project_activity_without_docker(self):
        self.assertIn("FREE", self.run_make("advise").stdout)
        (self.main / "wip.txt").write_text("wip")
        self.assertIn("BUSY", self.run_make("advise").stdout)
        (self.main / "wip.txt").unlink()
        with (self.main / "Makefile").open("a") as file:
            file.write('\nworktree-env-busy:\n\t@echo native-tests-running\n')
        self.assertIn("native-tests-running", self.run_make("advise").stdout)
        self.assertFalse(self.log.exists())

    def test_recent_head_activity_expires_after_thirty_seconds(self):
        git("switch", "-q", "-c", "recent", cwd=self.main)
        stamp = git("log", "-g", "-1", "--date=unix", "--format=%gd", "HEAD", cwd=self.main).split("@{")[1].rstrip("}")
        self.fake_tool("date", f"echo {int(stamp) + 29}")
        self.assertIn("BUSY:", self.run_make("advise").stdout)
        self.fake_tool("date", f"echo {int(stamp) + 30}")
        self.assertIn("FREE:", self.run_make("advise").stdout)
        self.assertIn("BUSY:", self.run_make("advise", WT_ACTIVE_MINUTES=1).stdout)
        self.assertIn("FREE:", self.run_make("advise", WT_ACTIVE_SECONDS=30, WT_ACTIVE_MINUTES=1).stdout)

    def test_git_only_prune_keeps_dirty_unpushed_and_unmerged_work(self):
        for branch in ("merged", "unpushed", "squashed", "dirty"):
            self.run_make("create", branch)
        for branch in ("merged", "squashed", "dirty"):
            self.commit_in(self.path(branch), branch)
            git("push", "-q", "-u", "origin", branch, cwd=self.path(branch))
        git("merge", "-q", "--ff-only", "origin/merged", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        git("push", "-q", "origin", "--delete", "merged", "squashed", "dirty", cwd=self.main)
        (self.path("dirty") / "wip.txt").write_text("wip")
        git("fetch", "-q", "--prune", "origin", cwd=self.main)
        self.assertIn("merged (local Git, PRUNABLE)", self.run_make("check").stdout)
        self.assertIn("squashed (remote branch deleted but not merged", self.run_make("check").stdout)
        dry = self.run_make("prune", WT_DRY_RUN=1).stdout
        self.assertIn("would rm  merged", dry)
        self.assertTrue(self.path("merged").exists())
        out = self.run_make("prune").stdout
        self.assertIn("removed   merged", out)
        self.assertIn("never pushed", out)
        self.assertIn("not merged into", out)
        self.assertIn("uncommitted changes", out)
        self.assertFalse(self.path("merged").exists())
        self.assertEqual("", git("branch", "--list", "merged", cwd=self.main))

    def test_merge_request_state_drives_prune_and_preserves_new_commits(self):
        for branch in ("done", "open", "extra"):
            self.run_make("create", branch)
        head = git("rev-parse", "HEAD", cwd=self.path("done"))
        self.commit_in(self.path("extra"))
        self.fake_tool("glab", 'case "$*" in *open*) printf \'[{"state":"opened","sha":"x"}]\' ;; *) printf \'[{"state":"merged","sha":"' + head + '"}]\' ;; esac')
        self.assertIn("PRUNABLE", self.run_make("list").stdout)
        self.run_make("prune")
        self.assertFalse(self.path("done").exists())
        self.assertTrue(self.path("open").exists())
        self.assertTrue(self.path("extra").exists())

    def test_dry_run_does_not_prune_missing_git_records(self):
        self.run_make("create", "missing")
        shutil.rmtree(self.path("missing"))
        before = git("worktree", "list", "--porcelain", cwd=self.main)
        self.run_make("prune", WT_DRY_RUN=1)
        self.assertEqual(before, git("worktree", "list", "--porcelain", cwd=self.main))

    def test_status_commands_leave_git_index_unchanged(self):
        self.run_make("create", "read-only")
        for root in (self.main, self.path("read-only")):
            source = root / "source.txt"
            stat = source.stat()
            os.utime(source, ns=(stat.st_atime_ns, stat.st_mtime_ns + 2_000_000_000))
        indexes = [Path(git("rev-parse", "--absolute-git-dir", cwd=root), "index") for root in (self.main, self.path("read-only"))]
        before = [(index.read_bytes(), index.stat().st_mtime_ns) for index in indexes]
        for command in ("check", "list", "advise"):
            self.run_make(command)
            self.assertEqual(before, [(index.read_bytes(), index.stat().st_mtime_ns) for index in indexes])

    def test_public_targets_are_listed_by_make_help(self):
        targets = [line.split(":")[0] for line in (ASSETS / "worktree.mk").read_text().splitlines() if ": ##" in line]
        self.assertEqual(10, len(targets))
        self.assertTrue(all(target.startswith("worktree-") for target in targets))

    def test_fixture_ignores_user_git_excludes(self):
        excludes = self.root / "xdg/git/ignore"
        excludes.parent.mkdir(parents=True)
        excludes.write_text("**/.make/worktree*\n")
        config = self.root / "xdg/git/config"
        config.write_text(f"[core]\n\texcludesFile = {excludes}\n")
        user = dict(CLEAN_ENV, GIT_CONFIG_GLOBAL=str(config), XDG_CONFIG_HOME=str(self.root / "xdg"))
        ignored = subprocess.run(["git", "check-ignore", "-q", "--no-index", ".make/worktree.mk"], cwd=self.main, env=user)
        self.assertEqual(0, ignored.returncode)
        self.assertEqual(".make/worktree.mk", git("ls-files", "--error-unmatch", ".make/worktree.mk", cwd=self.main))

    def test_path_reports_existing_or_planned_path_without_creating_it(self):
        self.assertEqual(str(self.path("planned")), self.run_make("path", "planned").stdout.strip())
        self.assertFalse(self.path("planned").exists())
        external = self.root / "external"
        git("worktree", "add", "-q", "-b", "existing", str(external), cwd=self.main)
        self.assertEqual(str(external), self.run_make("path", "existing").stdout.strip())


class WorktreeHookTest(WorktreeFixture):
    def run_hook(self, cwd, hook=HOOK, **extra_env):
        result = subprocess.run(["bash", str(hook)], input=json.dumps({"cwd": str(cwd)}), env=dict(self.env(), **extra_env),
                                text=True, capture_output=True, timeout=30, cwd=self.root)
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout)

    def test_hook_calls_repository_make_contract_instead_of_plugin_helper(self):
        (self.main / "Makefile").write_text('worktree-check:\n\t@echo custom-project-status\nworktree-advise:\n\t@echo custom-project-advice\n')
        context = self.run_hook(self.main)["hookSpecificOutput"]["additionalContext"]
        self.assertEqual("[worktrees] custom-project-status\n[worktrees] custom-project-advice", context)

    def test_hook_preserves_status_when_advice_target_is_missing(self):
        (self.main / "Makefile").write_text('worktree-check:\n\t@echo existing-status\n')
        context = self.run_hook(self.main)["additionalContext"]
        self.assertIn("existing-status", context)
        self.assertIn("worktree-advise target unavailable", context)

    def test_hook_still_advises_when_status_target_fails(self):
        (self.main / "Makefile").write_text('worktree-check:\n\t@false\nworktree-advise:\n\t@echo FREE: custom advice\n')
        context = self.run_hook(self.main)["additionalContext"]
        self.assertIn("worktree-check target unavailable", context)
        self.assertIn("FREE: custom advice", context)

    def test_hook_does_not_give_advice_a_fresh_timeout_budget(self):
        (self.main / "Makefile").write_text('worktree-check:\n\t@sleep 0.3\nworktree-advise:\n\t@sleep 0.3; echo unexpected-advice\n')
        started = time.monotonic()
        context = self.run_hook(self.main)["additionalContext"]
        self.assertLess(time.monotonic() - started, 1)
        self.assertIn("time limit reached (0.5s)", context)
        self.assertNotIn("unexpected-advice", context)

    def test_hook_bounds_discovery_before_running_repository_targets(self):
        self.fake_tool("git", "sleep 10")
        started = time.monotonic()
        context = self.run_hook(self.main)["additionalContext"]
        self.assertLess(time.monotonic() - started, 1)
        self.assertIn("time limit reached (0.5s)", context)

    def test_hook_reports_current_advice_without_changing_the_checkout(self):
        before = git("status", "--porcelain", cwd=self.main)
        self.assertIn("FREE:", self.run_hook(self.main)["additionalContext"])
        self.assertEqual(before, git("status", "--porcelain", cwd=self.main))
        (self.main / "dirty.txt").write_text("ongoing work")
        before = git("status", "--porcelain", cwd=self.main)
        self.assertIn("BUSY:", self.run_hook(self.main)["additionalContext"])
        self.assertEqual(before, git("status", "--porcelain", cwd=self.main))

    def test_workspace_and_linked_worktree_resolve_main_repository(self):
        self.run_make("create", "linked")
        (self.main / "Makefile").write_text('worktree-check:\n\t@echo status-from-main\n')
        self.assertIn("status-from-main", self.run_hook(self.root)["additionalContext"])
        self.assertIn("status-from-main", self.run_hook(self.path("linked"))["additionalContext"])

    def test_hook_is_silent_for_repositories_without_opt_in(self):
        (self.main / ".worktree.conf").unlink()
        self.assertEqual({"continue": True}, self.run_hook(self.main))
        empty = self.root / "empty"
        empty.mkdir()
        self.assertEqual({"continue": True}, self.run_hook(empty))

    def test_hook_warns_about_worktrees_of_repositories_without_contract(self):
        (self.main / ".worktree.conf").unlink()
        git("worktree", "add", "-q", "-b", "ext", str(self.root / "external"), cwd=self.main)
        self.assertEqual({"continue": True}, self.run_hook(self.main))
        (self.main / "compose.yaml").write_text("services: {}\n")
        context = self.run_hook(self.main)["additionalContext"]
        self.assertIn("app has 1 linked worktree(s) but no worktree contract", context)
        self.assertNotIn("unexpected", context)

    def test_hook_finds_repositories_two_levels_below_workspace(self):
        nested = self.root / "group" / "nested"
        git("clone", "-q", str(self.root / "remote.git"), str(nested), cwd=self.root)
        context = self.run_hook(self.root)["additionalContext"]
        self.assertIn("[worktrees] app is worktree-ready", context)
        self.assertIn("[worktrees] nested is worktree-ready", context)

    def test_hook_exposes_missing_status_target_as_incomplete_contract(self):
        (self.main / "Makefile").write_text("other:\n\t@:\n")
        self.assertIn("worktree-check target unavailable", self.run_hook(self.main)["additionalContext"])

    def test_hook_flags_unprepared_and_prunable_worktrees_without_mutation(self):
        self.run_make("create", "done")
        git("push", "-q", "-u", "origin", "done", cwd=self.path("done"))
        git("push", "-q", "origin", "--delete", "done", cwd=self.main)
        git("fetch", "-q", "--prune", "origin", cwd=self.main)
        self.fake_tool("glab", 'echo unexpected-glab >> "$LOG"; exit 99')
        git("worktree", "add", "-q", "-b", "ext", str(self.root / "external"), cwd=self.main)
        context = self.run_hook(self.main)["additionalContext"]
        self.assertIn("done (local Git, PRUNABLE)", context)
        self.assertNotIn("unexpected-glab", self.log.read_text())
        self.assertIn("Not bootstrapped (environment not isolated): ext", context)
        self.assertTrue(self.path("done").exists())

    def test_relocated_hook_commands_work_for_all_clients(self):
        plugin = self.root / "installed plugin with spaces"
        shutil.copytree(PLUGIN, plugin, symlinks=True)
        for client, path in {"Claude": "hooks/hooks.json", "Copilot": "com.github.copilot/hooks/hooks.json", "Codex": "com.openai/hooks.json"}.items():
            with self.subTest(client=client):
                config = json.loads((plugin / path).read_text())
                command = config["hooks"]["sessionStart"][0]["bash"] if client == "Copilot" else config["hooks"]["SessionStart"][0]["hooks"][0]["command"]
                validator.validate_hook_command(plugin, command, client)
                env = self.env()
                for name in ("PLUGIN_ROOT", "CLAUDE_PLUGIN_ROOT"):
                    env.pop(name, None)
                env["CLAUDE_PLUGIN_ROOT" if client == "Claude" else "PLUGIN_ROOT"] = str(plugin)
                result = subprocess.run(["bash", "-c", command], input=json.dumps({"cwd": str(self.main)}), env=env,
                                        text=True, capture_output=True, timeout=30, cwd=self.root)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertIn("is worktree-ready", json.loads(result.stdout)["additionalContext"])

    def test_scripts_have_lf_checkout_policy(self):
        for script in (ASSETS / "worktree.sh", HOOK):
            relative = script.relative_to(ROOT).as_posix()
            result = subprocess.run(["git", "check-attr", "eol", "--", relative], cwd=ROOT, check=True, text=True, capture_output=True)
            self.assertEqual(f"{relative}: eol: lf\n", result.stdout)


if __name__ == "__main__":
    unittest.main()
