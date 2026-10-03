#!/usr/bin/env python3
"""Export Git Workflow in Claude format for VS Code's plugin-root workaround."""

import argparse
import json
from pathlib import Path
import shutil


SOURCE = Path(__file__).resolve().parents[1] / 'plugins/git-workflow'


def export_plugin(destination: Path) -> None:
    destination = destination.resolve()
    if destination.exists():
        raise ValueError(f'Destination already exists: {destination}; choose a new directory')
    if destination.is_relative_to(SOURCE.resolve()):
        raise ValueError('Destination must be outside the source plugin')
    manifest = json.loads((SOURCE / 'plugin.json').read_text())
    # Omit the canonical root manifest so VS Code selects its Claude parser.
    destination.mkdir(parents=True)
    for name in ('skills', 'hooks'):
        shutil.copytree(SOURCE / name, destination / name)
    adapter = destination / '.claude-plugin'
    adapter.mkdir()
    fields = ('name', 'version', 'description', 'author', 'homepage', 'repository', 'license', 'keywords')
    (adapter / 'plugin.json').write_text(json.dumps({key: manifest[key] for key in fields if key in manifest}, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='New directory to register in chat.pluginLocations')
    args = parser.parse_args()
    try:
        export_plugin(args.destination)
    except (OSError, ValueError) as error:
        parser.exit(1, f'ERROR: {error}\n')
    print(json.dumps({'chat.pluginLocations': {str(args.destination.resolve()): True}}, indent=2))
