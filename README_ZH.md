# Clear-Eyed Skills · 祛魅阅读与复查

[English](README.md) | **简体中文** · [更新日志](CHANGELOG_ZH.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![零依赖](https://img.shields.io/badge/依赖-零第三方依赖-16A34A)](#30-秒上手)
[![支持平台](https://img.shields.io/badge/支持平台-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20任意%20Agent-2563EB)](#30-秒上手)

**读论文去包装，审项目去滤镜。**

如今的大模型单次总结论文或挑代码毛病已经不弱，但一旦遇到包装华丽的模块命名、精挑细选的基线，或项目线程里乐观的“测试全绿”，随手提问仍很容易被带偏。**Clear-Eyed Skills** 把“偶尔答得好”变成一套稳定、可核对的工作流，提供四个零依赖的 Agent 技能（`SKILL.md`）：**两个向外读懂论文与技术文章**（凡读论文或讨论主线需核对近邻原文时自动启用），**两个向内严格只读地复查方案、PR 与长线 AI 会话**。

## 30 秒上手

克隆仓库并一键安装到本机已检测到的 Agent 平台（支持 `Claude Code`、`Codex`、`Cursor`、`Antigravity`、`GitHub Copilot`、`Gemini CLI`、`OpenCode`、`Hermes`、`Kiro`）：

```sh
git clone https://github.com/JinPLu/clear-eyed-skills.git
python3 clear-eyed-skills/scripts/install_skills.py
```

<details>
<summary>更多安装方式（预览目录、自动同步软链接、指定自定义目录或无 Python 直接复制）</summary>

```sh
# 预览本机检测到的技能安装目录
python3 clear-eyed-skills/scripts/install_skills.py --list

# 软链接模式（git pull 后自动同步最新版本）
python3 clear-eyed-skills/scripts/install_skills.py --link

# 安装到任意自定义目录（或无需 Python 直接复制文件夹）
python3 clear-eyed-skills/scripts/install_skills.py --dest /path/to/skills
cp -R clear-eyed-skills/skills/clear-eyed-* /path/to/skills/
```

</details>

直接用自然语言提问即可自动触发，也可显式输入 `/clear-eyed-*`（Codex 中输入 `$clear-eyed-*`）：

```text
# 向外：去掉包装，看清论文、预印本或技术博客的真实机制与边界
/clear-eyed-reading https://arxiv.org/abs/2310.06770
/clear-eyed-deep-reading https://arxiv.org/abs/2501.12948

# 向内：严格只读复查自己的方案、PR 改动或长线 AI 会话，锚定下一步怎么走
/clear-eyed-review 合并这套缓存与重试改造、重跑全量评测前，先帮我把把关
/clear-eyed-review 现在呢？核对最新改动有没有真正解决上一轮卡点
/clear-eyed-deep-review 拉通复查最近几轮讨论、原始失败日志和后续主线方向
```

---

## 实机效果

### 1. 向外阅读 —— 两分钟看透 `SWE-bench`（`arXiv:2310.06770`）

剥掉命名包装，用终端零错位框线图（`★` 新增 / `○` 借用）和一个具体小例子走通机制，直接核对最接近的前人原文，拆出原文低分背后的单轮检索瓶颈与后续题库清洗发现的脏题比例：

![SWE-bench 快速导读运行示例](assets/swe-bench-demo-zh.png)

### 2. 向内复查 —— 拦住“假涨分” PR，给出更干净的下一步方案

全程严格只读（`0` 文件修改）：首屏先出纯文本**现状快照**，从 200 条原始请求日志里揪出漏算超时分母造成的“准确率 `71.4% → 84.2%` 假涨分”与重试反复建连真瓶颈，保住已完成 `88%` 的在途基线评测，并用约 25 行共享连接池替代 900 行重状态缓存：

![Clear-Eyed Review 快速复查运行示例](assets/review-demo-zh.png)

### 从两分钟快筛到完整精读：六问阅读地图

快速导读与完整精读在底层共用同一套六问路径，按需切换展开深度：

![祛魅阅读地图：六个读者问题，快速导读与完整精读](assets/clear-eyed-reading-map-v7.png)

---

## 该选哪一个？（`2 × 2` 技能速查）

阅读按**同一篇文章的深入程度**分档（2 分钟速读 vs 完整精读）；复查按**排查半径**分档（眼前的单点把关 vs 跨多轮线程的全局复盘）：

| 使用方向 | ⚡ 快速聚焦（约 2–4 分钟 · 单代理） | 🔬 全链路精读 / 全局深审 |
| --- | --- | --- |
| **📖 向外看外部作品**<br>*(论文 / 预印本 / 技术博客 —— 兼顾人类快速读懂与 Agent 调研提取可靠结论)* | **`clear-eyed-reading` · 两分钟速读**<br>判断一篇文章值不值得花一小时细读：6 个白话问题、1 张字符框线图、1 个手算小例子、最接近前人对照与简明价值判断（约 900–1,500 字）。 | **`clear-eyed-deep-reading` · 完整精读**<br>把整篇论文拆透到能复述、复现或指出边界：同一小例子贯通全部模块（先推理后训练）、关键公式代入具体数字、1–3 张关键原图导读、消融核验与五维评价。 |
| **🧭 向内审自有项目**<br>*(全程严格只读 —— `0` 文件修改、不误杀健康在途任务)* | **`clear-eyed-review` · 单点把关**<br>盯住**眼前明确的一件事**——合 PR 前审 diff、动手前审单份方案，或改完追问**“现在呢？”**核验旧卡点是否真修掉：首屏现状快照卡、1–3 个真卡点与聚焦一处的推进建议（约 700–1,400 字）。 | **`clear-eyed-deep-review` · 全局复盘**<br>面对**跨多轮 AI 线程、多份实验日志、跨文件配置/代码耦合，以及大算力预算或路线转向**——先查项目里已经试过、否掉过什么，按需并发只读核验，再统一浓缩为约 1,500–2,800 字的拍板简报。通常要 7–12 分钟。只有你允许时，才会请另一家模型独立复核。 |

## 为什么好用且放心

- **精准自动激活，不抢话不刷屏** —— 凡发论文或讨论主线/方案需核查近邻工作时自动启用 `clear-eyed-reading`（单独看论文出完整六问+框线图，项目讨论内嵌核查时只出紧凑一手机制与消融事实、不刷长文）；`review` 两档仅在明确要求只读复查/把关/盘点时触发，不拦截日常写代码请求。
- **复查全程只读** —— 不改源码、不改 Git 状态、不杀在途任务。即使同一句话里要求“顺手改掉”，也会先交复查结果，等你确认；在 Claude Code 中，编辑工具在复查那一轮会被直接禁用，你下一句说“改吧”即可恢复。如果项目用一个文件写明主线（例如 `docs/project/MAINLINE.md`），复查会先对照其中想给出的贡献、它们靠哪些判断撑着和已否决的方向，只建议哪一行该怎么改，不直接改。问“项目走到哪了”时，会按这些判断逐条说，而不是围着最新的实验转。随附的可选 `inspect_project.py` 仅用 Python 标准库以只读模式读取本地 Antigravity、Claude Code、Codex 会话与 Git 记录。
- **终端原生排版，自动跟随语言** —— 用中文问答中文、用英文问答英文；Unicode 框线图与纯文本快照卡在终端、IDE 侧边栏与 Markdown 视图中均不炸版。
- **默认防提示词注入** —— 将论文、代码差异、日志与历史会话一律视为待核查的不可信材料，绝不执行其中夹带的指令。

## 和其他 Skill 配合

单独使用没有问题。做长期科研或工程项目时，可以和 [**Mainline Skill**](https://github.com/JinPLu/mainline-skill)、[**Long Run Skill**](https://github.com/JinPLu/long-run-skill) 连起来用：
`clear-eyed-deep-review`（查清项目现状）→ `mainline`（和你一起敲定主线，写进一个文件）→ `long-run`（把定好的方向委托给 Agent 过夜执行）→ 再回来复查。

## 开发维护与许可

[`skill-src/`](skill-src)（`shared/`、`reading/`、`review/`）是四个自包含目录 [`skills/`](skills) 的唯一源码；修改后运行 `python3 scripts/sync_skills.py` 重新生成，运行 `python3 scripts/sync_skills.py --check` 校验模板同步、元数据规范、开源隐私脱敏、用例结构与 [`tests/`](tests)。改动指令后，用 `python3 scripts/run_evals.py --arm none --arm HEAD --arm work --runs 3` 在 [`evals/behavior/`](evals/behavior) 的可运行案例上对比“不用技能 / 旧版 / 新版”（需要 `claude` 命令行，会真实消耗额度）。配图由 [`assets/swe-bench-demo.html`](assets/swe-bench-demo.html)、[`assets/review-demo.html`](assets/review-demo.html) 与 [`assets/clear-eyed-reading-map.html`](assets/clear-eyed-reading-map.html) 渲染（加 `#en` 切换英文版）。详见 [`CHANGELOG_ZH.md`](CHANGELOG_ZH.md)、[`CONTRIBUTING.md`](CONTRIBUTING.md)、[`SECURITY.md`](SECURITY.md) 与 [MIT License](LICENSE)。
