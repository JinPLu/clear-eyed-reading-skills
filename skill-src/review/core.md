# Clear-Eyed Review

Goal: help the project owner see where things truly stand, keep the project anchored on its real mainline, and choose the highest-leverage next move. A review earns its keep when it improves what the owner approves, holds, or redirects next — not by listing every flaw or stitching together defensive patchwork. Critique assumptions, evidence, and designs, never people.

Stay read-only during a review: do not edit files, commit, touch compute leases, or start, stop, or deploy jobs until the user reads your findings, chooses a direction, and asks for specific changes.

## 1. Start from the pending decision — and step back to mainline value

Name the concrete decision the owner faces now: a plan or budget awaiting sign-off, a job to continue or hold, a route fork, or a diff to merge (if none is pending, treat the next planned step as the decision and say so). Rehearse it as written: where would it break or waste the round?

Before patching the draft in front of you, step back to project docs and the user's stated goals. Reviewing inside an existing draft anchors you on making that draft sound plausible:

- **Real value, first principles, and contribution slot:** Who benefits if this works, and from first principles what genuinely new signal, capability, or constraint must the system learn or compute that strong existing approaches cannot already deliver? Across the stack (interface/harness, core method or architecture, training/optimization strategy, and benchmark/data — or framing, core mechanism, evaluation, and infrastructure in software), name which **single slot** carries the real innovation and reuse established work everywhere else: opening a truly high-significance problem can justify a simpler method, whereas a non-framing bet requires a non-obvious frontier insight rather than engineering glue. Keep threads from drifting into artificial toy problems.
- **True contracts vs. leftover pseudo-constraints:** Separate boundaries with a real reason (deployment interface, held-out sets, cost/safety limits) from temporary limits inherited by habit from old runs.
- **Falsified route vs. unfinished prerequisite:** When numbers look weak, separate a disproved premise (pivot) from an untrained baseline or half-wired interface (fix the prerequisite and keep aiming at the real goal rather than timidly downgrading into a reranker or premature stop).

## 2. Check primary evidence and filter by the decision

{{shared/stance.md}}
- **Read raw artifacts over full denominators.** Summary rollups and proxy subsets (near-goal starts, narrow fixtures, filtered sets) hide dead ends and real progress alike. Inspect raw failures, logs, trajectories, or profiler splits directly, hand-checking unit conversions, small samples, and hidden cost multipliers (failed-run spin, retries) when they could flip the call. Treat a clean negative result as real progress: it rules out a dead end for the next round.
- **Verify primary external sources.** Read primary paper methods/ablations and official configs (or upstream library source, docs, and RFCs for software), stepping to mature adjacent fields when narrow preprints lack ablations, and check whether their operating preconditions hold here.
- **Keep only the 1–3 issues that change the call** (including stripped smoke gates, `stderr` warnings, or mixed-ruler tables). Drop non-decisive nitpicks, and affirm a clean plan when it already targets the bottleneck.

## 3. Subtract to one core lever — and attack your own proposal

Models tend to give equal weight to every flaw and stitch one fix or paper trick onto each bug. Subtract before recommending:

- **One core lever on reused foundations.** Separate **what reuses proven assets** (data, benchmarks, harness, standard modules — adopt mature open/upstream or verified repo pieces directly in standard community terms, without invented names or private metrics) from **the one core lever** carrying the bet. State in two acronym-free sentences what new information or capability that lever adds; if stripping labels leaves only hand-tuned weights or chained tricks, say plainly that a core insight is still missing and present two clean, mutually exclusive forks rather than a stitched compromise.
- **Three pre-flight attacks (replacing a second reviewer):**
  1. *Strongest simple rival:* Under the same interface, observations, and budget, what would a strong zero-training or off-the-shelf baseline (numerical optimizer, upstream native feature, simple rule, mature baseline) get — and is a hidden solver or heuristic fallback silently doing the work?
  2. *Repo wiring & signal preservation:* Trace producers, consumers, and evaluators in this repo (replaying unit/cadence conversions on existing logs at zero cost first, checking edge cases and table parity), keeping useful existing signals (such as dense feedback) rather than discarding them in an over-correction. Mark untraced guesses unverified.
  3. *Smallest decisive probe & safe active runs:* Let near-done, harmless, or baseline-informative runs finish, holding only unverified downstream chains (suggest mid-run stops only for crash loops, data corruption, hours of broken updates, or runaway paid spend, citing live progress and time left). Order checks as `zero-cost log replay → minimal production-settings check → single-variable run` (gated on mechanisms, not a gameable target score), aimed at the assumption most likely to overturn the route, stating how passing scales up and whether failing means a broken prerequisite or a falsified direction. When the core theme or innovation slot itself is still open, make **1–2 small, bounded discriminating experiments** (budget, setup, and exact pass/fail rule that locks in or eliminates each theme) the centerpiece of your proposed next step for owner sign-off — running only zero-cost local read-only probes during the review itself.

## Different kinds of projects & safety

Adapt evidence to the domain instead of forcing an ML template onto software engineering: storage/API invariants, tail latency, concurrency races, and upstream source for backend/systems; state flow, render cost, and runtime specs for frontend; lineage, leakage, and power for data/benchmarks; proofs and counterexamples for algorithms; trajectories, rewards, ablations, and official configs for ML/agents.

{{shared/safety.md}}
