#!/usr/bin/env python3
"""Compose and validate self-contained Clear-Eyed Reading & Review skills from shared sources."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "skill-src"
SHARED_ROOT = SOURCE_ROOT / "shared"
SKILLS_ROOT = ROOT / "skills"
EVALS_PATH = ROOT / "evals" / "cases.yaml"
BEHAVIOR_DIR = ROOT / "evals" / "behavior"
TESTS_DIR = ROOT / "tests"

TARGETS: dict[str, dict[str, object]] = {
    "reading-quick": {
        "family": "reading",
        "profile": "quick",
        "dir": SKILLS_ROOT / "clear-eyed-reading",
        "assets": [],
    },
    "reading-deep": {
        "family": "reading",
        "profile": "deep",
        "dir": SKILLS_ROOT / "clear-eyed-deep-reading",
        "assets": [],
    },
    "review-quick": {
        "family": "review",
        "profile": "quick",
        "dir": SKILLS_ROOT / "clear-eyed-review",
        "assets": [
            ("review/scripts/inspect_project.py", "scripts/inspect_project.py", True),
        ],
    },
    "review-deep": {
        "family": "review",
        "profile": "deep",
        "dir": SKILLS_ROOT / "clear-eyed-deep-review",
        "assets": [
            ("review/references/deep-audit.md", "references/deep-audit.md", False),
            ("review/scripts/inspect_project.py", "scripts/inspect_project.py", True),
        ],
    },
}

METADATA_KEYS = {
    "name",
    "description",
    "argument_hint",
    "display_name",
    "short_description",
    "default_prompt",
}
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
INCLUDE_RE = re.compile(r"\{\{shared/([a-z0-9._-]+)\}\}")
UNEXPANDED_RE = re.compile(r"\{\{[^}]+\}\}")

# Guard against accidental machine-specific or private project leaks in generated skills.
FORBIDDEN_PATTERNS = (
    re.compile(r"/Users/[A-Za-z0-9_-]+"),
    re.compile(r"\bWorldModel\b"),
    re.compile(r"\bServerPilot\b"),
    re.compile(r"\bRoboDojo\b"),
    re.compile(r"\btokenhub\b", re.I),
    re.compile(r"\bpersonal OAuth\b", re.I),
)


def parse_profile(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: missing frontmatter")
    frontmatter, separator, body = text[4:].partition("\n---\n")
    if not separator:
        raise ValueError(f"{path}: unterminated frontmatter")

    metadata: dict[str, str] = {}
    for line in frontmatter.splitlines():
        key, sep, value = line.partition(":")
        if not sep or key not in METADATA_KEYS:
            raise ValueError(f"{path}: unsupported metadata line: {line}")
        metadata[key] = json.loads(value.strip())

    missing = METADATA_KEYS - metadata.keys()
    if missing:
        raise ValueError(f"{path}: missing metadata: {', '.join(sorted(missing))}")
    return metadata, body.strip()


def expand_shared(text: str, source_label: Path, used_shared: set[str]) -> str:
    def repl(match: re.Match[str]) -> str:
        rel_name = match.group(1)
        part_path = SHARED_ROOT / rel_name
        if not part_path.is_file():
            raise ValueError(f"{source_label}: missing shared partial shared/{rel_name}")
        used_shared.add(rel_name)
        return part_path.read_text(encoding="utf-8").strip()

    expanded = INCLUDE_RE.sub(repl, text)
    leftover = UNEXPANDED_RE.findall(expanded)
    if leftover:
        raise ValueError(f"{source_label}: unexpanded template placeholder(s): {leftover}")
    return expanded


def quote_yaml(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def validate_metadata(target: Path, metadata: dict[str, str]) -> list[str]:
    errors: list[str] = []
    name = metadata["name"]
    desc = metadata["description"]
    short_desc = metadata["short_description"]
    if name != target.name:
        errors.append(f"{target}: metadata name {name!r} != dir name {target.name!r}")
    if not KEBAB_RE.match(name):
        errors.append(f"{target}: invalid kebab-case skill name {name!r}")
    if len(name) > 64:
        errors.append(f"{target}: skill name exceeds 64 characters ({len(name)})")
    if ": " in desc:
        errors.append(f"{target}: description contains ': ' which breaks unquoted YAML frontmatter")
    if "<" in desc or ">" in desc:
        errors.append(f"{target}: description must not contain angle brackets (< or >)")
    if len(desc) > 1024:
        errors.append(f"{target}: description exceeds 1024 characters ({len(desc)})")
    if not (25 <= len(short_desc) <= 64):
        errors.append(f"{target}: short_description must be 25-64 characters per openai.yaml spec (got {len(short_desc)})")
    if not metadata["argument_hint"].strip():
        errors.append(f"{target}: argument_hint must not be empty")
    if f"${name}" not in metadata["default_prompt"]:
        errors.append(f"{target}: default_prompt must explicitly invoke ${name}")
    return errors


def validate_hygiene(files: dict[Path, tuple[str, bool]]) -> list[str]:
    errors: list[str] = []
    self_path = Path(__file__).resolve()
    targets: dict[Path, str] = {path.resolve(): content for path, (content, _) in files.items()}

    res = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True,
        text=True,
    )
    if res.returncode == 0:
        for rel in res.stdout.splitlines():
            fp = (ROOT / rel).resolve()
            if fp == self_path or fp in targets or not fp.is_file():
                continue
            if fp.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".pyc"}:
                continue
            targets[fp] = fp.read_text(encoding="utf-8", errors="replace")

    for path, content in sorted(targets.items()):
        for pat in FORBIDDEN_PATTERNS:
            m = pat.search(content)
            if m:
                errors.append(f"{path.relative_to(ROOT)}: forbidden machine/private token {m.group(0)!r}")
    return errors


def validate_evals(valid_skills: set[str]) -> list[str]:
    """Validate evals/cases.yaml structure and skill coverage without external PyYAML dependency."""
    errors: list[str] = []
    if not EVALS_PATH.is_file():
        return [f"missing {EVALS_PATH.relative_to(ROOT)}"]

    lines = EVALS_PATH.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "version: 1":
        errors.append("evals/cases.yaml: line 1 must be 'version: 1'")
    if len(lines) < 2 or lines[1].strip() != "cases:":
        errors.append("evals/cases.yaml: line 2 must be 'cases:'")

    seen_ids: set[str] = set()
    covered_skills: set[str] = set()
    current_id: str | None = None
    has_skill = False
    has_prompt = False
    expect_count = 0
    in_block_prompt = False

    def flush_case() -> None:
        nonlocal current_id, has_skill, has_prompt, expect_count, in_block_prompt
        if current_id is None:
            return
        if not has_skill:
            errors.append(f"evals/cases.yaml ({current_id}): missing skill")
        if not has_prompt:
            errors.append(f"evals/cases.yaml ({current_id}): missing prompt")
        if expect_count == 0:
            errors.append(f"evals/cases.yaml ({current_id}): empty expect list")
        current_id = None
        has_skill = False
        has_prompt = False
        expect_count = 0
        in_block_prompt = False

    for lineno, raw in enumerate(lines[2:], start=3):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if in_block_prompt:
            if raw.startswith("      "):
                continue
            in_block_prompt = False

        if raw.startswith("  - id: "):
            flush_case()
            cid = raw[len("  - id: ") :].strip()
            if not KEBAB_RE.match(cid):
                errors.append(f"evals/cases.yaml:{lineno}: invalid case id {cid!r}")
            if cid in seen_ids:
                errors.append(f"evals/cases.yaml:{lineno}: duplicate case id {cid!r}")
            seen_ids.add(cid)
            current_id = cid
        elif raw.startswith("    skill: "):
            skill = raw[len("    skill: ") :].strip()
            if skill not in valid_skills:
                errors.append(f"evals/cases.yaml:{lineno}: unknown skill {skill!r}")
            else:
                covered_skills.add(skill)
            has_skill = True
        elif raw.startswith("    prompt: "):
            val = raw[len("    prompt: ") :].strip()
            if val in ("|-", "|"):
                in_block_prompt = True
                has_prompt = True
            elif val:
                has_prompt = True
        elif raw.startswith("    expect:"):
            continue
        elif raw.startswith("      - "):
            expect_count += 1
        else:
            errors.append(f"evals/cases.yaml:{lineno}: unexpected indentation or key: {raw}")

    flush_case()
    if not seen_ids:
        errors.append("evals/cases.yaml: no cases found")
    uncovered = sorted(valid_skills - covered_skills)
    if uncovered:
        errors.append(f"evals/cases.yaml: skills missing regression cases: {', '.join(uncovered)}")
    return errors


# Review promises not to touch files. In Claude Code this blocks the edit tools for the turn that runs the
# review, so the owner can still say "go ahead" in the next message. Other harnesses ignore the field.
READ_ONLY_FRONTMATTER = {"review": "disallowed-tools: Edit Write NotebookEdit\n", "reading": ""}


def validate_behavior_cases(valid_skills: set[str]) -> list[str]:
    """Check that every runnable case in evals/behavior/ can be loaded by scripts/run_evals.py."""
    errors: list[str] = []
    case_dirs = sorted(p for p in BEHAVIOR_DIR.glob("*") if p.is_dir())
    if not case_dirs:
        return ["evals/behavior: no runnable cases found"]
    for case_dir in case_dirs:
        label = case_dir.relative_to(ROOT)
        if not (case_dir / "case.json").is_file() or not (case_dir / "prompt.md").is_file():
            errors.append(f"{label}: needs case.json and prompt.md")
            continue
        try:
            case = json.loads((case_dir / "case.json").read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{label}/case.json: {exc}")
            continue
        if case.get("skill") not in valid_skills:
            errors.append(f"{label}: unknown skill {case.get('skill')!r}")
        checks = case.get("checks") or []
        ids = [c.get("id") for c in checks]
        if not checks or len(set(ids)) != len(ids) or not all(c.get("id") and c.get("must") for c in checks):
            errors.append(f"{label}: checks need unique ids and a 'must' statement each")
        for layer in case.get("layers", [f"{case_dir.name}/base"]):
            for folder in [layer] if isinstance(layer, str) else layer:
                if not (BEHAVIOR_DIR / folder).is_dir():
                    errors.append(f"{label}: missing layer {folder}")
    return errors


def render_skill(family: str, metadata: dict[str, str], profile_body: str, used_shared: set[str]) -> str:
    core_path = SOURCE_ROOT / family / "core.md"
    output_path = SOURCE_ROOT / family / "output.md"
    core = expand_shared(core_path.read_text(encoding="utf-8").strip(), core_path, used_shared)
    profile = expand_shared(profile_body, SOURCE_ROOT / family, used_shared)
    output = expand_shared(output_path.read_text(encoding="utf-8").strip(), output_path, used_shared)
    return (
        "---\n"
        f"name: {metadata['name']}\n"
        f"description: {metadata['description']}\n"
        "disable-model-invocation: true\n"
        f"argument-hint: {quote_yaml(metadata['argument_hint'])}\n"
        f"{READ_ONLY_FRONTMATTER[family]}"
        "---\n\n"
        "<!-- Generated by scripts/sync_skills.py; edit skill-src instead. -->\n\n"
        f"{core}\n\n{profile}\n\n{output}\n"
    )


def render_openai_yaml(metadata: dict[str, str]) -> str:
    return (
        "interface:\n"
        f"  display_name: {quote_yaml(metadata['display_name'])}\n"
        f"  short_description: {quote_yaml(metadata['short_description'])}\n"
        f"  default_prompt: {quote_yaml(metadata['default_prompt'])}\n"
        "policy:\n"
        "  allow_implicit_invocation: false\n"
    )


def expected_files() -> tuple[dict[Path, tuple[str, bool]], list[str]]:
    files: dict[Path, tuple[str, bool]] = {}
    errors: list[str] = []
    valid_skills: set[str] = set()
    shared_by_family: dict[str, set[str]] = {"reading": set(), "review": set()}

    for spec in TARGETS.values():
        family = str(spec["family"])
        profile_name = str(spec["profile"])
        target = Path(spec["dir"])
        profile_path = SOURCE_ROOT / family / f"{profile_name}.md"
        metadata, body = parse_profile(profile_path)
        errors.extend(validate_metadata(target, metadata))
        valid_skills.add(metadata["name"])
        files[target / "SKILL.md"] = (render_skill(family, metadata, body, shared_by_family[family]), False)
        files[target / "agents" / "openai.yaml"] = (render_openai_yaml(metadata), False)
        for src_rel, dst_rel, executable in spec["assets"]:  # type: ignore[index]
            asset_src = SOURCE_ROOT / str(src_rel)
            if not asset_src.is_file():
                errors.append(f"missing source asset: {asset_src.relative_to(ROOT)}")
                continue
            files[target / str(dst_rel)] = (asset_src.read_text(encoding="utf-8"), bool(executable))

    all_shared = {p.name for p in SHARED_ROOT.glob("*.md")} if SHARED_ROOT.is_dir() else set()
    for sname in sorted(all_shared):
        if sname not in shared_by_family["reading"] or sname not in shared_by_family["review"]:
            errors.append(
                f"skill-src/shared/{sname}: must be shared by both reading and review "
                f"(reading={sname in shared_by_family['reading']}, review={sname in shared_by_family['review']})"
            )

    errors.extend(validate_hygiene(files))
    errors.extend(validate_evals(valid_skills))
    errors.extend(validate_behavior_cases(valid_skills))
    return files, errors


def find_extraneous_skill_files(expected: set[Path]) -> list[Path]:
    extra: list[Path] = []
    if not SKILLS_ROOT.is_dir():
        return extra
    for fp in sorted(SKILLS_ROOT.rglob("*")):
        if fp.is_file() and fp.name != ".DS_Store" and "__pycache__" not in fp.parts and fp not in expected:
            extra.append(fp)
    return extra


def run_unit_tests() -> bool:
    if not TESTS_DIR.is_dir():
        return True
    res = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(TESTS_DIR), "-q"])
    return res.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify generated files, hygiene, evals schema, and unit tests without writing",
    )
    args = parser.parse_args()

    files, errors = expected_files()
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1

    stale: list[Path] = []
    for path, (expected_text, executable) in files.items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        is_exec = bool(path.exists() and (path.stat().st_mode & 0o111))
        if current == expected_text and (not executable or is_exec):
            continue
        stale.append(path)
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected_text, encoding="utf-8")
            if executable:
                path.chmod(path.stat().st_mode | 0o755)

    extra = find_extraneous_skill_files(set(files.keys()))
    if extra:
        if args.check:
            for path in extra:
                print(f"extraneous file in skills/: {path.relative_to(ROOT)}", file=sys.stderr)
            return 1
        for path in extra:
            path.unlink()
            print(f"removed {path.relative_to(ROOT)}")

    if args.check:
        if stale:
            for path in stale:
                print(f"out of sync: {path.relative_to(ROOT)}", file=sys.stderr)
            return 1
        if not run_unit_tests():
            return 1
    else:
        for path in stale:
            print(path.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
