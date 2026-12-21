#!/usr/bin/env python3
"""Install the self-contained Clear-Eyed Reading & Review skills into agent-harness skills directories."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import sys


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAMES = (
    "clear-eyed-reading",
    "clear-eyed-deep-reading",
    "clear-eyed-review",
    "clear-eyed-deep-review",
)
LEGACY_NAMES = (
    "clear-eyed-paper-reading",
    "clear-eyed-paper-deep-reading",
    "clear-eyed-audit",
)

# Convenience discovery only. The skills do not depend on these harnesses.
# Unknown platforms: pass --dest <that-harness-skills-dir>.
DISCOVERY_DIRS = (
    Path.home() / ".agents" / "skills",
    Path.home() / ".claude" / "skills",
    Path.home() / ".codex" / "skills",
    Path.home() / ".config" / "opencode" / "skills",
    Path.home() / ".copilot" / "skills",
    Path.home() / ".cursor" / "skills",
    Path.home() / ".gemini" / "skills",
    Path.home() / ".gemini" / "config" / "skills",
    Path.home() / ".hermes" / "skills",
    Path.home() / ".kiro" / "skills",
)


def skill_sources(selected: list[str]) -> dict[str, Path]:
    names = tuple(selected) if selected else SKILL_NAMES
    sources: dict[str, Path] = {}
    for name in names:
        if name not in SKILL_NAMES:
            raise SystemExit(f"unknown skill {name!r}; choose from {', '.join(SKILL_NAMES)}")
        path = ROOT / "skills" / name
        if not (path / "SKILL.md").is_file():
            raise SystemExit(f"missing installable skill: {path}")
        sources[name] = path
    return sources


def discovered_destinations() -> list[Path]:
    return sorted(path for path in DISCOVERY_DIRS if path.is_dir())


def resolve_destinations(explicit: list[Path], discover: bool) -> list[Path]:
    dests: list[Path] = []
    seen: set[Path] = set()
    for path in explicit:
        expanded = path.expanduser()
        key = expanded.resolve() if expanded.exists() else expanded
        if key not in seen:
            dests.append(expanded)
            seen.add(key)
    if discover:
        for path in discovered_destinations():
            key = path.resolve()
            if key not in seen:
                dests.append(path)
                seen.add(key)
    return dests


def remove_existing(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def install_into(dest: Path, sources: dict[str, Path], link: bool, dry_run: bool) -> None:
    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)
    for legacy in LEGACY_NAMES:
        legacy_path = dest / legacy
        if legacy_path.is_symlink() or legacy_path.exists():
            print(f"remove {legacy_path}")
            if not dry_run:
                remove_existing(legacy_path)
    for name, source in sources.items():
        target = dest / name
        mode_verb = "link" if link else "copy"
        print(f"{mode_verb} {source.relative_to(ROOT)} -> {target}")
        if dry_run:
            continue
        if target.is_symlink() or target.exists():
            if target.resolve() == source.resolve():
                if not target.is_symlink():
                    raise SystemExit(f"refusing to install {name} over its own source: {target}")
                if link:
                    continue
            remove_existing(target)
        if link:
            os.symlink(source, target)
        else:
            shutil.copytree(source, target)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Install Clear-Eyed Reading & Review skills into agent-harness skills "
            "directories. The skills themselves are harness-agnostic; this script "
            "copies (or symlinks with --link) skill folders."
        )
    )
    parser.add_argument(
        "--dest",
        action="append",
        type=Path,
        default=[],
        help="skills directory for any harness; repeatable. Created if missing.",
    )
    parser.add_argument(
        "--skill",
        action="append",
        default=[],
        help="install only specific skill(s); repeatable (defaults to all 4 skills)",
    )
    parser.add_argument(
        "--link",
        action="store_true",
        help="create symlinks to this repository instead of copying folders",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="also install into every existing discovered personal skills directory",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print destination directories and exit",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print install actions without writing",
    )
    args = parser.parse_args()

    discover = args.all or not args.dest
    dests = resolve_destinations(args.dest, discover=discover)

    if args.list:
        if not dests:
            print("no destinations; pass --dest <skills-dir>")
            return 1
        for dest in dests:
            print(dest)
        return 0

    if not dests:
        print(
            "no skills directories found; copy skills/<name> into your harness "
            "skills path, or pass --dest <skills-dir>",
            file=sys.stderr,
        )
        return 1

    sources = skill_sources(args.skill)
    for dest in dests:
        install_into(dest, sources, link=args.link, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
