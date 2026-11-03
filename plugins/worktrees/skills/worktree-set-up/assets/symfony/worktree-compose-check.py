"""Reject resolved Compose resources that escape a worktree's environment."""

import json
from pathlib import Path
import sys


def validate(config: dict, destination: Path, identity: str, requested: list[str]) -> None:
    def require(condition: bool, message: str) -> None:
        if not condition:
            raise ValueError(message)

    require(config.get("name") == identity, "Le projet Compose doit porter WT_ID.")
    services = config.get("services", {})
    require(bool(services), "Aucun service Compose.")
    # Compose config has already resolved active profiles, including COMPOSE_PROFILES.
    active = set(services) | set(requested)
    pending = list(active)
    while pending:
        name = pending.pop()
        require(name in services, f"Service absent : {name}")
        for dependency in services[name].get("depends_on", {}):
            if dependency not in active:
                active.add(dependency)
                pending.append(dependency)
    # Teardown removes declared resources, so validate the entire resolved model.
    for kind in ("volumes", "networks"):
        for name, definition in config.get(kind, {}).items():
            require(not definition.get("external"), f"Ressource externe : {kind}/{name}")
            require(definition.get("name", "").startswith(identity + "_"), f"Ressource non isolée : {kind}/{name}")
    for name in active:
        service = services[name]
        require(not service.get("container_name"), f"Nom de conteneur fixe : {name}")
        require(not service.get("ports"), f"Ports publiés : {name}")
        require(not service.get("network_mode"), f"Réseau imposé : {name}")
        require(bool(service.get("image")), f"Image réutilisable requise pour --no-build : {name}")
        for network in service.get("networks", {}):
            definition = config.get("networks", {}).get(network, {})
            require(not definition.get("external"), f"Réseau externe : {network}")
            require(definition.get("name", "").startswith(identity + "_"), f"Réseau non isolé : {network}")
        for volume in service.get("volumes", []):
            if volume.get("type") == "volume":
                # Anonymous volumes are allocated separately by Docker.
                if not volume.get("source"):
                    continue
                definition = config.get("volumes", {}).get(volume["source"], {})
                require(not definition.get("external"), f"Volume externe : {volume['source']}")
                require(definition.get("name", "").startswith(identity + "_"), f"Volume non isolé : {volume['source']}")
            elif volume.get("type") == "bind" and not volume.get("read_only", False):
                require(Path(volume["source"]).resolve().is_relative_to(destination.resolve()), f"Stockage modifiable partagé : {volume['source']}")


if __name__ == "__main__":
    try:
        validate(json.load(sys.stdin), Path(sys.argv[1]), sys.argv[2], sys.argv[3:])
    except (ValueError, KeyError, TypeError) as error:
        print(f"worktree-compose: {error}", file=sys.stderr)
        sys.exit(1)
