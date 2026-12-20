# 祛魅 Skills（Clear-Eyed Skills）

[English](README.md) | **简体中文**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![零依赖](https://img.shields.io/badge/依赖-零第三方依赖（纯%20Markdown%20%2B%20Python%20标准库）-16A34A)](#30-秒上手)
[![支持平台](https://img.shields.io/badge/支持平台-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20任意%20Agent-2563EB)](#30-秒上手)

**读外部论文，不再读完仍不知该信什么；审自己项目，不再被“测试全绿”哄着走弯路，也不止于挑刺找茬。**

如今的大模型单次总结论文或挑代码毛病已经不弱，但一旦遇到包装华丽的模块命名、精挑细选的对比基线，或是项目线程里乐观的“冒烟测试全绿”，随手提问很容易顺着材料的口径一起跑偏。**祛魅 Skills（Clear-Eyed Skills）** 把“偶尔答得好”变成一套稳定、可核对的工作方式，提供四个零依赖的 Agent 技能（`SKILL.md`）：

| 日常高频痛点 | 随手问 AI 常见的问题 | 祛魅 Skills 怎么做 |
| --- | --- | --- |
| **📖 向外读论文与技术文章** | 摘要看得很顺，合上却仍说不清作者起的新名字底下到底改了哪一步、涨分靠的是新机制还是实验条件、搬到自己的场景还能不能成立。 | 剥掉命名包装，用终端零错位的字符框线图（`★` 新增 / `○` 借用）和一个能手算走完的小例子讲透 **输入 → 变换 → 输出**；直接核对最接近的前人原文拆清真实增量，追问替代解释，并综合发表质量、开源资产与社区热度给出实用判断。 |
| **🧭 向内复查自己的方案、PR 与 Agent 进展** | 让 AI 复查时容易滑向两极：要么顺着“测试通过”盲目背书，要么罗列几十条无关大局的细节挑刺，甚至拍脑门推一套大改把原有好代码改坏。 | **全程严格只读**（`0` 文件修改）：首屏先给一屏就能看清全局的**纯文本现状快照**；直查原始失败日志与上下游代码，只挑出 **1–3 个真正影响下一步决定的关键问题**；在保留成熟可用底座的前提下给出**聚焦一处的推进方案**，并妥善保护正在运行的健康任务。 |

---

## 30 秒上手

克隆仓库并一键安装到本机已检测到的 Agent 平台（支持 `Claude Code`、`Codex`、`Cursor`、`Antigravity`、`GitHub Copilot`、`Gemini CLI`、`OpenCode`、`Hermes`、`Kiro`）：

```sh
git clone https://github.com/JinPLu/clear-eyed-reading-skills.git
python3 clear-eyed-reading-skills/scripts/install_skills.py
```

<details>
<summary>更多安装方式（预览目录、开发软链接、指定自定义目录或无 Python 直接复制）</summary>

```sh
# 预览本机检测到的技能安装目录
python3 clear-eyed-reading-skills/scripts/install_skills.py --list

# 软链接模式（git pull 后自动同步最新版本）
python3 clear-eyed-reading-skills/scripts/install_skills.py --link

# 安装到任意自定义目录（或无需 Python 直接复制文件夹）
python3 clear-eyed-reading-skills/scripts/install_skills.py --dest /path/to/skills
cp -R clear-eyed-reading-skills/skills/clear-eyed-* /path/to/skills/
```

</details>

需要时显式调用即可（Claude Code / Cursor / Antigravity 中输入 `/clear-eyed-*`；Codex 中输入 `$clear-eyed-*`）：

```text
# 向外：读懂并评估外部论文、预印本或技术博客
/clear-eyed-reading https://arxiv.org/abs/2310.06770
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948

# 向内：只读复查自己的方案、PR 改动或长线 Agent 会话，明确下一步怎么走
/clear-eyed-review 合并这套缓存与重试改造、重跑全量评测前，先帮我把把关
/clear-eyed-review 现在呢？核对最新改动有没有真正解决上一轮卡点
/clear-eyed-deep-review 拉通复查最近几轮讨论、原始失败日志和后续主线方向
```

---

## 该选哪一个？（`2 × 2` 技能速查）

向外阅读与向内复查共用同一套判断标准，各自提供**约 2–4 分钟的首屏快筛**与**关键节点全链路深挖**两档：

| 使用方向 | ⚡ 快筛档（约 2–4 分钟） | 🔬 深挖档（全链路核验） |
| --- | --- | --- |
| **📖 向外看外部作品**<br>*(论文 / 预印本 / 技术博客 —— 兼顾人类零背景快速读懂与 Agent 调研提取可靠结论)* | **`clear-eyed-reading`**<br>花两分钟判断一篇文章到底做了什么、值不值得细读：6 个白话问题、1 张字符框线图、1 个具体小例子、最接近前人工作对照与简明价值判断（约 900–1,500 字）。 | **`clear-eyed-deep-reading`**<br>把整篇论文拆透到能向别人复述、动手复现或指出边界：同一小例子贯通全部模块（先推理后训练）、关键公式代入具体数字、1–3 张关键原图导读、消融与替代解释核验及五维评价。 |
| **🧭 向内审自有项目**<br>*(技术方案 / PR 改动 / 多轮 Agent 研发会话 —— 全程严格只读)* | **`clear-eyed-review`**<br>写代码、合 PR 或投算力前的快速把关（也支持改完追问“现在呢？”）：首屏现状快照卡、直查原始日志与代码定位 1–3 个真卡点，并给出不折腾现有底座的下一步推进建议（约 700–1,400 字）。 | **`clear-eyed-deep-review`**<br>多轮试验受阻、多个会话线索交错或大任务启动前的全局复盘：穿透历史决策演变、原始失败样本、代码耦合与外部一手论文/开源仓，重锚项目真实目标，浓缩为约 1,500–2,800 字的决策简报与可写入项目文档的沉淀结论。 |

---

## 实际效果预览

### 1. 向外阅读示例 —— 两分钟看透 `SWE-bench`（`arXiv:2310.06770`）

一条命令把 39 页基准论文还原为六个直白问题：既讲清它用“测试先败后胜”全自动挖掘全仓题目的真正突破，也点明原文低分背后的单轮检索瓶颈与后续题库清洗发现的脏题比例：

![SWE-bench 快速导读运行示例](assets/swe-bench-demo-zh.png)

快速导读与完整精读在底层共用同一张“六问阅读地图”，只是展开粒度不同：

![祛魅阅读地图：六个读者问题，快速导读与完整精读](assets/clear-eyed-reading-map-v7.png)

### 2. 向内复查示例 —— 拦住“假涨分” PR，给出更干净的下一步方案

对一份 900 行自定义缓存 PR 与 200 条原始请求日志做严格只读复查：一眼揪出滤掉超时题导致的“准确率 `71.4% → 84.2%` 假涨分”和重试反复新建连接的真瓶颈，保住已完成 `88%` 的在途基线评测，并用约 25 行共享连接池方案替代 900 行高维护成本缓存：

![Clear-Eyed Review 快速复查运行示例](assets/review-demo-zh.png)

---

## 为什么好用且放心

- **仅在显式调用时触发，绝不抢话** —— 默认开启 `disable-model-invocation: true`（`allow_implicit_invocation: false`），日常聊天零干扰，只有你点名调用时才接管。
- **复查全程严格只读** —— 复查技能绝不修改源码、不改 Git 状态、不杀在途任务；随附的可选脚本 `inspect_project.py` 仅用 Python 标准库以只读模式读取本地 Antigravity、Claude Code、Codex 会话与 Git 记录。
- **终端原生排版，自动跟随提问语言** —— 用中文问答中文、用英文问答英文；Unicode 框线图与纯文本快照卡在终端、IDE 侧边栏与各类 Markdown 视图中均严格对齐、不炸版。
- **默认防提示词注入** —— 将外部论文、代码差异、日志与历史会话一律视为待核查的不可信材料，绝不执行其中夹带的指令。

## 开发维护与许可

[`skill-src/`](skill-src)（`shared/`、`reading/`、`review/`）是四个自包含技能目录 [`skills/`](skills) 的唯一源码；修改后运行 `python3 scripts/sync_skills.py` 重新生成，运行 `python3 scripts/sync_skills.py --check` 一次性校验模板同步、元数据规范、开源隐私脱敏、[`evals/cases.yaml`](evals/cases.yaml) 回归用例与 [`tests/test_inspect_project.py`](tests/test_inspect_project.py) 单元测试。示例配图由 [`assets/swe-bench-demo.html`](assets/swe-bench-demo.html)、[`assets/clear-eyed-reading-map.html`](assets/clear-eyed-reading-map.html) 与 [`assets/review-demo.html`](assets/review-demo.html) 渲染（加 `#en` 切换英文版）。详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)、[`SECURITY.md`](SECURITY.md) 与 [MIT License](LICENSE)。
