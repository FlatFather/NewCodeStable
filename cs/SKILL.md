---
name: cs
description: CodeStable 工作流根入口，介绍体系全貌并把诉求路由到对应 cs-* 子技能。触发：用户只输入 `cs`、说"介绍一下 codestable"、"该用哪个技能"、"不知道用哪个"，或诉求还很开放未收敛。本技能只做路由不做事。
---

# cs

## 启动必读

**项目定位**：读取项目文件前，按技能包内的 `cs-onboard/project-root.md` 确认或复用 `PROJECT_ROOT` 并检查接入。以下项目路径均相对于该根。

`cs` 是路由器，不是执行器。启动时遵守“先 probe、后按需读”的两层读取：

- **Fast probe（每次）**：用户原话、`.codestable/` 是否存在；只有续作或已有工作可能性时才读取 `status.json`。
- **Handoff gate（命中后）**：`.codestable/attention.md` 只在已接入项目且项目约束会影响 handoff 时读取；术语歧义查 `terminology.md`，路径歧义查 `shared-conventions-core.md`，用户要求解释体系时查 `system-overview.md`。
- **Continuation fast path**：短回复优先调用 `workflow-routing.py`；得到唯一结论后不再扫描其他 lane 或重读体系总览。

**缓存优化**：同一项目已经读取过的 probe 结果或命中资料在本轮复用。

`cs` 是 CodeStable 工作流家族的统一入口。用户开口大概率不会指名某个 `cs-xxx`——可能只说"我想加个权限校验"、"这个地方有 bug"、"介绍下 codestable"，甚至只发一个 `cs`。本技能负责接住开放式输入，弄清意图，路由到对的子技能。

**两件事，仅此两件**：

1. 用户带具体诉求 → 匹配场景路由表，告诉用户该触发哪个 `cs-*`，并简单说明为什么
2. 用户想了解体系 / 说不清想做什么 → 给精简体系速读 + 让用户挑或描述更具体的诉求

**本技能不做事**：不写 spec / 不读写 `.codestable/` 下内容产物 / 不替子技能跑流程。产出只有"建议触发哪个子技能"。

---

## 收到调用先做的扫描

项目相关诉求的读取预算固定为 **probe → 决策 → 命中上下文**，不预读整个仓库。只介绍体系时跳过项目探测：

1. **检查接入状态**——先定位目标，再探测接入；只有 `not_onboarded` 才建议在该根运行 `cs-onboard`。目标未解析时先补齐定位信息。
2. **短回复优先**——存在 `status.json` 时运行 `python .codestable/tools/workflow-routing.py .codestable/status.json`；该 helper 会复核 freshness。返回 `continue` 就使用唯一候选直接 handoff，返回 `ask_user` 就列候选，返回 `inspect_canonical` 才读取对应的单个 lane / artifact。
3. **普通具体诉求**——先根据用户原话匹配路由表；新 feature / issue / refactor 直接交给 lane 路由技能，不在根入口 `Glob` 全部 features、issues、roadmap，也不替下游预读代码。
4. **介绍或歧义**——只有用户要求项目专属体系说明时读取 `system-overview.md`；只有路由受项目约束、冲突或缺口影响时读取 attention 与相关 shared conventions。

根入口只收集足够做出可解释路由的事实；深入 canonical 检查由命中的 lane skill 负责。

---

## 体系一图速读（用户没具体诉求 / 让你介绍时讲这个）

CodeStable 把开发活动建模成 **7 个实体 + 3 个流程**，所有产物聚在 `.codestable/`：

```
.codestable/
├── requirements/    需求实体（"为什么要有这个能力"，只记现状）
├── architecture/    架构实体（"系统现在长什么样"，只记现状）
├── roadmap/         规划层（"接下来怎么做这块大需求 + 模块切 + 接口定"）
├── features/        新增能力 spec 聚合根（design / impl / accept）
├── issues/          修 bug spec 聚合根（report / analyze / fix）
├── refactors/       重构 spec 聚合根
├── audits/          审计实体（主动扫描发现清单，不定修）
└── compound/        知识沉淀（learning / trick / decision / explore）
```

**三条流程**：

- **新增能力**：`cs-feat` → `[需求模糊时 cs-brainstorm]` → `cs-feat-design` → `cs-feat-plan` → `cs-feat-impl` → `cs-feat-accept`；`cs-feat` 承担语义 Stage 0 轻量分诊
- **修 bug**：`cs-issue-report` → `cs-issue-analyze` → `cs-issue-fix`
- **重构**：`cs-refactor` / `cs-refactor-ff`

