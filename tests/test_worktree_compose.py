"""Check the optional Symfony adapter without starting containers."""

import copy
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import unittest

from test_worktrees import ASSETS, WorktreeFixture, git

SPEC = importlib.util.spec_from_file_location("worktree_compose_check", ASSETS / "symfony/worktree-compose-check.py")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)
DOCKER = shutil.which("docker")
IDENTITY = "wt-app-0123456789ab"


class ComposeIsolationTest(unittest.TestCase):
    def setUp(self):
        self.config = {
            "name": IDENTITY,
            "services": {"app": {"image": "example/app", "networks": {"default": None}, "volumes": [{"type": "bind", "source": "/worktree", "target": "/app"}]},
                         "db": {"image": "postgres", "networks": {"default": None}, "volumes": [{"type": "volume", "source": "data", "target": "/data"}]}},
            "volumes": {"data": {"name": IDENTITY + "_data"}},
            "networks": {"default": {"name": IDENTITY + "_default"}},
        }

    def validate(self, config):
        checker.validate(config, Path("/worktree"), IDENTITY, ["app", "db"])

    def test_accepts_resources_scoped_to_worktree(self):
        self.validate(self.config)

    def test_rejects_inherited_volume_name_or_external_flag(self):
        for shared in ({"name": "main-db"}, {"name": IDENTITY + "_data", "external": True}):
            with self.subTest(shared=shared):
                config = copy.deepcopy(self.config)
                config["volumes"]["data"] = shared
                with self.assertRaises(ValueError):
                    self.validate(config)

    def test_rejects_unscoped_ports_names_networks_and_bind_mounts(self):
        for attribute, value in (("container_name", "main-app"), ("ports", [{"published": "80"}]),
                                 ("network_mode", "host"), ("image", ""),
                                 ("volumes", [{"type": "bind", "source": "/main/storage", "target": "/storage"}])):
            with self.subTest(attribute=attribute):
                config = copy.deepcopy(self.config)
                config["services"]["app"][attribute] = value
                with self.assertRaises(ValueError):
                    self.validate(config)
        self.config["networks"]["default"]["external"] = True
        with self.assertRaises(ValueError):
            self.validate(self.config)

    def test_activated_profile_is_checked_in_resolved_model(self):
        self.config["services"]["web"] = {"image": "nginx", "profiles": ["main-only"], "ports": [{"published": "80"}]}
        with self.assertRaises(ValueError):
            self.validate(self.config)


    def test_rejects_declared_unmounted_shared_volume_before_teardown(self):
        self.config["volumes"]["unused"] = {"name": "main-data"}
        with self.assertRaises(ValueError):
            self.validate(self.config)


BASE_COMPOSE = """\
name: main-app
services:
  app:
    image: alpine
    container_name: main-container
    ports: ["8080:80"]
    networks: [local]
    volumes: [".:/app"]
    depends_on: [web]
  db:
    image: postgres
    container_name: main-db
    ports: ["5432:5432"]
    networks: [local]
    volumes: ["postgres-data:/var/lib/postgresql/data"]
  web:
    image: nginx
    container_name: main-web
    ports: ["443:443"]
    networks: [edge]
networks:
  local:
    name: local
    external: true
  edge:
    name: edge.example
    external: true
volumes:
  postgres-data:
    name: main-data
    external: true
"""
SYMFONY_FILES = ("worktree-env.mk", "worktree-compose.mk", "worktree-compose.sh", "worktree-compose-check.py")


