# Mainline

**Claim**: Cross-view fusion makes a small classifier more accurate on unseen camera angles at equal training cost.
**Why it matters**: Teams that cannot afford a larger model would add fusion instead.
**Evidence**: TriFuse beats the baseline by 3.1 points over 5 seeds; the ablation confirms fusion is the cause.
**Drop it if**: with the baseline trained as long as TriFuse, the gain is under 1 point over 3 seeds.
**Next**: equal-cost comparison on the small backbone.
**Ruled out**: larger backbone. It hides whether fusion or size helps; reopen only after an equal-cost gain on the small one.
Chosen 2026-08-14: "small model first, equal cost, no scaling until that holds"
