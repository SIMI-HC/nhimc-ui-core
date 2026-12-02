"""Raise the project version everywhere it is written: `python scripts/bump_version.py 2.6.2`.

Replaces the current VERSION with the new one in every file of FILES (manifests, registries, README's version table and its
version-pinned prompt URL, bootstrap.md, the easy guide, the contract test). A test fails if one of these files stops
carrying the version, so the list cannot silently go stale. CHANGELOG.md and the generated files (runtime, Design Guide,
NHIMC.md, the skill mirror) are not edited here: write the CHANGELOG entry, then regenerate as for every release.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    ".claude-plugin/marketplace.json",
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    "bootstrap.md",
    "gemini-extension.json",
    "package.json",
    "plugin.json",
    "README.md",
    "registry/assets.json",
    "registry/components.json",
    "registry/frames.json",
    "registry/layouts.json",
    "registry/project.json",
    "registry/themes.json",
    "tests/python/test_contracts.py",
    "VERSION",
    "guide/nhimc-design-guide-easy.html",
)
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def bump(root: Path, new: str) -> list[str]:
    if not SEMVER.match(new):
        raise ValueError(f"not a version: {new}")
    old = (root / "VERSION").read_text(encoding="utf-8").strip()
    if tuple(map(int, new.split("."))) <= tuple(map(int, old.split("."))):
        raise ValueError(f"{new} is not newer than {old}")
    changed = []
    for name in FILES:
        path = root / name
        text = path.read_bytes().decode("utf-8")
        if old not in text:
            raise ValueError(f"{name} does not carry {old}; fix the file or FILES before bumping")
        path.write_bytes(text.replace(old, new).encode("utf-8"))
        changed.append(name)
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description="Raise the project version in every file that carries it")
    parser.add_argument("version")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    changed = bump(args.root.resolve(), args.version)
    print(f"version {args.version}: {len(changed)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