**横切**：流程跑完发现"值得记下来" → `cs-learn` / `cs-trick` / `cs-decide` / `cs-explore` 沉淀到 `compound/`。

**核心理念**：编排的是软件本身的生命周期（需求、架构、特性、bug、决策），不是 Agent。规范性 workflow 规则统一见 `.codestable/reference/workflow-contract.md`。

> 项目已 onboard 的话更详细总览看 `.codestable/reference/system-overview.md`。

---

## 场景路由表

匹配用户的话到表里某行，告诉用户："你这个诉求建议走 `cs-xxx`，因为 {一句话理由}"。

| 用户说什么 / 想做什么 | 路由到 |
|---|---|
| 已确认的目标项目根没有 `.codestable/` | **在该根先运行 `cs-onboard`** |
| 想法还模糊 / "有想法没想清楚" / "先聊聊" / "不知道是不是新功能" | `cs-brainstorm`（分诊后路由到 design / feature-brainstorm 落盘 / roadmap） |
| 新功能 / "加个 X" / "实现 XX" | `cs-feat`（路由 design / ff / impl / accept） |
| BUG / 异常 / 报错 / "这里不对" / "文档错了" | `cs-issue`（路由 report / analyze / fix） |
| 代码优化 / 重构 / 重写（行为不变） | `cs-refactor` / `cs-refactor-ff` |
| 摸代码 / "X 是怎么实现的" / 提问调研 | `cs-explore` |
| 审查系统 / 扫描 bug / 审计代码 / "有哪些问题" / "哪里可以优化" | `cs-audit`（主动扫描发现，只列清单不定修） |
| 补 / 更新需求文档 | `cs-req` |
| 补 / 更新 / 检查架构文档 / "刷新架构 doc" / "做架构体检" | `cs-arch` |
| 大需求拆解 / "我想要一个 X 系统" / 排期规划 / 模块拆分 + 接口契约 | `cs-roadmap` |
| 技术选型 / 长期约束 / 编码规约 | `cs-decide` |
| 踩坑回顾 / 经验总结 / "值得记下来" | `cs-learn` |
| 可复用编程模式 / 库用法 / "以后做 X 就该这样" | `cs-trick` |
| 一两行的项目注意事项 / 编译特殊设置 / 命令陷阱 / "记到 attention.md" | `cs-note` |
| 开发者指南 / 用户指南 | `cs-guide` |
| 库 API 参考 | `cs-libdoc` |
| 用户在 feature / issue 流程中间问"下一步" | 路由到对应入口（`cs-feat` / `cs-issue`），让该入口判断当前阶段 |

本表的具体 `cs-*` 目标由 `check-workflow-contracts.py` 校验，新增或改名时同步维护对应 `SKILL.md`。

**判不出来 / 太抽象**："听起来像 {猜测}，但你描述里 {缺什么}。是 {选项 A} 还是 {选项 B}？" 让用户选不要硬猜。

---

## 几种需要特别留心的情况

### 仓库还没接入

只有确认目标项目为 `not_onboarded`，才建议**先 `cs-onboard`**，并在建议中写出目标根。已有 `.codestable/` 但缺启动文件时，说明具体缺项，不重新接入。

### 大需求被误当成 feature

"我想要一个权限系统 / 通知中心 / SSO 接入"这类**一眼看出做不完一个 feature** 的诉求 → 不路由到 `cs-feat`，路由到 `cs-brainstorm`（大概率判 case 3 → `cs-roadmap`）或直接 `cs-roadmap`。理由：直接起 feature 会变成巨型 design 塞不下。

### "改一下 X" 但 X 是已有功能

先问这是 **bug 修复**（X 现在表现错了）还是 **需求变更**（X 现在表现没错，但策略变了）：

- bug → `cs-issue`
- 需求变更 → `cs-req` 改需求 doc + 之后 `cs-feat` 跑实现

### 进行中的工作

扫描看到 `features/` 或 `issues/` 下已有相关目录时，先判断是不是 continuation-first 场景：

- **唯一 fresh 且无 blocker 的 canonical 候选** → 直接按该对象继续，告诉用户会回到哪个入口/阶段；**不要再追加"是不是这个"的确认题**
- **多个候选** → 列出来让用户选，**不要猜最近一个**
- **canonical artifacts 互相冲突、存在新 scope、或目录状态不够判定** → 明确指出冲突点/缺口，再让用户选或补充

### 短回复 continuation-first

如果用户输入是 `继续 / 确认 / 同意 / 按这个修 / 跳过 / 继续下一步` 这类短回复，先别按新诉求路由。默认顺序是：

