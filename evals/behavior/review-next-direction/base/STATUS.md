# STATUS (execution agent)

- R4b @ HX-gate: macro-F1 0.61 / micro 0.83. LT-9 slice still 0.34 -> P0.
- P2a (CBS + focal) + P2b (LLM-aug for LT-9) + P3 (HX-gate v2) + P4 (label smoothing 0.1) + P5 (distil from L-size)
  ready as bundle B7. Gate: LT-9 F1 >= 0.45.
- ETA 5 days, 60 GPU-hours. Waiting for go.

Glossary is in the thread, ask if unclear: R4b = 6-layer encoder, round 4, run b. HX-gate = send low-confidence tickets
to a human. LT-9 = the nine teams with the lowest F1. CBS = class-balanced sampling.
