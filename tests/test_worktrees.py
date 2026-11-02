"""Exercise the worktrees plugin script and session hook on temporary repositories, without Docker or GitLab."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/worktrees"
SCRIPT = PLUGIN / "skills/worktree/scripts/worktree.sh"
HOOK = PLUGIN / "hooks/bash/worktree-status.sh"
SPEC = importlib.util.spec_from_file_location("marketplaces", ROOT / "scripts/validate-marketplaces.py")
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)

MAKEFILE = """\
worktree-bootstrap:
\t@echo "bootstrap $(WT_PROJECT) $(WT_BRANCH)" >> "$(LOG)"
worktree-up worktree-down worktree-rm:
\t@echo "$@ $(WT_PROJECT)" >> "$(LOG)"
"""


# Git hooks export GIT_DIR and GIT_INDEX_FILE; they must not leak into the temporary repositories.
CLEAN_ENV = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}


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
        self.fake_glab("exit 1")
        remote = self.root / "remote.git"
        git("init", "-q", "--bare", "-b", "main", str(remote), cwd=self.root)
        self.main = self.root / "app"
        git("clone", "-q", str(remote), str(self.main), cwd=self.root)
        git("config", "user.email", "t@example.com", cwd=self.main)
        git("config", "user.name", "Test", cwd=self.main)
        (self.main / "Makefile").write_text(MAKEFILE)
        (self.main / ".worktree.conf").write_text("# test\nWT_MAX=2\nWT_BRANCH_PATTERN=^[a-z0-9/-]+$\n")
        git("add", "-A", cwd=self.main)
        git("commit", "-q", "-m", "init", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        git("remote", "set-head", "origin", "main", cwd=self.main)

    def fake_glab(self, body):
        glab = self.bin / "glab"
        glab.write_text(f"#!/usr/bin/env bash\n{body}\n")
        glab.chmod(0o755)

    def env(self):
        env = dict(CLEAN_ENV, WT_HOME=str(self.home), LOG=str(self.log), PATH=f"{self.bin}:{os.environ['PATH']}")
        for name in ("WT_BASE", "WT_MAX", "WT_BRANCH_PATTERN", "WT_BUSY_PATTERN", "WT_ACTIVE_MINUTES"):
            env.pop(name, None)
        return env

    def run_script(self, *args, cwd=None, check=True):
        result = subprocess.run(["bash", str(SCRIPT), "-C", str(cwd or self.main), *args], env=self.env(),
                                text=True, capture_output=True, timeout=30)
        if check:
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    def path(self, branch):
        return self.home / "app" / branch.replace("/", "-")

    def commit_in(self, path, message="work"):
        git("commit", "-q", "--allow-empty", "-m", message, cwd=path)


class WorktreeScriptTest(WorktreeFixture):
    def test_create_bootstraps_from_main_clone(self):
        self.run_script("create", "feat/abc-1")
        path = self.path("feat/abc-1")
        self.assertEqual("feat/abc-1", git("branch", "--show-current", cwd=path))
        self.assertEqual("bootstrap app-wt-feat-abc-1 feat/abc-1", self.log.read_text().strip())
        self.assertTrue(Path(git("rev-parse", "--absolute-git-dir", cwd=path), "worktree-bootstrapped").is_file())
        self.assertEqual(str(path), self.run_script("path", "feat/abc-1").stdout.strip())

    def test_create_tracks_existing_remote_branch(self):
        git("push", "-q", "origin", "main:shared", cwd=self.main)
        self.run_script("create", "shared")
        self.assertEqual("origin/shared", git("rev-parse", "--abbrev-ref", "shared@{u}", cwd=self.main))

    def test_create_refusals(self):
        self.assertIn("does not match", self.run_script("create", "Bad_Name", check=False).stderr)
        self.run_script("create", "one")
        self.run_script("create", "two")
        self.assertIn("WT_MAX=2", self.run_script("create", "three", check=False).stderr)
        (self.main / ".worktree.conf").unlink()
        self.assertIn("not worktree-ready", self.run_script("create", "four", check=False).stderr)

    def test_environment_overrides_config(self):
        env_pattern = dict(self.env(), WT_BRANCH_PATTERN="^x-[0-9]+$")
        result = subprocess.run(["bash", str(SCRIPT), "-C", str(self.main), "create", "one"], env=env_pattern,
                                text=True, capture_output=True, timeout=30)
        self.assertIn("^x-[0-9]+$", result.stderr)

    def test_up_requires_bootstrap(self):
        external = self.root / "external"
        git("worktree", "add", "-q", "-b", "ext", str(external), cwd=self.main)
        self.assertIn("not bootstrapped", self.run_script("up", "ext", check=False).stderr)
        self.run_script("bootstrap", str(external))
        self.run_script("up", "ext")
        self.assertIn("worktree-up app-wt-ext", self.log.read_text())

    def test_rm_refuses_uncommitted_changes_and_keeps_branch(self):
        self.run_script("create", "feat-x")
        (self.path("feat-x") / "wip.txt").write_text("wip")
        self.assertIn("uncommitted", self.run_script("rm", "feat-x", check=False).stderr)
        self.run_script("rm", "feat-x", "--force")
        self.assertFalse(self.path("feat-x").exists())
        self.assertIn("worktree-rm app-wt-feat-x", self.log.read_text())
        self.assertEqual("feat-x", git("branch", "--list", "feat-x", "--format=%(refname:short)", cwd=self.main))

    def test_rm_skips_project_teardown_without_bootstrap(self):
        external = self.root / "external"
        git("worktree", "add", "-q", "-b", "ext", str(external), cwd=self.main)
        self.run_script("rm", "ext")
        self.assertFalse(self.log.exists())

    def test_advise_reports_dirty_main_clone(self):
        self.assertIn("Main clone FREE", self.run_script("advise").stdout)
        (self.main / "wip.txt").write_text("wip")
        self.assertIn("Main clone BUSY on branch main (1 uncommitted file(s))", self.run_script("advise").stdout)

    def test_git_only_prune(self):
        (self.main / ".worktree.conf").write_text("WT_MAX=5\n")
        for branch in ("merged", "unpushed", "squashed", "dirty"):
            self.run_script("create", branch)
        for branch in ("merged", "squashed", "dirty"):
            self.commit_in(self.path(branch), branch)
            git("push", "-q", "-u", "origin", branch, cwd=self.path(branch))
        git("merge", "-q", "--ff-only", "origin/merged", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        git("push", "-q", "origin", "--delete", "merged", "squashed", "dirty", cwd=self.main)
        (self.path("dirty") / "wip.txt").write_text("wip")
        external = self.root / "external"
        git("worktree", "add", "-q", "-b", "ext", str(external), cwd=self.main)

        dry = self.run_script("prune", "--dry-run").stdout
        self.assertIn("would rm  merged", dry)
        self.assertTrue(self.path("merged").exists())

        out = self.run_script("prune").stdout
        self.assertIn("removed   merged", out)
        self.assertIn("keep      unpushed (no MR, never pushed)", out)
        self.assertIn("keep      squashed (remote branch deleted but not merged", out)
        self.assertIn("keep      dirty (uncommitted changes)", out)
        self.assertIn("keep      ext (created outside", out)
        self.assertFalse(self.path("merged").exists())
        self.assertEqual("", git("branch", "--list", "merged", cwd=self.main))

    def test_glab_merge_request_state_drives_prune(self):
        self.run_script("create", "via-mr")
        self.run_script("create", "open-mr")
        head = git("rev-parse", "HEAD", cwd=self.path("via-mr"))
        self.fake_glab(
            'case "$*" in *via-mr*) printf \'[{"state":"merged","sha":"%s"}]\' "' + head + '" ;;'
            ' *) printf \'[{"state":"opened","sha":"x"}]\' ;; esac'
        )
        out = self.run_script("list").stdout
        self.assertRegex(out, r"via-mr\s.*merged\s+PRUNABLE")
        self.assertIn("keep: MR open", out)
        self.run_script("prune")
        self.assertFalse(self.path("via-mr").exists())
        self.assertTrue(self.path("open-mr").exists())


class WorktreeCheckTest(WorktreeFixture):
    def run_hook(self, cwd, plugin_hook=HOOK):
        result = subprocess.run(["bash", str(plugin_hook)], input=json.dumps({"cwd": str(cwd)}), env=self.env(),
                                text=True, capture_output=True, timeout=30, cwd=self.root)
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout)

    def test_ready_repository_is_announced(self):
        context = self.run_hook(self.main)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("[worktrees] app is worktree-ready (0/2 worktrees)", context)
        self.assertIn(f"{SCRIPT} -C {self.main} advise", context)

    def test_unbootstrapped_and_prunable_worktrees_are_flagged(self):
        self.run_script("create", "done")
        head = git("rev-parse", "HEAD", cwd=self.path("done"))
        self.fake_glab(f"printf '[{{\"state\":\"merged\",\"sha\":\"{head}\"}}]'")
        git("worktree", "add", "-q", "-b", "ext", str(self.root / "external"), cwd=self.main)
        output = self.run_hook(self.root)
        context = output["additionalContext"]
        self.assertEqual(context, output["hookSpecificOutput"]["additionalContext"])
        self.assertIn("done (merged, PRUNABLE)", context)
        self.assertIn("Prunable worktrees: tell the user", context)
        self.assertIn("Not bootstrapped (Docker not isolated): ext", context)

    def test_silent_without_worktree_readiness(self):
        (self.main / ".worktree.conf").unlink()
        self.assertEqual({"continue": True}, self.run_hook(self.main))
        git("worktree", "add", "-q", "-b", "ext", str(self.root / "external"), cwd=self.main)
        self.assertEqual({"continue": True}, self.run_hook(self.main))
        (self.main / "compose.yaml").write_text("services: {}\n")
        context = self.run_hook(self.main)["additionalContext"]
        self.assertIn("app has 1 linked worktree(s) but is not worktree-ready", context)

    def test_non_repository_continues(self):
        empty = self.root / "empty"
        empty.mkdir()
        self.assertEqual({"continue": True}, self.run_hook(empty))


class WorktreeClientHookTest(WorktreeFixture):
    def test_relocated_commands_for_all_clients(self):
        plugin = self.root / "installed plugin with spaces"
        shutil.copytree(PLUGIN, plugin, symlinks=True)
        paths = {"Claude": "hooks/hooks.json", "Copilot": "com.github.copilot/hooks/hooks.json", "Codex": "com.openai/hooks.json"}
        for client, path in paths.items():
            with self.subTest(client=client):
                config = json.loads((plugin / path).read_text())
                if client == "Copilot":
                    command = config["hooks"]["sessionStart"][0]["bash"]
                else:
                    command = config["hooks"]["SessionStart"][0]["hooks"][0]["command"]
                validator.validate_hook_command(plugin, command, client)
                env = self.env()
                for name in ("PLUGIN_ROOT", "CLAUDE_PLUGIN_ROOT"):
                    env.pop(name, None)
                env["CLAUDE_PLUGIN_ROOT" if client == "Claude" else "PLUGIN_ROOT"] = str(plugin)
                result = subprocess.run(["bash", "-c", command], input=json.dumps({"cwd": str(self.main)}), env=env,
                                        text=True, capture_output=True, timeout=30, cwd=self.root)
                self.assertEqual(0, result.returncode, result.stderr)
                context = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
                self.assertIn(f"{plugin}/skills/worktree/scripts/worktree.sh -C {self.main} advise", context)

    def test_scripts_have_lf_checkout_policy(self):
        for script in (SCRIPT, HOOK):
            relative = script.relative_to(ROOT).as_posix()
            result = subprocess.run(["git", "check-attr", "eol", "--", relative], cwd=ROOT, check=True,
                                    text=True, capture_output=True)
            self.assertEqual(f"{relative}: eol: lf\n", result.stdout)


if __name__ == "__main__":
    unittest.main()
