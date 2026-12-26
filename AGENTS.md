# Repository Guidelines

## Project Structure & Module Organization

This repository packages four self-contained skills generated from one shared Clear-Eyed source tree (`skill-src/`):

- `skill-src/shared/` holds what both `reading` and `review` import: how to test claims, plain-language rules, and untrusted-input safety. Equation and box-diagram rules live in `reading/output.md`, because reviews rarely need them.
- `skill-src/reading/` builds `skills/clear-eyed-reading/` (fast first-screen paper/article read) and `skills/clear-eyed-deep-reading/` (full paper rebuild).
- `skill-src/review/` builds `skills/clear-eyed-review/` (fast focused plan/diff/thread/follow-up check) and `skills/clear-eyed-deep-review/` (multi-thread, raw-artifact, and primary-external-source forensic sweep, bundling `references/deep-audit.md`, a list of where problems usually hide), plus the optional stdlib-only cross-harness helper `scripts/inspect_project.py`.
- `evals/cases.yaml` holds routing, safety, and behavioral regression cases across all four skills.
- `evals/behavior/` holds runnable cases: a small project with known problems, a prompt, and statements a good answer must satisfy. `scripts/run_evals.py` runs them with no skill, any git ref, or the working tree.
- `tests/` holds zero-dependency `unittest` coverage for `inspect_project.py` and the installer.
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

`scripts/sync_skills.py --check` verifies generated file sync, shared-partial usage across both families, frontmatter and `agents/openai.yaml` invariants, absence of machine-specific or private tokens, `evals/cases.yaml` and `evals/behavior/` structure, and the unit tests. It does not call a model; it says nothing about answer quality.

When instructions change, also compare versions on the runnable cases (real model calls, needs the `claude` CLI):

```sh
python3 scripts/run_evals.py --arm none --arm HEAD --arm work --runs 3 --model haiku
```

## Coding Style & Naming Conventions

Write skill instructions in concise, platform-neutral English; they must follow the user's language at runtime and must not lock onto a single model, MCP, CLI, or domain (avoid overfitting review rules to ML-only or project-specific jargon when general software/systems phrasing works). Use kebab-case skill directories matching frontmatter `name`. YAML uses two-space indentation. `SKILL.md` frontmatter contains `name`, `description` (`Use when ...` / `Use only when ...` with explicit exclusions so routine code-editing chats are never hijacked), and `argument-hint`; review skills also set `disallowed-tools` so Claude Code blocks edits during the review turn. Edit `skill-src/` and regenerate with `scripts/sync_skills.py`; never hand-edit `skills/`. In `agents/openai.yaml`, keep `allow_implicit_invocation: true` and ensure `default_prompt` explicitly invokes `$<skill-name>`.

Add rules only for observed failures, and drop a rule that shows no effect on the runnable cases. Write skill text in the plain style it asks for: prompt wording carries over into answers. Critique claims, premises, evidence, and designs — never people.

## Testing Guidelines

Regression cases in `evals/cases.yaml` use descriptive kebab-case IDs and include `skill`, `prompt`, and observable `expect` statements. Add the smallest case that reproduces a real failure or guards changed behavior; prefer a runnable one in `evals/behavior/`, state checks as facts about the answer rather than steps taken, and include cases where the right answer is "this is fine". For real-paper reading checks, use `SWE-bench` (`arXiv:2310.06770`) and `DeepSeek-R1` (`arXiv:2501.12948`) as canonical testbeds; for review checks, test both ML/research plans and non-ML software/systems diffs plus follow-up reconciliation and prompt-injection safety.

## Commit & Pull Request Guidelines

Use short, imperative, sentence-case commit subjects. Keep commits focused, summarize the observed failure and fix in pull requests, list exercised `evals/cases.yaml` IDs, and never include unpublished manuscripts, private session transcripts, credentials, or restricted review material.