@unittest.skipUnless(DOCKER, "Docker Compose CLI unavailable; no daemon is required")
class SymfonyMakeExampleTest(WorktreeFixture):
    def install(self, makefile, component=".", template=None, ignore="compose.override.yaml\n"):
        """Commit the Symfony adapter with a Compose project in `component`; docker runs only `config`."""
        self.fake_tool("docker", f'case " $* " in *" config "*) exec {shlex.quote(DOCKER)} "$@" ;; esac; echo "docker $*" >> "$LOG"')
        for name in SYMFONY_FILES:
            shutil.copyfile(ASSETS / "symfony" / name, self.main / ".make" / name)
        folder = self.main / component
        folder.mkdir(exist_ok=True)
        (folder / "compose.yaml").write_text(BASE_COMPOSE)
        (folder / "compose.worktree.tpl.yaml").write_text(template or (ASSETS / "symfony/compose.worktree.tpl.yaml").read_text())
        (self.main / "Makefile").write_text(makefile)
        (self.main / ".gitignore").write_text(ignore + "docker/ssl/\n")
        git("add", "-A", cwd=self.main)
        git("commit", "-q", "-m", "compose example", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)

    def config(self, path, *extra):
        result = subprocess.run(["make", "--silent", "-C", str(path), "test", *extra], check=True, text=True, capture_output=True, env=self.env())
        return json.loads(result.stdout)

    def test_real_compose_profile_cannot_hide_shared_resources(self):
        compose = self.root / "profile.yaml"
        compose.write_text("""services:
  app:
    image: alpine
  web:
    image: nginx
    profiles: [main-only]
    ports: ["8080:80"]
    volumes: [data:/data]
volumes:
  data:
    name: main-data
""")
        result = subprocess.run([DOCKER, "compose", "-p", IDENTITY, "-f", str(compose), "config", "--format", "json"],
                                env=dict(os.environ, COMPOSE_PROFILES="main-only"), check=True, text=True, capture_output=True)
        config = json.loads(result.stdout)
        self.assertIn("web", config["services"])
        with self.assertRaises(ValueError):
            checker.validate(config, self.root, IDENTITY, ["app"])

    def test_bootstrap_isolates_resources_and_ordinary_make_uses_same_project(self):
        template = (ASSETS / "symfony/compose.worktree.tpl.yaml").read_text().replace(
            "    # volumes:\n    #   - __MAIN__/../packages/example:/packages/example:ro",
            "    volumes:\n      - __MAIN__/../packages/example:/packages/example:ro")
        self.install("include .make/worktree.mk\ninclude .make/worktree-env.mk\ntest:\n\t@docker compose config --format json\n", template=template)
        self.run_make("create", "isolated")
        path = self.path("isolated")
        config = self.config(path, "COMPOSE_FILE=compose.yaml", "COMPOSE_PROJECT_NAME=main-app")
        identity = self.marker(path).read_text()
        self.assertEqual(identity, config["name"])
        self.assertEqual(identity + "_postgres-data", config["volumes"]["postgres-data"]["name"])
        self.assertFalse(config["volumes"]["postgres-data"].get("external", False))
        self.assertNotIn("ports", config["services"]["app"])
        self.assertNotIn("web", config["services"])
        self.assertNotIn("edge", config.get("networks", {}))
        mounts = {volume["target"]: volume for volume in config["services"]["app"]["volumes"]}
        self.assertEqual(str(path), mounts["/app"]["source"])
        self.assertEqual(str((self.main / "../packages/example").resolve()), str(Path(mounts["/packages/example"]["source"]).resolve()))
        self.assertTrue(mounts["/packages/example"]["read_only"])
        main = self.config(self.main)
        self.assertEqual("main-data", main["volumes"]["postgres-data"]["name"])
        self.assertIn("web", main["services"])

    def test_bare_compose_in_worktree_selects_its_project(self):
        self.install("include .make/worktree.mk\ninclude .make/worktree-env.mk\n")
        self.run_make("create", "bare")
        path = self.path("bare")
        env = {key: value for key, value in self.env().items() if not key.startswith("COMPOSE_")}
        result = subprocess.run([DOCKER, "compose", "config", "--format", "json"], cwd=path, env=env,
                                check=True, text=True, capture_output=True)
        config = json.loads(result.stdout)
        self.assertEqual(self.marker(path).read_text(), config["name"])
        self.assertNotIn("container_name", config["services"]["app"])

    def test_bootstrap_refuses_an_overlay_that_git_could_commit(self):
        for case, ignore, tracked, message in (("tracked", "", True, "is tracked"),
                                                ("visible", "", False, "is not git-ignored")):
            with self.subTest(case=case):
                self.setUp()
                self.install("include .make/worktree.mk\ninclude .make/worktree-env.mk\n", ignore=ignore)
                if tracked:
                    (self.main / "compose.override.yaml").write_text("services: {}\n")
                    git("add", "-A", cwd=self.main)
                    git("commit", "-q", "-m", "team override", cwd=self.main)
                    git("push", "-q", "origin", "main", cwd=self.main)
                result = self.run_make("create", case, check=False)
                self.assertNotEqual(0, result.returncode)
                self.assertIn(message, result.stderr)
                self.assertFalse(self.marker(self.path(case)).exists())

    def test_component_folder_gets_its_own_project_and_paths(self):
        makefile = ("include .make/worktree.mk\n"
                    "worktree-env-bootstrap worktree-env-up worktree-env-down worktree-env-rm:\n"
                    "\t@$(MAKE) -f .make/worktree-env.mk $@ WT_COMPOSE_DIR=backend\n")
        self.install(makefile, component="backend")
        (self.main / "backend/Makefile").write_text("include ../.make/worktree-compose.mk\ntest:\n\t@docker compose config --format json\n")
        git("add", "-A", cwd=self.main)
        git("commit", "-q", "-m", "backend makefile", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        self.run_make("create", "split")
        path = self.path("split")
        self.assertTrue((path / "backend/compose.override.yaml").is_file())
        config = self.config(path / "backend")
        self.assertEqual(self.marker(path).read_text() + "-backend", config["name"])
        self.assertEqual(str(path / "backend"), config["services"]["app"]["volumes"][0]["source"])

    def test_up_compares_tracked_image_contexts_and_skips_optional_database(self):
        self.install("include .make/worktree.mk\ninclude .make/worktree-env.mk\n")
        (self.main / "docker").mkdir()
        (self.main / "docker/Dockerfile").write_text("FROM alpine\n")
        git("add", "-A", cwd=self.main)
        git("commit", "-q", "-m", "image context", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        (self.main / "docker/ssl").mkdir()
        (self.main / "docker/ssl/local.key").write_text("ignored, main clone only\n")
        self.run_make("create", "images")
        path = self.path("images")
        no_db = {"WT_DB_SERVICE": "", "WT_TEST_DB_TARGET": ""}
        self.run_make("up", "images", **no_db)
        self.assertIn("up -d --no-build --wait app db", self.log.read_text())
        self.assertNotIn("pg_isready", self.log.read_text())
        (path / "docker/Dockerfile").write_text("FROM alpine:edge\n")
        self.assertIn("local changes", self.run_make("up", "images", check=False, **no_db).stderr)
        git("commit", "-q", "-am", "change image", cwd=path)
        self.assertIn("differs from the main clone", self.run_make("up", "images", check=False, **no_db).stderr)


if __name__ == "__main__":
    unittest.main()
