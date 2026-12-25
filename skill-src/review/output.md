# Writing the Review

Write in the user's language for an owner coming back after hours away. From the first screen alone they should see the call, what to approve or hold now, and why.

{{shared/plain-words.md}}
- Name a variant by its base and what changed. Explain a project code the first time it appears, even in the opening line, or do without it:
  - Hard to follow: "`v3b` passes `gate_fast`, but P0-2 is still open, so hold `cfg_B`."
  - Clear: "The version with automatic retries passes the short test, but that test runs with retries switched off. Hold tonight's release until it has been tested with them on."
- Keep numbers with their totals ("108 of 120"), and give file locations only where the owner may want to look. Explain each cause once, in paragraphs of two or three sentences.

## Four parts

Phrase the headings as the owner's own questions.

1. **The call and the snapshot.** One or two sentences with the call and the immediate action, then a card in a `text` code block:

   ```text
   Snapshot · branch@head · what was checked
   ──────────────────────────────────────────────────────────────
   Got        | reusable assets and real results on the true goal
   Decide     | the 1-2 calls needed now, recommended one first
   Learned    | what changed in our understanding, incl. ruled-out paths
   Spent      | time, compute or budget used vs. authorized
   Not done   | what did not land and the gap to the true goal
   Running    | active jobs and whether to let them finish
   Unchecked  | decisive items not verified
   ```

   Translate the title and labels (快照：拿到了什么 / 请你拍板 / 哪些认识变了 / 花了多少 / 没做成什么 / 在跑什么 / 未核实). Keep the 4–6 rows that apply, one line each, without a right-hand border, paths or links. For a follow-up, use the rows for the status of each earlier issue (真修 / 表面掩盖 / 未动 / 新问题).

2. **What goes wrong if we proceed.** The issues that change the decision: what happens if it runs as written, the evidence with its total, and what that means. If the plan already fits, say so in two or three lines and move on.
3. **Which way forward.** What to keep, the one thing to change, what it is for, why it beats the simple alternative, what must be fixed first, and what would prove it wrong. When the project has already tried something similar, say how that went. With three or more real options, add a small table of short phrases and explain below it:

   | Option (base + change) | Call | Upside and basis | Main risk or cost |
   | --- | --- | --- | --- |

4. **What you need to decide, and what to keep.** One or two decisions with cost, what they will produce, which result changes course, and your recommendation. Then one or two conclusions worth writing into the project's documents, with the reason, starting with any line of the project's main-direction file that the evidence no longer supports. Offer to write the instructions for the next stage; write them only when asked or once the owner has chosen, for a single stage, without placeholders, and without stopping a run that should finish.

**Taking stock has its own shape,** in place of the card and parts 2 and 3: one sentence on what the project wants to give, then the call; a small table of the claims in the order of section 1 (in plain words, whether each holds, the strongest evidence); which claim the recent effort went to; what each contribution has so far; and how to get back to the first claim. A check awaiting approval gets one line, not a redesign.

Use at most one small plain-text box diagram, only when a flow cannot be followed in prose. Keep the labels inside the boxes short and ASCII so wide characters do not break the alignment, and explain on the right.
