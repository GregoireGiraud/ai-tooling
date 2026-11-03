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


@unittest.skipUnless(DOCKER, "Docker Compose CLI unavailable; no daemon is required")
class SymfonyMakeExampleTest(WorktreeFixture):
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

    def test_bootstrap_resets_inherited_resources_and_ordinary_make_uses_same_project(self):
        self.fake_tool("docker", f'exec {shlex.quote(DOCKER)} "$@"')
        for name in ("worktree-env.mk", "worktree-compose.sh", "worktree-compose-check.py"):
            shutil.copyfile(ASSETS / "symfony" / name, self.main / ".make" / name)
        shutil.copyfile(ASSETS / "symfony/compose.worktree.tpl.yaml", self.main / "compose.worktree.tpl.yaml")
        (self.main / "compose.yaml").write_text("""\
name: main-app
services:
  app:
    image: alpine
    container_name: main-container
    ports: ["8080:80"]
    networks: [local]
    volumes: [".:/app"]
  db:
    image: postgres
    container_name: main-db
    ports: ["5432:5432"]
    networks: [local]
    volumes: ["postgres-data:/var/lib/postgresql/data"]
networks:
  local:
    name: local
    external: true
volumes:
  postgres-data:
    name: main-data
    external: true
""")
        (self.main / "Makefile").write_text("include .make/worktree.mk\ninclude .make/worktree-env.mk\ntest:\n\t@docker compose config --format json\n")
        (self.main / ".gitignore").write_text("compose.worktree.yaml\n")
        git("add", "-A", cwd=self.main)
        git("commit", "-q", "-m", "compose example", cwd=self.main)
        git("push", "-q", "origin", "main", cwd=self.main)
        self.run_make("create", "isolated")
        path = self.path("isolated")
        result = subprocess.run(["make", "--silent", "-C", str(path), "test", "COMPOSE_FILE=compose.yaml", "COMPOSE_PROJECT_NAME=main-app"],
                                check=True, text=True, capture_output=True, env=self.env())
        config = json.loads(result.stdout)
        identity = self.marker(path).read_text()
        self.assertEqual(identity, config["name"])
        self.assertEqual(identity + "_postgres-data", config["volumes"]["postgres-data"]["name"])
        self.assertFalse(config["volumes"]["postgres-data"].get("external", False))
        self.assertEqual(str(path), config["services"]["app"]["volumes"][0]["source"])
        self.assertNotIn("ports", config["services"]["app"])
        main = subprocess.run(["make", "--silent", "-C", str(self.main), "test"], check=True, text=True, capture_output=True, env=self.env())
        self.assertEqual("main-data", json.loads(main.stdout)["volumes"]["postgres-data"]["name"])


if __name__ == "__main__":
    unittest.main()
