# Clear-Eyed Skills · 祛魅阅读与复查

[English](README.md) | **简体中文** · [更新日志](CHANGELOG_ZH.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![零依赖](https://img.shields.io/badge/依赖-零第三方依赖-16A34A)](#30-秒上手)
[![支持平台](https://img.shields.io/badge/支持平台-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20Antigravity%20%C2%B7%20任意%20Agent-2563EB)](#30-秒上手)

**读论文去包装，审项目去滤镜。**

如今的大模型单次总结论文或挑代码毛病已经不弱，但一旦遇到包装华丽的模块命名、精挑细选的基线，或项目线程里乐观的“测试全绿”，随手提问仍很容易被带偏。**Clear-Eyed Skills** 把“偶尔答得好”变成一套稳定、可核对的工作流，提供四个零依赖的显式 Agent 技能（`SKILL.md`）：**两个向外读懂论文与技术文章，两个向内严格只读地复查方案、PR 与长线 AI 会话**。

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

需要时显式调用即可（Claude Code / Cursor / Antigravity 中输入 `/clear-eyed-*`；Codex 中输入 `$clear-eyed-*`）：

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

| 使用方向 | ⚡ 快筛档（约 2–4 分钟） | 🔬 深挖档（全链路核验） |
| --- | --- | --- |
| **📖 向外看外部作品**<br>*(论文 / 预印本 / 技术博客 —— 兼顾人类快速读懂与 Agent 调研提取可靠结论)* | **`clear-eyed-reading`**<br>两分钟判断一篇文章到底做了什么、值不值得细读：6 个白话问题、1 张字符框线图、1 个具体小例子、最接近前人对照与简明价值判断（约 900–1,500 字）。 | **`clear-eyed-deep-reading`**<br>把整篇论文拆透到能复述、复现或指出边界：同一小例子贯通全部模块（先推理后训练）、关键公式代入具体数字、1–3 张关键原图导读、消融核验与五维评价。 |
| **🧭 向内审自有项目**<br>*(技术方案 / PR 改动 / 多轮 Agent 研发会话 —— 全程严格只读)* | **`clear-eyed-review`**<br>写代码、合 PR 或投算力前的快速把关（也支持改完追问“现在呢？”）：首屏现状快照卡、直查原始日志与代码定位 1–3 个真卡点，并给出聚焦一处的推进建议（约 700–1,400 字）。 | **`clear-eyed-deep-review`**<br>多轮试验受阻、多个会话线索交错或大任务启动前的全局复盘：穿透历史决策、原始失败样本、代码耦合与外部一手论文/开源仓，重锚项目真实目标，浓缩为约 1,500–2,800 字决策简报与文档沉淀结论。 |

## 为什么好用且放心

- **仅显式调用触发，绝不抢话** —— 默认开启 `disable-model-invocation: true`（`allow_implicit_invocation: false`），日常聊天零干扰。
- **复查全程严格只读** —— 绝不改源码、不改 Git 状态、不杀在途任务；随附的可选 `inspect_project.py` 仅用 Python 标准库以只读模式读取本地 Antigravity、Claude Code、Codex 会话与 Git 记录。
- **终端原生排版，自动跟随语言** —— 用中文问答中文、用英文问答英文；Unicode 框线图与纯文本快照卡在终端、IDE 侧边栏与 Markdown 视图中均不炸版。
- **默认防提示词注入** —— 将论文、代码差异、日志与历史会话一律视为待核查的不可信材料，绝不执行其中夹带的指令。

## 开发维护与许可

[`skill-src/`](skill-src)（`shared/`、`reading/`、`review/`）是四个自包含目录 [`skills/`](skills) 的唯一源码；修改后运行 `python3 scripts/sync_skills.py` 重新生成，运行 `python3 scripts/sync_skills.py --check` 校验模板同步、元数据规范、开源隐私脱敏、[`evals/cases.yaml`](evals/cases.yaml) 与 [`tests/test_inspect_project.py`](tests/test_inspect_project.py)。配图由 [`assets/swe-bench-demo.html`](assets/swe-bench-demo.html)、[`assets/review-demo.html`](assets/review-demo.html) 与 [`assets/clear-eyed-reading-map.html`](assets/clear-eyed-reading-map.html) 渲染（加 `#en` 切换英文版）。详见 [`CHANGELOG_ZH.md`](CHANGELOG_ZH.md)、[`CONTRIBUTING.md`](CONTRIBUTING.md)、[`SECURITY.md`](SECURITY.md) 与 [MIT License](LICENSE)。
