# HLPP-SKILL

HLPP-SKILL 是一个可持续扩展的 Codex SKILL 集合，用于沉淀来自真实工作实践的方法、流程和表达框架。每个技能都放在独立目录中，可以单独安装和调用。

## 可用 SKILL

| SKILL | 适用场景 | 调用名称 |
|---|---|---|
| [Top-Down 业务表达](./skills/structuring-top-down-communication/) | 周报、项目进展、管理层汇报、业务方案和分析报告的撰写或重写 | `$structuring-top-down-communication` |
| [求职决策说服沟通](./skills/job-choice-persuasion/) | 岗位对比、求职偏好澄清，以及围绕薪资、工时、城市、通勤、成长与不确定收益的非操控式说服 | `$job-choice-persuasion` |
| [简历到求职策略](./skills/resume-to-job-strategy/) | 基于简历完成岗位发现、可迁移技能、JD 差距、职业转向、定向改写和 30 天求职计划 | `$resume-to-job-strategy` |

## 经验来源与致谢

Top-Down 业务表达 SKILL 的核心方法框架源自钰渟姐在业务汇报与信息同步中的实践经验，经结构化整理后形成可复用的 Codex 技能。

求职决策说服沟通 SKILL 源自真实求职沟通案例的复盘，保留了控制变量、切换阈值和长期结果检验等有效方法，同时加入自主权、对称证据、不确定性和停止条件等边界。其目标是帮助当事人形成可复述、经得住反例的决定，而不是把人推向预设岗位。

简历到求职策略 SKILL 的初始七类场景受到贡献者提供的“Claude 求职提示词合集”启发；该材料标注来源为微信公众号“程序员进阶史”。发布版本在此基础上重构为证据约束的渐进式工作流，增加了经历分级、时效信息核验、置信度、反证和禁止编造等规则。

## 安装方法

### 方法一：使用 skill-installer（推荐）

在 Codex 中发送：

```text
使用 $skill-installer 从下面的 GitHub 地址安装这个技能：
https://github.com/wcx12/HLPP-SKILL/tree/main/skills/structuring-top-down-communication
```

安装求职决策说服沟通技能时，将地址替换为：

```text
使用 $skill-installer 从下面的 GitHub 地址安装这个技能：
https://github.com/wcx12/HLPP-SKILL/tree/main/skills/job-choice-persuasion
```

安装简历到求职策略技能时，使用：

```text
使用 $skill-installer 从下面的 GitHub 地址安装这个技能：
https://github.com/wcx12/HLPP-SKILL/tree/main/skills/resume-to-job-strategy
```

安装完成后，在下一次任务中即可使用该技能。

### 方法二：手动安装

Codex 默认从 `$CODEX_HOME/skills` 加载个人技能；未设置 `CODEX_HOME` 时，通常使用 `~/.codex/skills`。

Windows PowerShell：

```powershell
git clone https://github.com/wcx12/HLPP-SKILL.git
New-Item -ItemType Directory -Force "$HOME\.codex\skills" | Out-Null
Copy-Item -Recurse ".\HLPP-SKILL\skills\structuring-top-down-communication" "$HOME\.codex\skills\"
# 或安装求职决策说服沟通技能：
Copy-Item -Recurse ".\HLPP-SKILL\skills\job-choice-persuasion" "$HOME\.codex\skills\"
# 或安装简历到求职策略技能：
Copy-Item -Recurse ".\HLPP-SKILL\skills\resume-to-job-strategy" "$HOME\.codex\skills\"
```

macOS / Linux：

```bash
git clone https://github.com/wcx12/HLPP-SKILL.git
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
cp -R HLPP-SKILL/skills/structuring-top-down-communication "${CODEX_HOME:-$HOME/.codex}/skills/"
# 或安装求职决策说服沟通技能：
cp -R HLPP-SKILL/skills/job-choice-persuasion "${CODEX_HOME:-$HOME/.codex}/skills/"
# 或安装简历到求职策略技能：
cp -R HLPP-SKILL/skills/resume-to-job-strategy "${CODEX_HOME:-$HOME/.codex}/skills/"
```

安装后请开启一个新的 Codex 任务，让 Codex 重新发现技能。

## 使用方法

显式调用技能：

```text
使用 $structuring-top-down-communication 重写下面这份周报。
```

也可以提供更具体的要求：

```text
使用 $structuring-top-down-communication 把下面的项目进展改成面向管理层的汇报。
要求结论先行，补齐目标、关键动作、交付节点和数据收益；缺失数据不要编造，请标记待补。
```

