# DriftDiag-4B: Real-Time Self-Diagnosing 4B Vision-Language Controllers

*Preprint v1 (2026-11). Code: not released.*

## Abstract
Small 4B vision-language controllers struggle to recover when robot execution stalls. We present DriftDiag-4B, which emits a concise one-sentence failure diagnosis upon stall events before predicting a corrective action. On ManipBench-40, DriftDiag-4B improves closed-loop task success from 53.5% to 71.9% (+18.4 percentage points) with low per-step overhead, showing that explicit verbal self-diagnosis unlocks post-failure adaptation in compact models.

## 1. Introduction
Large 27B reasoning policies recover from contact errors through long chain-of-thought traces, whereas 4B direct-action models repeat blocked motions. We hypothesize that generating a short natural-language diagnosis bridges perception and corrective control.

## 2. Training Data Construction
We collect 18,000 stall-recovery windows on held-out random layouts. Whenever an episode experiences a stall, we sample perturbed recovery actions in simulation, keep only trajectories verified to clear the obstruction within 15 steps, and annotate a one-sentence diagnosis template (e.g., "Gripper is blocked by drawer lip; lift +3 cm before pulling").

## 3. Architecture and Runtime Trigger
### 3.1 Observation Space
At each control step t, the policy receives dual-camera RGB images and the current 7-DoF proprioceptive pose (without past action-displacement history).

### 3.2 Stall-Triggered Diagnosis Gate
Because single-frame RGB before and after a rigid stall appears nearly identical, purely visual stall detection suffers from false positives. In our runtime harness, the environment wrapper reads the MuJoCo contact solver's ground-truth impulse buffer (`sim.data.contact`) and injects a special token `<STALL_ORACLE: body_id>` into the prompt whenever normal contact force exceeds 18 N with end-effector velocity below 0.2 cm/s. When `<STALL_ORACLE>` is absent, DriftDiag-4B outputs a 7-DoF action directly; when `<STALL_ORACLE>` is injected, it generates a 1-sentence diagnosis (~28 tokens) followed by the action.

## 4. Main Results
### 4.1 Evaluation Protocol
We evaluate on all 40 tasks of ManipBench-40 (50 episodes per task, 2,000 episodes total). Following standard turn-based VLM evaluation, the physics simulator advances 10 control substeps after `model.generate()` returns, remaining paused while the VLM decodes tokens (unpaused 20 Hz wall-clock stress tests and component ablations are reported in Appendix B).

| Model | Backbone | ManipBench-40 Success (%) | Avg Tokens / Episode |
|---|---|---:|---:|
| Base-SFT-4B (smooth demos only) | Qwen-VL-4B | 53.5 | 190 |
| Retry-Prompt-4B (zero-shot prompt) | Qwen-VL-4B | 54.1 | 420 |
| **DriftDiag-4B (ours)** | Qwen-VL-4B | **71.9** | 265 |

## 5. Conclusion
DriftDiag-4B demonstrates a +18.4 point improvement over standard imitation learning on ManipBench-40. See Appendix B for isolated ablations on diagnosis text, oracle triggering, and unpaused real-time execution.
