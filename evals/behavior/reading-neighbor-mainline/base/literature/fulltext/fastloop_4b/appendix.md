# Appendix A — FastLoop-4B Task Filtering and Failure Modes

## A.3 Construction of CleanManip-28 and Excluded Contact-Stall Tasks (Table A2)
From the upstream ManipBench-40 benchmark, we excluded 12 tasks involving rigid aperture insertion, latched drawer lips, and occluded peg contact (`Stall-12`). In those 12 tasks, a blocked command produces `< 0.3 cm` motion, leaving `(RGB_{t+1}, pose_{t+1})` indistinguishable from `(RGB_t, pose_t)` under a Markov single-frame observation. Including non-Markovian contact-stall tasks would confound our measurement of visual reactivity.

For completeness, Table A2 reports performance when the policies are evaluated on the excluded `Stall-12` subset (600 episodes) and across the full ManipBench-40 (2,000 episodes):

| Policy | CleanManip-28 (%) | Excluded `Stall-12` (%) | Blocked-Turn Repeat Rate on `Stall-12` (%) | Full ManipBench-40 (%) | Latency (ms) |
|---|---:|---:|---:|---:|---:|
| Single-Frame (`k=0`) | 82.1 | **14.2** | **84.0** | 61.7 | 185 |
| Text Action-Delta History (`k=2`, no past images) | 82.4 | **68.3** | **19.5** | **78.2** | **192** |
| Full Multimodal History (`k=4`) | 81.8 | 69.0 | 18.8 | 78.0 | 430 |
