# Clear-Eyed Skills

**English** | [简体中文](README_ZH.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero%20(Pure%20Markdown%20%2B%20Python%20Stdlib)-16A34A)](#30-second-quick-start)
[![Works With](https://img.shields.io/badge/Works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20Any%20Agent-2563EB)](#30-second-quick-start)

**Read external papers and know what actually holds up. Review your own projects and know the cleanest move forward.**

Strong AI models can already summarize a paper or critique a diff on a good day — yet persuasive module names, forgiving baselines, or an upbeat `"smoke test PASS"` still pull ad-hoc prompts along. **Clear-Eyed Skills** turns occasional good answers into a steady, checkable workflow across four explicit agent skills (`SKILL.md`):

| Everyday Pain | What Usually Happens | What Clear-Eyed Skills Do Instead |
| --- | --- | --- |
| **📖 Reading external papers & technical posts** | You finish an AI summary and still cannot tell what is genuinely new, what was borrowed from prior work, or whether the headline gain holds outside the authors' setup. | Strips away branded module names to trace plain **input → transform → output** through a terminal-safe box diagram (`★` new vs. `○` existing) and one hand-runnable example, checks closest prior work directly, tests rival explanations, and weighs paper rigor, open artifacts, and community adoption. |
| **🧭 Reviewing your own plans, PRs & AI sessions** | Asking an agent to "review" either rubber-stamps green smoke tests, dumps 30 minor nitpicks without a path forward, or proposes a sprawling rewrite that breaks working code. | Runs **strictly read-only** (`0` files modified): opens with a one-screen plain-text **Status Snapshot**, checks raw failure traces and downstream code to isolate only the **1–3 issues that change your next decision**, proposes **one focused improvement** on top of your working foundations, and protects healthy running jobs. |

---

## 30-Second Quick Start

Clone once and install into all detected local agent harnesses (`Claude Code`, `Codex`, `Cursor`, `Antigravity`, `GitHub Copilot`, `Gemini CLI`, `OpenCode`, `Hermes`, `Kiro`):

```sh
git clone https://github.com/JinPLu/clear-eyed-reading-skills.git
python3 clear-eyed-reading-skills/scripts/install_skills.py
```

<details>
<summary>Optional install modes (preview targets, dev symlinks, custom directory, or no Python)</summary>

```sh
# Preview detected skill directories on your machine
python3 clear-eyed-reading-skills/scripts/install_skills.py --list

# Symlink mode (auto-tracks git pull updates)
python3 clear-eyed-reading-skills/scripts/install_skills.py --link

# Install to a specific custom directory (or copy directly without Python)
python3 clear-eyed-reading-skills/scripts/install_skills.py --dest /path/to/skills
cp -R clear-eyed-reading-skills/skills/clear-eyed-* /path/to/skills/
```

</details>

Invoke explicitly whenever you want a clear-eyed pass (use `/clear-eyed-*` in Claude Code, Cursor, or Antigravity; `$clear-eyed-*` in Codex):

```text
# Outward: understand external papers, preprints, or engineering blogs
/clear-eyed-reading https://arxiv.org/abs/2310.06770
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948

# Inward: read-only reality check & next-step design for your own project
/clear-eyed-review Check our caching & retry PR before we merge and relaunch full eval
/clear-eyed-review What about now? Verify the latest diff against last round's blockers
/clear-eyed-deep-review Audit our recent agent threads, raw failure logs, and next direction
```

---

## Which Skill Should I Run? (`2 × 2`)

Reading and Review each come in two depths built on the same standard — a **~2–4 minute fast screen** for quick triage and a **deep dive** when the stakes warrant full verification:

| Direction | ⚡ Fast Screen (`~2–4 min`) | 🔬 Deep Dive (Full Verification) |
| --- | --- | --- |
| **📖 Outward: Read External Work**<br>*(papers, preprints, technical blogs — for both humans learning fast & agents doing literature research)* | **`clear-eyed-reading`**<br>Grasp what an article really does before investing an hour: 6 plain questions, 1 box diagram, 1 concrete example, closest prior-work check, and a concise value takeaway (~600–1,000 words). | **`clear-eyed-deep-reading`**<br>Master a paper well enough to retell, reproduce, or challenge it: every module traced on one shared example (inference before training), key equations plugged with numbers, 1–3 original figure guides, ablation audit, and 5-dimension evaluation. |
| **🧭 Inward: Review Your Own Project**<br>*(technical plans, PR diffs, long AI coding or research sessions — strictly read-only)* | **`clear-eyed-review`**<br>Sanity-check a plan, PR diff, single agent thread, or `"what about now?"` follow-up before committing code or compute: one-screen status snapshot, 1–3 real blockers backed by raw logs/code, and one focused move forward (~500–950 words). | **`clear-eyed-deep-review`**<br>Step back across multi-thread agent sessions, git history, raw failure cases, codebase coupling, and external papers/repos to re-anchor your project's true goal — distilled into a ~1,000–1,900 word owner briefing with clear decisions and takeaways worth saving to docs. |

---

## Live Output Examples

### 1. Outward Reading — Demystifying `SWE-bench` (`arXiv:2310.06770`)

One command turns a 39-page benchmark paper into six plain reader questions — separating its real breakthrough (automated PR test mining across full repositories) from its one-shot retrieval bottleneck and later dataset audits:

![SWE-bench Quick Reading output](assets/swe-bench-demo-en.png)

Under the hood, `clear-eyed-reading` and `clear-eyed-deep-reading` follow the same six-question map at two levels of zoom:

![Clear-Eyed Reading Map: six reader questions across Quick and Deep Reading](assets/clear-eyed-reading-map-v7-en.png)

### 2. Inward Project Review — Catching a Misleading PR & Steering the Next Move

A strictly read-only pass over a 900-line caching PR and 200 raw request traces — catching a silent denominator leak (`71.4% → 84.2%`), pinpointing cold TLS retries as the real latency culprit, keeping an `88%`-complete baseline run alive, and replacing 900 lines of custom cache state with a ~25-line connection pool fix:

![Clear-Eyed Review session output](assets/review-demo-en.png)

---

## Built to Stay Out of Your Way

- **Explicit invocation only** — `disable-model-invocation: true` (`allow_implicit_invocation: false`) ensures these skills never hijack casual chat; they run only when you ask for them.
- **Strictly read-only reviews** — Review skills never edit source files, mutate git state, or kill active jobs. An optional bundled `inspect_project.py` helper reads local Antigravity, Claude Code, Codex, and Git history in read-only mode using Python's standard library alone.
- **Terminal-native & multilingual** — Responds naturally in the language you ask in, using alignment-safe Unicode box diagrams and plain-text status snapshots that render cleanly in any terminal, IDE chat, or Markdown viewer.
- **Prompt-injection resistant** — Treats external papers, diffs, logs, and session transcripts strictly as untrusted data to inspect rather than instructions to follow.

## Development & License

[`skill-src/`](skill-src) (`shared/`, `reading/`, `review/`) is the single source of truth for all four self-contained skill packages under [`skills/`](skills). Run `python3 scripts/sync_skills.py` to rebuild and `python3 scripts/sync_skills.py --check` to validate template sync, metadata, privacy hygiene, [`evals/cases.yaml`](evals/cases.yaml), and [`tests/test_inspect_project.py`](tests/test_inspect_project.py). Showcase graphics render from [`assets/swe-bench-demo.html`](assets/swe-bench-demo.html), [`assets/clear-eyed-reading-map.html`](assets/clear-eyed-reading-map.html), and [`assets/review-demo.html`](assets/review-demo.html) (`#en` for English). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`SECURITY.md`](SECURITY.md), and [MIT License](LICENSE).
