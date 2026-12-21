# Where problems usually hide

Use this as a prompt for where to look, not as a checklist to report on. Skip what does not apply. Only findings that change the owner's decision reach the briefing.

## Goal and history

- The goal shrank along the way: a proxy, a filtered subset or an easy starting point now stands in for the real target.
- A limit from an early smoke test is still treated as a requirement.
- An idea is proposed again after the project ruled it out, or a finished asset was dropped without a decision.
- Documents, status pages and code disagree about what is running or what was decided.

## Results

- Failed, timed-out or crashed cases are missing from the total, or the number of seeds or samples is smaller than stated.
- The two sides had different steps, learning-rate schedules, data, retries, sampling calls or timeouts. Shortening a schedule also changes the total amount of learning.
- The scorer changed and older rows were not scored again.
- A solver, rule, clamp or default quietly corrects the output and gets counted as the model's skill.
- Good offline numbers come from test data that resembles the training or generated data.
- Cost leaves out failed attempts, retries or serial waiting.

## Settings and wiring

- The smoke test or CI turned off the feature it was meant to test, or ran with fewer workers, shorter inputs or smaller batches than production. Some defaults change once a worker or batch threshold is crossed.
- A config key is misspelled, ignored or overridden. Compare the settings printed at run time with the file.
- A fallback path names a region, model or task that its allow-list rejects.
- An empty input, a mask that removes everything, or a buffer changed in place breaks a later step.
- A change in units, colours, formats or names breaks an evaluator or consumer further down.

## Work written by agents

- "Verified" or "PASS" with no command, log or number behind it, or a check that only read the code.
- Part of the task was skipped, and the summary says it is complete.
- Parameters, thresholds or plots were adjusted until the result looked right.
- A formula, limit or default was copied from another setting without checking that its conditions hold here.
- One error was found and fixed, and the search stopped there.

## Outside sources

- Two papers were merged into one claim, or a required condition was lost on the way.
- The project's own research notes already answer the question.
- A mature library, a rule or a neighbouring field already solves it. Name the strongest option that needs no training or new code, under the same interface and budget.
- A thin preprint without ablations carries a large decision.