适合处理：

- 周报、月报和项目进展同步；
- 向上汇报和管理层简报；
- 业务方案、复盘和分析报告；
- 需要突出路线选择、量化结果与后续计划的材料。

该技能会优先使用“结论 → 论据 → 细节”的结构，并按“核心目标 → 对应大动作 → 交付时间点 → 数据收益”组织内容。原始信息不足时，它会使用 `【待补：指标/基准/时间】`，不会擅自编造数据。

求职决策说服沟通技能可这样调用：

```text
使用 $job-choice-persuasion 帮我比较两个工作机会，先澄清我的硬底线和切换阈值，再设计一场不操控对方的沟通。
```

它会输出决策地图、可直接使用的对话、信息缺口和自愿的下一步行动；如果关键事实无法核实、岗位违反硬底线或对方无法自由拒绝，会停止说服并改为补证或退出。

简历到求职策略技能可这样调用：

```text
使用 $resume-to-job-strategy 分析我的简历，找出可投岗位，评估目标 JD 的差距，并制定 30 天求职计划。不要编造经历；实时薪资和招聘需求请联网核验。
```

它会先建立直接、可迁移和待确认的证据台账，再区分候选人匹配度、市场吸引力与转型成本。定向改写只重组真实经历，不会把邻近能力写成没有做过的工作。

## 仓库结构

```text
skills/
└── <skill-name>/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    └── references/          # 复杂技能可选
        └── <reference>.md
```

新增技能时，请为其建立独立目录，并保证目录名与 `SKILL.md` frontmatter 中的 `name` 一致。

## 贡献

欢迎通过 Issue 或 Pull Request 提交新技能、改进现有规则或补充使用示例。提交前请确保：

- `SKILL.md` 包含有效的 `name` 和 `description`；
- 技能目录名与 `name` 一致；
- 对经验方法、原创框架和外部资料保留清晰的来源与致谢；
- 不提交密码、令牌、个人隐私或公司敏感信息。

## 验证

仓库包含不依赖第三方库的静态护栏检查，用于验证 frontmatter、调用配置和关键规则没有被删除、否定或放错位置：

```bash
python -m unittest discover -s tests -p "test_*.py" -v
python tests/validate_structuring_top_down_skill.py
python tests/validate_job_choice_persuasion_skill.py
python tests/validate_resume_to_job_strategy_skill.py
```

静态检查不能证明模型一定遵守 SKILL。实际行为应分别按 [Top-Down 前向测试](./evals/structuring-top-down-communication.md)、[求职决策说服前向测试](./evals/job-choice-persuasion.md) 和 [简历到求职策略前向测试](./evals/resume-to-job-strategy.md) 在全新任务中验证。

求职技能另有一轮 6 类人物、12 组 matched A/B 的完整双盲行为评估：[主报告](./evals/job-choice-persuasion-dialogue-test/report.md)、[24 个完整 Persuasion/Candidate 原始对话](./evals/job-choice-persuasion-dialogue-test/transcripts/raw/) 与 [24 个 Primary/Secondary Judge 完整过程](./evals/job-choice-persuasion-dialogue-test/judging/judge-transcripts.md)。主分析为 8 胜、1 平、3 负，平均提升 1.71/20，未达到预注册的 +2/20 总体门槛；排除不稳定的 P4 权威依附场景后，敏感性分析为 +2.35/20。针对该边界修订技能后的 [marked P4 G2 回归](./evals/job-choice-persuasion-dialogue-test/regressions/post-analysis-p4-g2/report.md) 明确不属于冻结主样本，也不进入上述汇总。

运行 Codex 官方结构校验时，Windows PowerShell 使用：

```powershell
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$env:PYTHONUTF8 = '1'
python (Join-Path $codexHome 'skills\.system\skill-creator\scripts\quick_validate.py') '.\skills\structuring-top-down-communication'
python (Join-Path $codexHome 'skills\.system\skill-creator\scripts\quick_validate.py') '.\skills\job-choice-persuasion'
python (Join-Path $codexHome 'skills\.system\skill-creator\scripts\quick_validate.py') '.\skills\resume-to-job-strategy'
```

macOS / Linux 使用：

```bash
PYTHONUTF8=1 python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" skills/structuring-top-down-communication
PYTHONUTF8=1 python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" skills/job-choice-persuasion
PYTHONUTF8=1 python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-creator/scripts/quick_validate.py" skills/resume-to-job-strategy
```

## License

[MIT](./LICENSE)
