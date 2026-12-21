# Contributing

欢迎提交问题、脱敏后的真实输出样例和改进建议。

## 修改原则

1. **同核分入口（`2 × 2`）**：对外阅读（`clear-eyed-reading` / `clear-eyed-deep-reading`）与对内复查（`clear-eyed-review` / `clear-eyed-deep-review`）共享 `skill-src/shared/` 中的祛魅内核（去包装讲机制、查证方法、白话表达、不可信输入安全），但必须保持独立显式入口与清晰预算边界——不要把读外部文章与审自有代码仓揉成同一个 `SKILL.md`，也不要合并快筛与深挖两档。
2. **只为真实失败加规则**：新规则必须对应真实观察到的失真、漏检或越界模式，不为假想边缘情况堆砌空泛检查表，且严禁把单一项目的私有术语或机器路径写进通用指令。
3. **唯一源码与自包含分发**：`skill-src/` 是唯一指令与脚本源码；禁止直接手改 `skills/` 下的生成物。同步后每个 `skills/<name>/` 目录必须完全自包含、不增加目录内 `README` 或变更日志。
4. **跨领域与跨平台中立**：核心 `SKILL.md` 使用精炼英文指令，不预设输出语言，不绑定特定宿主、模型、MCP 或平台 API；复查规则需同时自然适配科研/模型训练与通用软件/系统工程。内置 `inspect_project.py` 仅作为可选的本地零依赖只读加速工具，缺失本地会话库时 Skill 必须能直接基于 Git 或用户给定材料无缝工作。
5. **严格显式触发、只读边界与单核推进**：四个入口均保持用户显式调用触发（防止日常开发线程误触发只读锁死）；两个 Review 入口默认严格只读、控制总字数与表格上限、默认不误杀无害在途任务、不在首轮未经请求时自动塞入 `STOP / FIX` 执行交接块，且复查建议的后续方案必须做减法收束到单一核心发力点（非核心部分直接复用成熟底座），并在同标准下自检最强朴素对手、外部一手前提与本仓上下游耦合。
6. **文档与回归集同步**：行为、入口或架构变更时，同步更新 `README.md`、`README_ZH.md`、Issue 模板与 `evals/cases.yaml`。

## 提交前检查

- 修改 `skill-src/` 后先运行 `python3 scripts/sync_skills.py` 重新生成四个 Skill，审阅 `git diff -- skills/`。
- 运行 `python3 scripts/sync_skills.py --check` 与 `git diff --check`，确保生成物零漂移、共享模块双端覆盖、frontmatter 与 `openai.yaml` 合法、无私有词条残留、`evals/cases.yaml` 校验通过且 `tests/` 单测全绿。
- 确认四个 `SKILL.md` 均含 `disable-model-invocation: true`，四个 `agents/openai.yaml` 均为 `allow_implicit_invocation: false` 且 `default_prompt` 显式包含对应 `$skill-name`。
- 输出对事不对人（审视主张、假设、设计与证据，不攻击作者或协作者）。
- 改动指令后运行 `python3 scripts/run_evals.py --arm none --arm HEAD --arm work --runs 3 --model haiku`，对比不用技能、旧版与新版。`--check` 不调用模型，只能证明格式正确；单次运行波动很大，差一两条不算结论。
- 对照 `evals/cases.yaml` 中与改动相关的正负向用例。

提交 Issue 时，请附上脱敏后的原始请求、实际输出与期望改进点；切勿上传未公开论文、私有会话原文、密钥或受限评审材料。
