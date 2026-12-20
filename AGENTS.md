# Repository Guidelines

## Project Structure & Module Organization

This repository packages four self-contained skills generated from one shared Clear-Eyed source tree (`skill-src/`):

- `skill-src/shared/` holds the shared intellectual kernel (plain-language anti-hype style, equation discipline, terminal-safe Unicode box diagrams, and untrusted-input safety) imported by both `reading` and `review`.
- `skill-src/reading/` builds `skills/clear-eyed-reading/` (fast first-screen paper/article read) and `skills/clear-eyed-deep-reading/` (full paper rebuild).
- `skill-src/review/` builds `skills/clear-eyed-review/` (fast focused plan/diff/thread/follow-up check) and `skills/clear-eyed-deep-review/` (multi-thread, raw-artifact, and primary-external-source forensic sweep, bundling `references/deep-audit.md`), plus the optional stdlib-only cross-harness helper `scripts/inspect_project.py`.
- `evals/cases.yaml` holds routing, safety, and behavioral regression cases across all four skills.
- `tests/test_inspect_project.py` holds zero-dependency `unittest` coverage for `inspect_project.py` across Antigravity, Claude Code, Codex, and git workspaces.
- `assets/` contains diagrams used by the bilingual `README.md` (English) and `README_ZH.md` (Simplified Chinese).

Keep every generated folder in `skills/<name>/` completely self-contained. Do not add per-skill READMEs or changelogs, and do not merge the outward reading and inward review entry points or their quick/deep profiles.

## Build, Test, and Development Commands

There is no external package manager or third-party runtime dependency. Run before committing:

```sh
python3 scripts/sync_skills.py
python3 scripts/sync_skills.py --check
git diff --check
git diff -- skills/ evals/ README.md README_ZH.md
```

`scripts/sync_skills.py --check` verifies generated file sync, shared-partial usage across both families, frontmatter and `agents/openai.yaml` invariants, absence of machine-specific or private tokens, `evals/cases.yaml` schema and skill coverage, and `tests/test_inspect_project.py`.

## Coding Style & Naming Conventions

Write skill instructions in concise, platform-neutral English; they must follow the user's language at runtime and must not lock onto a single model, MCP, CLI, or domain (avoid overfitting review rules to ML-only or project-specific jargon when general software/systems phrasing works). Use kebab-case skill directories matching frontmatter `name`. YAML uses two-space indentation. `SKILL.md` frontmatter contains `name`, `description`, `disable-model-invocation: true`, and `argument-hint`. Edit `skill-src/` and regenerate with `scripts/sync_skills.py`; never hand-edit `skills/`. In `agents/openai.yaml`, keep `allow_implicit_invocation: false` and ensure `default_prompt` explicitly invokes `$<skill-name>`.

Add rules only for observed failures. Critique claims, premises, evidence, and designs — never people.

## Testing Guidelines

Regression cases in `evals/cases.yaml` use descriptive kebab-case IDs and include `skill`, `prompt`, and observable `expect` statements. Add the smallest case that reproduces a real failure or guards changed behavior. For real-paper reading checks, use `SWE-bench` (`arXiv:2310.06770`) and `DeepSeek-R1` (`arXiv:2501.12948`) as canonical testbeds; for review checks, test both ML/research plans and non-ML software/systems diffs plus follow-up reconciliation and prompt-injection safety.

## Commit & Pull Request Guidelines

Use short, imperative, sentence-case commit subjects. Keep commits focused, summarize the observed failure and fix in pull requests, list exercised `evals/cases.yaml` IDs, and never include unpublished manuscripts, private session transcripts, credentials, or restricted review material.
