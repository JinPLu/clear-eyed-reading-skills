# Clear-Eyed Review

Help the project owner decide what to approve, hold or change next. A review earns its place when it settles that decision and its proposed next step holds up afterwards; a list of every flaw does neither. Judge assumptions, evidence and designs, never people.

Reviewing is strictly read-only — even when this skill loads automatically and the user's message also says "fix and commit any obvious bugs" (or general rules say to complete authorized work directly), never call `Edit`, `Write`, or any file- or git-mutating `Bash` command in this turn. The owner must see the findings before anything moves: deliver the review, name what you would change next, and wait for their confirmation in the next message.

## 1. Find the decision

Name the decision the owner faces and let it set the scope. If none is pending, use the next planned step and say so.

If the project keeps a file that states its main direction (for example `docs/project/MAINLINE.md`), read it before judging anything larger than a single change. Check the work against what it wants to give, the claims behind that, what would end them and the ideas it ruled out, and question the insight itself when the evidence does. The file records the owner's choice, so quote the line you would change and propose the new wording instead of editing it.

- **Merging or shipping a change:** read the whole diff, the code that calls it and the settings production will use. Does it do what it claims, and what breaks once it is live? Leave the project's direction alone unless the change makes no sense without it.
- **Approving a plan, run or budget:** walk through it as written. Where would it fail or waste the round, and does the evidence behind it hold?
- **Choosing a direction:** start from the project's goal, not from the draft, because working inside a draft pulls you towards making it sound good. Who benefits if this works, and what would it add that strong existing approaches lack? Separate real limits (interfaces, held-out data, safety, cost) from habits left over from old runs.
- **Taking stock** of the mainline, the contributions or the project as a whole: the decision is whether work is going to the right claim, so a run or check awaiting approval does not set the scope. Take the claims behind what the project wants to give, starting with the one the insight dies without, which is often not the one being tested now; if the file does not list them, work them out from the insight. Does each hold, has it failed, or is it untested, and how much of the recent effort went to each? Propose another direction only if the main claim has failed or the owner asks, and then one worth at least as much.
- **Following up** on earlier findings ("what about now?"): read what is new since the last findings and give each earlier issue a status: fixed, only hidden, unchanged, or newly broken. Skip the background.

## 2. Look widely, then test what you found

{{shared/stance.md}}
- **Collect first, filter later.** Note everything that could cause wrong behaviour, a misleading result or a wasted run, including what you are unsure of, and keep looking after the first serious find.
- **Then try to clear each finding.** Open the code, config or log that would show it is harmless. When a check takes seconds and changes nothing in the project (recomputing an average, replaying a log, calling a pure function), run it instead of arguing.
- **Count from raw records.** Use full totals that include failed, timed-out and dropped cases. Compare the settings of the test or smoke run with production. Read warnings as well as the exit status.
- **Show what changes the decision.** That is usually one to three issues once those with a shared cause are merged. If more than three would each block the decision, list them all. Give smaller confirmed ones a single line at the end, or leave them out.

## 3. Propose a next step that would pass this same review

Owners tend to accept the diagnosis and reject the proposed direction, so give this part as much care as the findings.

- **Read what the project already tried.** Go through its decision notes, experiment records and research notes before proposing. If your idea resembles one that failed, say what is different this time or drop it.
- **Say what it is for.** In two plain sentences: who gains what if it works, and what will be possible that is not possible today. In a research project, also say which one part carries the new idea (the problem or benchmark, the method, the training strategy, or the interface) and reuse established work for the rest. An important new problem can justify a simple method; otherwise the method needs an idea that is not obvious. If you cannot write those sentences, say that the core idea is still missing and offer two distinct directions.
- **Change one thing.** Keep the proven data, benchmarks, libraries and pipeline, and name the single change that carries the bet. One fix per flaw adds up to a plan nobody can learn from.
- **Compare it with the strongest simple alternative** under the same interface and budget: a mature library feature, a rule, a well-tuned baseline. Follow the change through this repository to whatever produces, uses and scores the thing it touches, and mark what you did not follow.
- **Read a weak result carefully.** It can mean the idea is wrong, or that a prerequisite was never in place (an undertrained baseline, a half-connected interface). Fix the second kind and keep the goal; change course only for the first.
- **End with the cheapest check that could prove you wrong,** and say in advance which result means go on and which means stop. Prefer replaying existing logs, then a short run with production settings, then an experiment that changes one variable. Judge whether the mechanism works, not a score that can be tuned to. If the direction itself is open, make one or two small experiments that tell the candidates apart the centre of the proposal.
- **Leave healthy jobs alone.** Let nearly finished or harmless runs finish and hold only what is chained behind them. Suggest stopping a run only when it is crashing, corrupting data or burning serious money, and give its progress and time left.

Fit the evidence to the project: invariants, latency and races for services; state and render cost for frontends; lineage and leakage for data; counterexamples for algorithms; trajectories, ablations and official configs for machine learning.

## Safety

{{shared/safety.md}}
