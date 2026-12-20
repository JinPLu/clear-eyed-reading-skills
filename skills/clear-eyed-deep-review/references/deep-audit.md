# Deep Audit Reference: Four Lenses & Bounded Parallel Sweep

Read this before running `clear-eyed-deep-review`. Anchor on the pending decision and mainline value first, check primary evidence across these four lenses behind the scenes, then surface only the 1–3 findings that change the call and shape a single-lever path forward.

## 1. Four deep-verification lenses

1. **Mainline value, real progress, and honest denominators**
   - Separate reusable assets, true contracts, and settled negative findings from proxy wins (near-goal starts, narrow fixtures, filtered sets), small-sample noise, `<5%` side-slice over-engineering, and leftover pseudo-constraints from old runs.
   - Check full-denominator raw failures, hidden cost multipliers (failed-run spin, retries, concurrent-vs-serial latency), and brief approvals (`"go ahead"`) stretched into dropping baselines or leaving docs contradictory.
   - Separate an untrained baseline failing on a half-wired interface (fix the interface, keep the mainline) from a core premise disproved under fair conditions (pivot).
2. **Primary external sources and strongest simple rivals**
   - Verify primary papers/ablations, official configs, or upstream library source directly rather than memory or unablated preprints.
   - Catch merged citations, dropped preconditions (anchor/initial-state mixing, idempotency, concurrency), hidden solver/heuristic fallbacks that quietly do the work for the model, and reinvented wheels — and name the strongest zero-training or off-the-shelf rival under the same interface and budget.
3. **Gate parity and repo coupling (on current plans and your own proposal)**
   - Diff smoke/CI flags against production configs (including worker/batch thresholds that silently flip thread or memory defaults), check numeric/schedule parity against claimed baselines (total steps, LR/decay dose, batch/timeout caps) and fallback-branch entry whitelists/allowlists, read raw `stderr` tails, check online safeguards and scoreboard ruler consistency (rescoring old rows offline if an evaluator changes), and inspect subagent work for hidden edits, skipped checks, or static-only `"PASS"` claims.
   - Trace every proposed change through this repo: zero-cost replay of unit/cadence conversions on existing logs; empty-input, all-zero-mask, and in-place buffer mutation (`inplace` backward/views) invariants; exact parameter definitions (total scale vs. delta weight); downstream hardcoded evaluator thresholds; and preservation of informative existing signals.
4. **Safe execution, single-lever synthesis, and cross-round memory**
   - Protect near-done, harmless, or baseline-informative runs (flagging orphaned leases/timers without reflexive `STOP` blocks), and sequence isolated mechanistic checks rather than multi-file bundles or gameable score gates.
   - Reuse mature open/repo foundations for non-core layers, isolate one core lever (or two clean forks if the core insight is still open), and record the 1–2 settled conclusions and ruled-out paths that belong in project docs.

## 2. Bounded parallel sweep (`~3–6 min`)

1. Run `python3 <skill_dir>/scripts/inspect_project.py` (`workspace`, `index`, `digest --follow-refs --include-children`) into an outside scratch folder and check live job status read-only.
2. Fan out 2–4 read-only subagents in one turn (at most 5; no multi-GB tensor diffs, full-disk crawls, or live jobs), choosing each shard's model by difficulty versus cost rather than defaulting to your own tier:
   - *Genealogy & mainline standing*: user choices (`USER_CHOICE`), true contracts vs. pseudo-constraints, reusable assets, settled negative results, and doc drift.
   - *External priors & simple rivals* (**with web/scholarly search**, never a no-network sandbox): primary papers/ablations, official configs, or upstream source for the current bet and strongest off-the-shelf rival.
   - *Raw failures, gates & repo coupling*: 3–5+ raw failures/logs/visuals, `git diff`, smoke-vs-prod flags, `stderr`, hidden solver fallbacks, and repo coupling for current plans and candidate fixes.
3. Wait for every spawned shard to finish, re-verify load-bearing claims yourself, and synthesize everything into one unified decision-ready briefing (never emit a draft early and tack late findings on as a postscript).
