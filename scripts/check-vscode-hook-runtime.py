#!/usr/bin/env python3
"""Detect the known Agent Plugins root-expansion defect in a VS Code JS bundle."""

import argparse
from pathlib import Path
import re


def check_runtime(bundle: Path) -> int:
    source = bundle.read_text(encoding='utf-8')
    # Match the format descriptor, not unrelated empty arrays in the bundle.
    descriptor = re.search(r'\{format:\s*3,manifestPath:.{0,2000}?pluginRootTokens:\s*\[([^]]*)\],pluginRootEnvVars:\s*\[([^]]*)\](?:,\s*hookPluginRoot:\s*([^,}]+))?', source)
    if descriptor is None:
        print('UNKNOWN: Agent Plugins descriptor not recognized; verify hooks in VS Code logs.')
        return 2
    if descriptor[3] and descriptor[3].strip() not in ('undefined', 'null'):
        print('Hook root adapter present (VS Code PR #338967). Confirm execution in hook logs.')
        return 0
    if not descriptor[1].strip() or not descriptor[2].strip():
        print('FAIL: Agent Plugins root tokens/environment are empty in this runtime.')
        print('Use the Claude-format export; see https://github.com/microsoft/vscode/issues/335006')
        return 1
    print('Descriptor has root expansion configured. Confirm execution in VS Code hook logs.')
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle', type=Path, help='VS Code extensionHostProcess.js or workbench.desktop.main.js')
    args = parser.parse_args()
    try:
        result = check_runtime(args.bundle)
    except OSError as error:
        parser.exit(2, f'ERROR: {error}\n')
    raise SystemExit(result)
