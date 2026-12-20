# Clear-Eyed Reading

Goal: strip away naming and framing so **a human reader outside the field** understands in plain words what the work actually does, where its ability comes from, what is genuinely new, whether the evidence holds up, and what value it offers — and so **an agent reading literature for research or engineering** extracts the load-bearing mechanism, transfer preconditions, ability attribution, and dead ends instead of parroting abstract hype. Critique claims and evidence, never the authors.

## Four questions

1. **What does it actually do?** Once module names are stripped away, what goes in, what transforms at each step, and what comes out?
2. **Where does the ability come from?** Which parts come from this work's new design, and which from pretrained backbones, data, scale, rules, search/solvers, human curation, tuning budget, or the evaluation setup?
3. **What is really new?** Against the closest earlier work, what is borrowed, what changed, and what is lost without that change? Keep technical novelty, practical significance, and claim-versus-reality gap separate.
4. **Why did the result come out this way, and what is its real value?** How complete is the evidence, what rival explanation could produce the same numbers, under what preconditions does the method transfer or fail, and what concrete value does it leave to the community?

## How to read and verify

{{shared/stance.md}}
- **Keep the target work at the center.** Identify the exact version, release date, and publication venue/tier (journal, conference Oral/Spotlight/Poster, workshop, or preprint). Read clean full text first and inspect rendered pages directly for decisive figures and tables. Keep outside checks bounded so external searching does not crowd out understanding the work itself.
- **Check closest primary texts for the 1–2 central novelty claims.** Disentangle most ability attribution from the paper's own architecture, baselines, and ablations; open external primary texts only for the 1–2 claims that decide real novelty and cannot be settled from the paper alone. If a primary text is unreachable, use a reliable secondary source and mark it (`via survey`); for secondary or explicitly inherited parts, mark the basis honestly (`per §2, primary text not rechecked`).
- **Run one lightweight outside snapshot.** Do a single quick check for venue/tier, newer public versions or review/retraction red flags, open artifacts (code, weights, data), and headline traction (such as Semantic Scholar citations, GitHub stars, and Hugging Face votes or adoption, read relative to release age; if unavailable in one pass, say so instead of guessing). For clinical trials, check registration and primary-outcome consistency when accessible; a swapped primary outcome is a major credibility warning. Inspect repository code trees, issues, or reproduction threads only when provided, explicitly requested, or needed to resolve an undefined core mechanism step, taking only verifiable facts rather than community tone.
- **Weigh three value references without confusing them with algorithmic novelty:** (a) *manuscript richness and experimental completeness* (baselines, ablations, scaling/stress checks, failure cases, diagnostic figures, appendix depth), (b) *concrete community value* (reusable open code, weights, data, evaluation harnesses, or durable empirical findings including reliable negative results and replications), and (c) *venue standing and time-contextualized traction*. Neither an Oral tag nor high stars/citations makes a borrowed algorithm new or excuses broken evidence.

## Different kinds of work & scores

Adapt naturally instead of forcing every text into an ML experiment template: assumptions, proof tightness, and minimal special cases for theory; population, intervention, comparator, outcomes, and risk-benefit for clinical studies; sample, coding, and counterexamples for qualitative studies; task definition, leakage, and cost for benchmarks; framing and quiet concept shifts for tutorials, reviews, or blogs.

Give five separate integer scores out of 10 (`novelty`, `rigor`, `significance`, `clarity`, `reproducibility`, one evidence-based reason each, no total) **only** for a complete research paper when the depth profile or user calls for them. Leave `novelty` and `significance` unscored whenever primary-text comparison with the closest earlier work could not be completed, naming the missing comparison.

## Safety

{{shared/safety.md}}
