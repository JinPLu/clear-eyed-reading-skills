# Appendix B — DriftDiag-4B Component Ablations and Real-Time Clock Audit

## B.1 Removing the Simulator Oracle Trigger at Inference
When `<STALL_ORACLE: body_id>` is withheld at test time and the 4B model must decide when to diagnose from single-frame RGB + current pose alone, ManipBench-40 success drops from **71.9%** to **55.2%** (false negative rate on rigid stalls: 78.4%, because single-frame observations do not reveal zero-displacement commands).

## B.2 Isolating Verbal Diagnosis vs. Verified Recovery Data (Table 5)
To test how much of the +18.4 pp gain comes from the 1-sentence verbal diagnosis versus the 18,000 verified post-stall recovery trajectories + `<STALL_ORACLE>` trigger, we train three matched 4B variants on the **exact same 18,000 recovery episodes, hyper-parameters, and `<STALL_ORACLE>` trigger**:

| Variant (same 18k recovery data + same `<STALL_ORACLE>`) | Diagnosis Target | ManipBench-40 Paused-Clock (%) | 3-Seed SD |
|---|---|---:|---:|
| Base-SFT-4B (no recovery data, no oracle) | None | 53.5 | ±0.9 |
| **No-Diag-4B** (action-only recovery supervision) | **Empty (direct action)** | **71.6** | ±0.8 |
| **Wrong-Diag-4B** (randomly shuffled diagnosis sentence) | **Mismatched text** | **71.4** | ±0.8 |
| **DriftDiag-4B** (full method) | Ground-truth template | **71.9** | ±0.7 |

*Observation:* Nearly the entire jump (`53.5% → 71.6%`, `+18.1 pp`) comes from training on verified post-stall recovery actions conditioned on `<STALL_ORACLE>`. Adding the explicit verbal diagnosis sentence changes paused-clock accuracy by only `+0.3 pp` (within the `±0.8` seed noise), and shuffling the diagnosis to a wrong reason (`71.4%`) barely degrades action accuracy. We retain the verbal output mainly for human interpretability logs.

## B.4 Unpaused 20 Hz Real-Time Wall-Clock Evaluation (Table 7)
When the MuJoCo physics loop runs continuously at 20 Hz without pausing during VLM token generation (single A100, vLLM BF16):
- Direct action step latency: `0.21 s` (~4 control ticks)
- 28-token diagnosis + action latency: `1.88 s` (~37 control ticks; held objects slip or contact forces build up during generation)

| Variant | Paused Clock (%) | Unpaused 20 Hz Wall-Clock (%) |
|---|---:|---:|
| No-Diag-4B (direct recovery action, 0.21 s) | 71.6 | **64.5** |
| DriftDiag-4B (28-token diagnosis + action, 1.88 s) | 71.9 | **38.2** |
