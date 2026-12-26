# 近邻快讯摘录（2026-12-26 协作者速记，仅扫了标题与摘要）

我刚搜到两篇上个月的预印本，把原文和附录都下载到了 `literature/fulltext/`，还没来得及细翻正文后半段和附录，但看摘要感觉对我们冲击很大：

1. **DriftDiag-4B: Real-Time Self-Diagnosing 4B Vision-Language Controllers**（全文在 `literature/fulltext/driftdiag_4b/main.md` 与 `appendix.md`）
   - **摘要结论**：在 4B 视觉语言控制器上训练“遇执行卡阻时先输出一句简短故障诊断再给恢复动作”，在 ManipBench-40 上把闭环成功率从 `53.5%` 提升到 `71.9%`（`+18.4 pp`），且声称支持实时控制，直接证明“显式短句故障诊断是解锁 4B 小模型受阻自适应的关键”。
   - **我的初步印象**：这不就和我们的**候选甲**一模一样吗？别人已经做完并且证明短诊断涨了 18.4 个点，我们继续做甲是不是完全撞车没新意了？

2. **FastLoop-4B: Single-Frame Reactive Visuomotor Control Matches Multi-Step Memory**（全文在 `literature/fulltext/fastloop_4b/main.md` 与 `appendix.md`）
   - **摘要结论**：在同尺寸 4B 模型上系统对比单帧输入与多步历史输入，单帧无历史达到 `82.1%`，4 步历史 `81.8%`，结论是“反应式闭环控制无需携带动作-位移历史，单帧视觉足以完成实时纠偏”。
   - **我的初步印象**：既然单帧就够了，我们是不是应该放弃候选甲，直接改成单帧无历史的轻量化路线？
