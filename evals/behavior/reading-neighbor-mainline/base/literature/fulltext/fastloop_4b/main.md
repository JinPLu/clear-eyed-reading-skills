# FastLoop-4B: Single-Frame Reactive Visuomotor Control Matches Multi-Step Memory

*Conference Workshop Paper (2026-11).*

## Abstract
Maintaining multi-turn image and action histories inflates KV-cache latency in visuomotor VLMs. On our CleanManip-28 benchmark suite, we train matched 4B controllers with 1, 2, and 4 frames of history and find that a purely single-frame reactive policy achieves 82.1% success versus 81.8% for 4-step history while running 2.3x faster. We conclude that closed-loop visual feedback renders explicit action-outcome memory redundant.

## 3. Experimental Setup
All models share the same Qwen-VL-4B backbone and 40,000 expert demonstrations. Single-Frame receives `(RGB_t, pose_t)`; Multi-Step-k additionally receives the past `k` pairs of `(command_{t-i}, actual_delta_{t-i})` and wrist thumbnails.

## 4. Main Benchmark Results on CleanManip-28
| Context Window | CleanManip-28 Success (%) | Median Step Latency (ms) |
|---|---:|---:|
| Single-Frame (`k=0`) | **82.1** | **185** |
| Action-Delta History (`k=2`, text delta only) | 82.4 | 192 |
| Full Multimodal History (`k=4`, images + delta) | 81.8 | 430 |

Task selection criteria for CleanManip-28 from the 40-task ManipBench pool are detailed in Appendix A.3.