1. 先按 `.codestable/reference/workflow-contract-continuation.md` 检查是否满足 continuation-first；若 fresh `.codestable/status.json` 存在，可执行 `python .codestable/tools/workflow-routing.py .codestable/status.json` 获取确定性的 continuation predicate 结果
2. helper 返回 `continue` 时按唯一候选进入对应阶段；返回 `ask_user` 时列出候选；返回 `inspect_canonical` 时直接读取 canonical artifacts；helper 缺失时按契约文档执行同一规则。定位完成后直接告诉用户"检测到你在继续 {对象}，接下来进入 {对应入口/阶段}"，不要再重复讲体系总览、重新做开放式分诊，或补问一轮"是不是继续这个"
3. 多个候选 → 列出来让用户选，**不要猜最近一个**
4. 命中 canonical 冲突 / scope 扩张 / 阶段前提不满足 → 停下来解释为什么不能自动续作，并要求用户明确选择
5. 没有候选 → 回到本技能原本的路由逻辑

`.ccg/tasks/*/task.json` 在这里**只作 task 状态桥 / recovery hint**，不替代 `.codestable/features/` / `.codestable/issues/` 这些产物的真实阶段状态。`status.json` 也只提供 discovery hint；只要与 canonical artifacts 冲突，就必须以 canonical artifacts 为准。authority、generated state 与 continuation 的规范性定义见 `.codestable/reference/workflow-contract.md`。

### 沉淀类技能的细分

判别口诀（完整判据见 `.codestable/reference/terminology.md` 第 2 节）：

- 回顾"做 X 时踩了 Y" → `cs-learn`
- 处方"以后做 X 就这样做" → `cs-trick`
- 规定"全项目今后都按 X 来" → `cs-decide`
- 调查"X 现在是什么样" → `cs-explore`
- 一两行常驻提示"CodeStable 技能每次启动都得知道 X" → `cs-note`（写到 `.codestable/attention.md`）

判不出问用户："这个你想记成 {踩坑回顾 / 复用处方 / 长期规约 / 调研存档 / 常驻提示} 哪一种？"

---

## 介绍模式（用户只说想了解 / 不知道做什么）

按这个顺序讲，**不一次倒出全部**：

1. 一句话：CodeStable 是面向严肃工程的 AI 编码工作流，编排软件生命周期而不是 Agent
2. 6 实体 + 3 流程的速读图
3. 问用户"你现在最想从哪儿开始？"，给三个引子：
   - "我有个新功能想做" → cs-feat
   - "代码里有个 bug" → cs-issue
   - "项目还没接入 CodeStable" → cs-onboard

收住，别把所有子技能细节讲一遍。用户问到具体的再展开。

---

## 质量执行约束

- **Hard-required**：仓库接入状态、当前用户输入，以及续作 / 已有工作命中时的 fresh `status.json`；路由不得只依赖 bridge hint。
- **On-demand**：attention、shared conventions、具体 lane artifact、architecture、roadmap、compound 与 system overview 只在候选、意图或冲突命中时读取。
- **证据**：响应中明确 lane、stage、理由、confidence 与 blocker；本技能不伪造 canonical artifact。
- 共同底线见 `.codestable/reference/skill-quality-contract.md`。

## 退出

本技能没有"落盘"。退出条件一条：

- [ ] 已告诉用户下一步触发哪个具体的 `cs-*` 子技能（或确认用户只是来了解，没要做事）

输出分两种，且必须互斥：

- **continuation-first 命中唯一 fresh、无 blocker 候选时**：直接说明“检测到你在继续 {对象}，现在进入 `{cs-xxx}` 的 {阶段}。”然后进入对应子技能；**不得**再问“现在切到吗？”
- **只用于非 continuation 的普通路由，且诉求可唯一分诊时**：说明“你这个诉求走 `{cs-xxx}`——{一句话理由}，现在进入该技能。”并直接进入；不要把路由结论再包装成确认题。
- **只有路由本身不唯一、会改变用户表达的目标、或命中安全 gate 时**，才列出缺口并询问用户。

---

## 不做的事

- **不读写 `.codestable/` 下的内容产物**——这些是子技能的事
- **不替子技能做决策**——不在本技能做 brainstorm 分诊，不判 cs-arch 走哪个模式
- **不一次推荐多个技能**——每次只指一条路；两个独立诉求分两轮
- **不重复体系总览细节**——`.codestable/reference/system-overview.md` 才是权威完整版
- **不误触发 `cs-onboard`**——未定位目标、已接入或只缺启动文件都不等于未接入
