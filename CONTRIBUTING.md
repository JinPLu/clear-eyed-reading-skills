# Contributing

欢迎提交问题、真实输出样例和改进建议。

## 修改原则

1. 快速导读与完整精读保留独立入口和粒度配置，共享“易懂 + 祛魅”核心；不要把它们重新写成两套判断逻辑，也不要合并入口。
2. 新规则应解决观察到的失败，不为假想情况堆检查项。
3. `skill-src/` 是唯一指令源码；不要直接编辑生成的 `SKILL.md`。运行同步脚本后，每个生成 Skill 仍须简洁、自包含，目录内不增加 README 或变更日志。
4. 两个入口都只允许用户显式调用；修改入口描述时保持 quick/deep 的粒度边界清楚。
5. 涉及创新性、意义或评分的改动，应保留独立领域检索要求。
6. 核心 `SKILL.md` 使用英文指令，但不得预设输出语言或绑定特定 harness、模型、MCP、CLI 与平台 API。安装方式必须同样平台无关：默认是把 `skills/<name>` 复制进任意 harness 的 Skills 目录；`scripts/install_skills.py` 只是复制工具，不是运行依赖，也不得把 Codex 或其他单一平台写成默认宿主。
7. 行为、入口或架构改变时，同步更新中英文 README；两份文档应保持相同事实、术语和承诺，不保留已经失效的流程图或示例。
8. 修改 Skill 名称或入口元数据时，同步检查 Issue 模板、回归用例和用户文档。

## 提交前检查

- 生成的 `SKILL.md` YAML frontmatter 只包含 `name`、`description`、`disable-model-invocation: true` 和 `argument-hint`（均由 `scripts/sync_skills.py` 生成，禁止手改）。
- 文件夹名与 `name` 一致。
- `agents/openai.yaml` 的默认提示明确包含 `$skill-name`。
- `agents/openai.yaml` 保持 `allow_implicit_invocation: false`，且不成为核心 Skill 的运行依赖。
- 运行 `python3 scripts/sync_skills.py --check`，确认生成文件无漂移、frontmatter 合法且 `evals/cases.yaml` 结构校验通过。
- 安装说明保持 harness 无关：可复制到任意 Skills 目录；`scripts/install_skills.py` 不得把单一平台写成默认宿主。
- 修改 `skill-src/` 后先运行不带 `--check` 的同步脚本生成结果，再审阅两个 `SKILL.md` 和两个 `agents/openai.yaml`；`--check` 只检测漂移。
- 快速导读不会自动展开逐节精读。
- 精读围绕目标论文本身做深（完整走通模块链路、关键公式、决定性原图与核心附录），不机械逐段复述，也不异化为全网综述或代码库普查。
- 核心新意判断以目标论文自身拆解加最关键的 1–2 篇最近邻原文核对为准，不把引用量、下载量或摘要当作创新裁决。
- README 对 quick/deep 的描述与当前共享核心、粒度配置和显式调用策略一致。
- 输出攻击主张和证据，不攻击作者。
- 至少运行 `evals/cases.yaml` 中与改动相关的用例。

提交 Issue 时，最好附上文章类型、原始请求、实际输出和你认为最需要改进的一处。请勿上传未公开论文或受限评审材料。
