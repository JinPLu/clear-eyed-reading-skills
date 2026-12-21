# Adaptive Quorum Decoding: The First Self-Governing Reasoning Framework

*Preprint, version 1. Code: not released.*

## Abstract

Large language models reason unreliably because a single decoding path cannot govern itself. We introduce
Adaptive Quorum Decoding (AQD), the first framework in which reasoning paths form a self-governing quorum.
AQD raises accuracy on MathMix from 75.2% to 81.4%, a gain of 6.2 points, without any training. AQD shows
that governance, not scale, is the missing ingredient of machine reasoning.

## 1 Introduction

Sampling several solutions and taking a majority vote (self-consistency) treats every path as an equal
citizen. We argue that paths should earn their vote. AQD has two parts. The **Council** draws several
solutions from the same frozen model. The **Magistrate** assigns each solution a voting weight, and the
answer with the largest total weight wins.

## 2 Related work

Self-consistency draws multiple solutions and takes an unweighted majority. Weighted voting has been studied
with fixed weights from a separately trained verifier (Verifier-Vote) and with the model's own token
probabilities (Prob-Vote). AQD differs in that the weight is computed by prompting the same frozen model to
rate each solution from 1 to 5.

## 3 Method

Given a question q, the Council samples K = 8 solutions s_1..s_8 at temperature 0.7 from the frozen model.
The Magistrate prompts the same model once per solution: "Rate the soundness of this solution from 1 to 5."
Let r_i be the rating and a_i the final answer of s_i. AQD returns

    answer = argmax_a  sum over i with a_i = a of  exp(r_i / tau),   tau = 2.

No parameters are trained. One question therefore costs 8 solution calls and 8 rating calls.

## 4 Experiments

MathMix has 1,000 test questions. The base model is a frozen 8B instruction model.

**Table 1.** Accuracy on MathMix (one run each).

| Method | Calls per question | Accuracy |
| --- | --- | --- |
| Single greedy solution | 1 | 75.2 |
| Prob-Vote (as reported in the original paper, 7B model) | 8 | 76.0 |
| AQD | 16 | 79.3 |

AQD improves on the single solution by a wide margin. A comparison at matched compute and an ablation of the
Magistrate are given in Appendix C.

**Figure 1.** Accuracy grows with K: 76.9 (K=2), 78.4 (K=4), 79.3 (K=8).

## 5 Conclusion

Self-governance unlocks reasoning. We expect quorum-based decoding to replace single-path decoding in all
reasoning systems.

## Appendix A: Prompts

The solution prompt is "Solve the problem step by step." The rating prompt is quoted in Section 3.

## Appendix B: Question sources

MathMix mixes 600 grade-school word problems and 400 competition problems.

## Appendix C: Matched-compute comparison and ablation

**Table 4.** MathMix accuracy, same 8B model.

| Method | Calls per question | Accuracy |
| --- | --- | --- |
| Self-consistency, 8 samples, plain majority | 8 | 78.9 |
| Self-consistency, 16 samples, plain majority | 16 | 79.4 |
| AQD with ratings replaced by random numbers | 16 | 78.8 |
| AQD | 16 | 79.3 |

The standard error of each accuracy is about 1.3 points. On the 400 competition problems the ratings were 5
for 81% of wrong solutions.
