# 祛魅 Skills（Clear-Eyed Skills）

[English](README.md) | **简体中文**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Harness](https://img.shields.io/badge/支持平台-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20任意%20Harness-2563EB)](#极速上手)

**向外剥掉外部论文的命名包装，向内剥掉自己项目与 Agent 线程的报喜滤镜。**

随手让大模型读外部论文，容易顺着作者起的新名字当复读机；随手开个新线程复查自己的项目，也容易跟着原线程的“门禁全绿”一起乐观背书，甚至在抓出一个旧 Bug 后拍脑门推一个没验过前提的新坑。**祛魅 Skills（Clear-Eyed Skills）** 基于同一套“先剥包装跑通机制、一手原文对账反事实”的思想内核，提供四个零依赖的显式 Agent 技能（`SKILL.md`）：

- **向外读外部工作（`clear-eyed-reading` · `clear-eyed-deep-reading`）** —— 兼顾**人类零背景读懂**与 **Agent 调研抓准重点**：把模块还原成“输入 → 变换 → 输出”，配终端零错位的 Unicode 框线图（`★` 新增 / `○` 借用）和一个能手算走完的贯穿小例子；直接读最近邻原文拆清能力归属、成立前提与真实增量，追问替代解释，并综合期刊/会议档位、实验完整度、开源资产与社区热度衡量真实价值。
- **向内审自有项目（`clear-eyed-review` · `clear-eyed-deep-review`）** —— 默认**严格只读**，承担**现状祛魅、主线纠偏与下一步方案推进**：先锁定待拍板的决定并独立回扣项目主线价值（既防轻易保守降级，又防“一病一药”缝出五合一工程拼盘），首屏直出总判断与一屏纯文本 ASCII 快照卡；只留改变决定的 1–3 个真矛盾，将后续方案收束为“成熟底座直接复用 + 单一核心发力点”，落笔前自带最强朴素对手、本仓接线耦合与最小关键验证三项自检，保护无害在途任务并沉淀写回项目文档的决定与理由。
- **跨宿主零绑定，默认安全** —— 自包含目录，仅显式调用触发（`/clear-eyed-*` 或 `$clear-eyed-*`），跟随提问语言，将文章、代码、日志与会话记录一律视为不可信材料。复查技能附带可选的纯 Python 标准库取证脚本 `inspect_project.py`，原生兼容 Antigravity、Claude Code、OpenAI Codex 本地会话与纯 Git 仓库。

## 极速上手

```sh
git clone https://github.com/JinPLu/clear-eyed-reading-skills.git
python3 clear-eyed-reading-skills/scripts/install_skills.py
# 开发软链模式：python3 clear-eyed-reading-skills/scripts/install_skills.py --link
# 或无需 Python 直接复制：cp -R clear-eyed-reading-skills/skills/clear-eyed-* <你的skills目录>/
```

按场景显式调用（`--list` 预览检测到的安装目录，`--dest <dir>` 指定任意平台目录）：

```text
# 向外：祛魅阅读外部论文、预印本或技术博客
/clear-eyed-reading https://arxiv.org/abs/2310.06770       # 约 2 分钟首屏快筛（Codex 等用 $clear-eyed-reading）
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948  # 逐模块、带公式代值与关键原图的完整精读

# 向内：只读冷静复查自有方案、PR 改动或 Agent 会话线程
/clear-eyed-review 动手写代码前先复查这套重试与缓存改造方案的前提
/clear-eyed-review 现在呢？对照上一轮 P0 销账核验最新提交
/clear-eyed-deep-review 上线/投大任务前拉通复查项目历史讨论、原始失败日志与外部文献前提
```

## `2 × 2` 祛魅技能矩阵

| 方向 | ⚡ 快筛档（约 2–4 分钟，严格预算封顶） | 🔬 深挖档（全链路穿透） |
| --- | --- | --- |
| **向外看外部材料**<br>*(论文 / 博客 / 报告)* | **`clear-eyed-reading`**<br>正文主干+实验完整度快扫；核对 1–2 篇决定性近邻原文 + 一次发表档位/开源/热度快检；约 900–1,500 字、1 图 1 例、≤1 公式 | **`clear-eyed-deep-reading`**<br>正文全文、决定性原图与核心附录（外部保持同级轻量上限）；共用同一例子走通（先推理后训练）、关键公式代数字、1–3 张原图导读与五维评分 |
| **向内审自有项目**<br>*(方案 / PR / Agent 讨论)* | **`clear-eyed-review`**<br>单方案/PR/单线程或“现在呢？”增量快审（~700–1,400 字、≤1 张小表）；首屏 ASCII 快照卡，直查 2–3 个原始坏样本、仓内耦合与 1–2 个外部一手参照，给出单核推进建议；零子代理发散 | **`clear-eyed-deep-review`**<br>穿透跨线程谱系、3–5+ 原始坏样本全分母、仓内耦合与外部一手文献/官仓（可选 2–4 路有界并行核验）——独立重锚主线价值、拒绝保守降级与多补丁拼盘，蒸馏为 ~1,500–2,800 字简报（首屏 ASCII 快照卡、单核路线对标强朴素基线、拍板项与文档沉淀结论） |

## 阅读档运行示例（`SWE-bench`）

![SWE-bench 快速导读运行示例](assets/swe-bench-demo-zh.png)

![祛魅阅读地图：六个读者问题，快速导读与完整精读](assets/clear-eyed-reading-map-v7.png)

## 维护与贡献

[`skill-src/`](skill-src)（`shared/`、`reading/`、`review/`）是唯一指令源码；运行 `python3 scripts/sync_skills.py` 生成 [`skills/`](skills)，运行 `python3 scripts/sync_skills.py --check` 一次性校验模板同步、frontmatter、开源脱敏卫生、[`evals/cases.yaml`](evals/cases.yaml) 与 [`tests/test_inspect_project.py`](tests/test_inspect_project.py) 单元测试。阅读配图由 [`assets/swe-bench-demo.html`](assets/swe-bench-demo.html) 与 [`assets/clear-eyed-reading-map.html`](assets/clear-eyed-reading-map.html) 渲染（加 `#en` 为英文版）。详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)、[`SECURITY.md`](SECURITY.md) 与 [MIT License](LICENSE).
