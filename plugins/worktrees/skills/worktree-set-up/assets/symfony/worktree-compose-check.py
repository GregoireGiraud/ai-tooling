"""Reject resolved Compose resources that escape a worktree's environment."""

import json
from pathlib import Path
import sys


def validate(config: dict, destination: Path, identity: str, requested: list[str]) -> None:
    def require(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(message)

    require(config.get("name") == identity, "the Compose project must be named after the worktree identity.")
    services = config.get("services", {})
    require(bool(services), "no Compose service.")
    # Compose config has already resolved active profiles, including COMPOSE_PROFILES.
    active = set(services) | set(requested)
    pending = list(active)
    while pending:
        name = pending.pop()
        require(name in services, f"missing service: {name}")
        for dependency in services[name].get("depends_on", {}):
            if dependency not in active:
                active.add(dependency)
                pending.append(dependency)
    # Teardown removes declared resources, so validate the entire resolved model.
    for kind in ("volumes", "networks"):
        for name, definition in config.get(kind, {}).items():
            require(not definition.get("external"), f"external resource: {kind}/{name}")
            require(definition.get("name", "").startswith(identity + "_"), f"resource not scoped to the worktree: {kind}/{name}")
    for name in active:
        service = services[name]
        require(not service.get("container_name"), f"fixed container name: {name}")
        require(not service.get("ports"), f"published ports: {name}")
        require(not service.get("network_mode"), f"forced network mode: {name}")
        require(bool(service.get("image")), f"reusable image required for --no-build: {name}")
        for network in service.get("networks", {}):
            definition = config.get("networks", {}).get(network, {})
            require(not definition.get("external"), f"external network: {network}")
            require(definition.get("name", "").startswith(identity + "_"), f"network not scoped to the worktree: {network}")
        for volume in service.get("volumes", []):
            if volume.get("type") == "volume":
                # Anonymous volumes are allocated separately by Docker.
                if not volume.get("source"):
                    continue
                definition = config.get("volumes", {}).get(volume["source"], {})
                require(not definition.get("external"), f"external volume: {volume['source']}")
                require(definition.get("name", "").startswith(identity + "_"), f"volume not scoped to the worktree: {volume['source']}")
            elif volume.get("type") == "bind" and not volume.get("read_only", False):
                require(Path(volume["source"]).resolve().is_relative_to(destination.resolve()), f"writable storage outside the worktree: {volume['source']}")


if __name__ == "__main__":
    try:
        validate(json.load(sys.stdin), Path(sys.argv[1]), sys.argv[2], sys.argv[3:])
    except (ValueError, KeyError, TypeError) as error:
        print(f"worktree-compose: {error}", file=sys.stderr)
        sys.exit(1)
