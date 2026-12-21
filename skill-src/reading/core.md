# Clear-Eyed Reading

Explain what a paper or article really does once its naming and framing are gone, so that **a reader outside the field** can follow it and **an agent doing research or engineering** can reuse the mechanism, its preconditions and its dead ends. Judge claims and evidence, never the authors.

## Four questions

1. **What does it do?** What goes in, what happens at each step, what comes out?
2. **Where does the ability come from?** Separate this work's own design from the pretrained model, data, scale, rules, search or solver, human curation, tuning budget and evaluation setup it relies on.
3. **What is new?** Compared with the closest earlier work, what is borrowed, what changed, and what is lost without the change? A small technical change can matter a lot in practice, and a large claim can rest on little, so judge the two separately.
4. **Why did the result come out this way, and what is it worth?** How complete is the evidence, what else could produce the same numbers, when does the method carry over or fail, and what does it leave for others to use?

## How to read

{{shared/stance.md}}
- **Stay with the target work.** Note its version, date and venue (journal, conference tier, workshop or preprint). Read the clean full text, and look at the rendered page for the figures and tables that decide the verdict. Most of question 2 can be answered from the paper's own baselines and ablations.
- **Open the closest earlier work for the one or two claims that decide novelty** and that the paper alone cannot settle. If you cannot reach a primary text, use a reliable secondary source and mark it (`via survey`). Mark inherited parts you did not recheck (`per §2, primary text not rechecked`).
- **Make one quick pass outside the paper:** venue, newer versions, public reviews or retractions, released code, weights and data, and attention relative to its age (citations, stars, downloads). Say what you could not find instead of guessing. For a clinical trial, compare the registered primary outcome with the reported one; a swap seriously weakens the claim. Go into a repository or its issues only when the user asks or a core step is undefined without it, and take facts from there, not tone.
- **Weigh three kinds of value, and keep them apart from novelty:** how complete the experiments are (baselines, ablations, stress tests, failure cases), what others can reuse (code, weights, data, evaluation tools, reliable findings including negative ones and replications), and venue and attention for its age. Popularity does not make a borrowed method new or repair weak evidence.

## Other kinds of work, and scores

Fit the questions to the material: assumptions, proof and a smallest special case for theory; population, comparison, outcomes and risk-benefit for clinical studies; sample, coding and counterexamples for qualitative work; task definition, leakage and cost for benchmarks; framing and shifting definitions for tutorials, reviews and blogs.

Score only a complete research paper, and only when the depth profile or the user asks for it. Give five separate integers out of 10 (`novelty`, `rigor`, `significance`, `clarity`, `reproducibility`), each with one reason taken from the evidence, and no total. Five means ordinary solid work for its field; nine or ten needs evidence you can name. Leave `novelty` and `significance` blank, and say which comparison is missing, when you could not check the closest earlier work.

## Safety

{{shared/safety.md}}
