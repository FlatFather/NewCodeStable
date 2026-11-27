---
name: cs-feat
description: 新功能开发的子流程入口，把"加个 X 能力"从想法走到验收闭环。触发：用户说"做新功能"、"加个 X"、"实现 XX"。只做路由，根据已有产物决定走 brainstorm / design / plan / fastforward / implement / acceptance。不处理 bug。
---

# cs-feat

## 启动必读

**项目定位**：读取项目文件前，按技能包内的 `cs-onboard/project-root.md` 确认或复用 `PROJECT_ROOT` 并检查接入。以下项目路径均相对于该根。

`cs-feat` 只做 feature 分诊和阶段路由，先判断“新需求还是续作”，再读取命中资料：

- **Fast probe（每次）**：用户需求；若用户给出 feature slug、短回复或明确说“继续”，再读取 fresh `status.json` 或该 feature 目录的最小索引。
- **Handoff gate（命中后）**：`.codestable/attention.md` 在要进入具体 feature 工作前读取；artifact 职责或设计 / 计划状态不清时查 `shared-conventions-feature.md`，目录规则不清时查 `shared-conventions-core.md`。
- **不在路由层预读**：代码、architecture、requirements、roadmap 与 compound 由命中的下游阶段按实际需要读取；尤其不要在新需求分诊时扫描全仓代码。

**缓存优化**：本轮已验证的同项目 candidate、freshness 与 attention 复用。

新功能流程在"需求"和"代码"之间塞了一份方案文件，让两边有交接点——AI 直接拿到需求就写代码会出三个老问题：名字跟原代码对不上、改着改着改出范围、改完不留存档。

```
cs-feat 分诊 → [需求模糊时 cs-brainstorm] → 方案设计（名词层 + 编排层 + 验收契约 + 测试观察点 + 推进策略切片）→ 执行计划（plan + checklist）→ 分步实现（新鲜证据）→ Verify（Standards / Spec 双轴）→ Ship（回写 + Handoff）
```

brainstorm 是语义 Stage 0 的深化入口，会分诊：case 1（清楚 → 直接 design）/ case 2（小需求继续讨论 → 落 brainstorm note）/ case 3（大需求 → 移交 `cs-roadmap`）。只有 case 2 在 feature 目录产出 brainstorm note。

本技能不写代码不写文档，只做一件事：看当前 feature 走到哪步，告诉用户该触发哪个子技能。

---

## 文件放哪儿

```
.codestable/features/{feature}/
├── {slug}-brainstorm.md       ← 语义 Stage 0 产物（仅 case 2 落盘）
├── {slug}-intent.md           ← 可选前置草稿（用户自己写半成品，供 design 读取）
├── {slug}-design.md           ← Design 产物（范围、约束与测试观察点）
├── {slug}-plan.md             ← 阶段 2 执行计划正文（标准 feature 必备）
├── {slug}-checklist.yaml      ← 阶段 2 生成 steps + checks，3/4 阶段更新 status
└── {slug}-acceptance.md       ← 阶段 4 验收报告
```

目录命名 `YYYY-MM-DD-{英文 slug}`，日期取首次创建当天定了不动；slug 小写字母 / 数字 / 连字符。

为什么聚一起：以后查"那个导出 CSV 功能当时怎么决定的"，brainstorm / design / acceptance 都在一处。feature 和 issue 分别放在 `.codestable/features/` 和 `.codestable/issues/` 因为归档逻辑不一样。

实现 feature 时顺手发现的 bug → 记成新 issue，**不在 feature PR 里偷偷修**——验收时分不清范围，git blame 找不到为什么改。

---

## 语义六阶段与技能映射

| 语义阶段 | 子技能 | Artifact | Gate |
|---|---|---|---|
| 0 Brainstorm（需求澄清，条件触发） | `cs-feat` 轻量分诊；模糊时 `cs-brainstorm` | case 2 时 brainstorm note | 真问题 / 核心行为 / 成功标准 / 明确不做已确认 |
| 1 Design | `cs-feat-design` | design.md（初始化模式可先建 intent.md） | 系统边界、验收契约和测试观察点已确认 |
| 2 Plan | `cs-feat-plan` | plan.md + checklist.yaml | 每步可观察完成条件与执行顺序已确认 |
| 3 Execute | `cs-feat-impl` | 小步 diff + 每个 step 的新鲜验证证据 | 当前 step 验证未通过不得标 done |
| 4 Verify | `cs-feat-accept`（内部第一关口） | Standards Review + Spec Review；偏差当场修复 | blocker 未清零不得进入 Ship |
| 5 Ship | `cs-feat-accept`（内部第二关口） | acceptance.md + architecture / requirement / roadmap 回写 + Handoff | 遗留风险、发布注意事项与回滚路径已写清，用户终审通过 |

`cs-feat-accept` 是一个技能承载两个语义阶段：先 Verify，后 Ship；这是技能结构与语义阶段的刻意映射，不代表 Ship 可以被省略。

阶段间有人工 checkpoint。上一阶段没拿到用户明确放行，下一阶段别开始——防止 AI 一口气从需求跑到代码、跑出来才发现走偏。

阶段 0 是**语义必经、条件触发**：`cs-feat` 已内置轻量分诊；需求清楚时 Brainstorm Gate 直接通过，不强制进入 `cs-brainstorm`。需要深化讨论时才进入 `cs-brainstorm`；case 3（大需求）移交给 `cs-roadmap`，不留在单 feature 主线。`cs-brainstorm` 同时服务 feature 和 roadmap，因此不是 feature 主线的无条件前置技能。

### Fastforward 模式

需求清楚 + 范围小时走完整标准阶段太啰嗦。fastforward 不写 design / checklist / 验收清单，直接实现，写完代码后回写一份最简 `{slug}-ff-note.md`（需求摘要 / 改了哪些 / 怎么验证的）留痕。触发："快速模式"、"fastforward"、"直接开干"、"别那么多步骤"，去 `cs-feat-ff`。

**别走** fastforward：跨多个子系统、有术语冲突风险、推进步骤超过 4 步——这些情况跳过 design 意味着 AI 和用户没共同确认过同一份方案，实现完容易发现彼此理解不一样。

---

## 分诊：扩展 vs 新增（复用优先文化）

**触发时机**：用户触发 cs-feat 且**无已有产物**时，在进入路由表前先做分诊。

**目标**：识别需求类型，对"扩展现有功能"场景强制复用分析。

### 分诊问题

当检测到以下信号时，主动询问：

> 我理解你想做：{AI 一句话复述需求}。
> 
> 这是一个**全新的功能模块**，还是在**现有功能上扩展/优化**？

**判断信号**：
- 触发词："加"、"增加"、"优化"、"改进"、"扩展"、"给 XX 增加 YY 能力" → 偏向**扩展**
- 触发词："新建"、"创建"、"搭建"、"从零"、"新的 XX 系统" → 偏向**全新**
- 不确定：直接问用户

**不需要分诊的情况**（直接跳过）：
- 已有产物（design / plan / intent / brainstorm 任一存在）→ 按现有产物路由
- 用户明确说"brainstorm"或想法模糊 → 直接进 brainstorm
- 用户说"fastforward" → 直接进 fastforward
- 用户说"roadmap 里的 XX" → 按 roadmap 路由

### 路由规则

**情况 1：扩展现有功能**
```
用户确认是"扩展现有" → 告知"将强制复用分析" → cs-feat-design
                                              ↓
                        启动检查第 3 步会搜索相关代码并产出复用清单
                                              ↓
                              design 第 1.5 节基于清单设计扩展方案
```

**提示用户**（扩展场景）：
> 好的，这是扩展现有功能。我会在设计前先搜索相关代码，找出可以复用/扩展的部分，避免重复实现。

**情况 2：全新功能**
```
用户确认是"全新功能" → 正常流程 → cs-feat-design / brainstorm / fastforward
                                  ↓
                    启动检查第 3 步仍会搜索（防止用户误判）
```

**提示用户**（全新场景）：
> 好的，全新功能。我会在设计时仍会搜索相关代码，确保没有遗漏可复用的部分。

### 示例对话

**案例 1：扩展场景**
```
用户："给用户列表页加个搜索功能"
AI：  "我理解你想做：给用户列表页加搜索功能。
      这是全新的功能模块，还是在现有列表页上扩展？"
用户："扩展现有列表页"
AI：  "好的，扩展现有功能。我会先搜索用户列表页相关代码，
      找出可以复用的查询逻辑和 UI 组件。→ 进入 cs-feat-design"
```

**案例 2：全新场景**
```
用户："搭建一个权限管理系统"
AI：  "我理解你想做：搭建权限管理系统。
      这是全新的功能模块，还是在现有权限逻辑上扩展？"
用户："全新系统"
AI：  "好的，全新功能。我会在设计时仍会搜索相关代码，
      确保没有遗漏可复用的基础设施。→ 进入 cs-feat-design / brainstorm"
```

**案例 3：用户不确定**
```
用户："优化用户权限校验"
AI：  "我理解你想做：优化用户权限校验。
      这是全新的功能模块，还是在现有权限逻辑上扩展？"
用户："不太确定，现在有权限逻辑吗？"
AI：  "让我先搜索一下... {fast-context 搜索 '权限 / permission / auth'}
      → 发现现有 check_permission() 函数，建议扩展现有逻辑。
      → 进入 cs-feat-design（强制复用分析）"
```

---

## 路由：用户现在该走哪个子技能

按最小读取顺序路由，而不是每次先扫整个 feature lane：

1. **短回复 / 续作**：先运行 `workflow-routing.py`；唯一 fresh 候选直接进入 candidate 阶段，不额外 `Glob` 所有 feature。
2. **指定 feature**：只检查该目录的 design / plan / checklist / acceptance；`status.json` 仅用于加速发现，stale 或冲突时才回退到这个目录的 direct inspection。
3. **新需求**：先判断清晰度、范围与是否请求 fastforward；不为“找已有 feature”扫描所有目录，也不在本技能抢做 `cs-feat-design` 的代码复用搜索。
4. **多个候选或 scope 冲突**：再列出候选或读取必要 canonical artifact；不得靠用户口头的“设计写完了”绕过状态核验。

| 当前状态 | 触发哪个子技能 |
|---|---|
| 用户只回 `继续 / 确认 / 同意 / 跳过 / 继续下一步` 这类短回复，且存在唯一候选 feature 目录 | **先按 continuation-first 续作**：直接根据该目录现有产物判断 design / plan / impl / accept，不重复给新的路由结论 |
| 想法模糊，说不清真问题 / 边界 / 不做什么 | `cs-brainstorm` |
| 想法清晰（知道做什么 / 为谁 / 怎么算成功） | `cs-feat-design` |
| 用户说"开一个新需求 / 起草稿 / 新建 feature"想自己写半成品 | `cs-feat-design` 的"初始化模式"（建目录并起一份 intent 草稿，让用户填完再回） |
| 用户主动说"先 brainstorm 一下"、"有个想法没想清楚" | `cs-brainstorm` |
| `{slug}-intent.md` 已填好 | `cs-feat-design`（读 intent 作输入） |
| 用户说"快速模式 / fastforward" | `cs-feat-ff`（内部直接实现 + 回写 `ff-note.md`，不再回到本表） |
| `{slug}-brainstorm.md` 已存在，要进设计 | `cs-feat-design` |
| `{slug}-design.md` 已 approved，`plan.md` / checklist 还没落齐 | `cs-feat-plan`（包括 design 阶段刚确认后的续作场景） |
| `plan.md` + `checklist.yaml` 已齐，但 `plan.md` 仍是 `status=draft` | `cs-feat-plan`：只汇报执行顺序并等待 plan checkpoint，不得进入实现 |
| `plan.md` 已 `status=approved` + checklist 已齐、代码没动 | `cs-feat-impl` |
| 代码已写完要验收 | `cs-feat-accept` |
| 用户说"我想要一个 X 系统"大需求 | 转 `cs-brainstorm` 分诊（大概率 case 3 → `cs-roadmap`） |
| roadmap 里某条子 feature 该启动 | `cs-feat-design` 的"从 roadmap 条目起头"入口 |
| 不确定 design 是否完整 | 自己读一遍，按上面对号 |

### continuation-first 约束

当用户输入是 `继续 / 确认 / 同意 / 跳过 / 继续下一步` 这类短回复时，本技能先做 continuation-first：

1. 先看是否存在**唯一候选 feature 目录**（可优先参考 fresh `status.json` 的 feature lanes）
2. 命中 → 直接按该目录现有产物判断当前阶段（design / plan / impl / accept）；若 `status.json` 缺失、stale、或与 canonical artifacts 冲突，则以目录内 design / plan / checklist / acceptance 为准
3. 多个候选 → 列给用户选，不猜
4. 没有候选 → 才按普通 feature 路由处理

fresh helper 返回唯一 `continue` 时，直接传递 `{feature path, stage, blocker}` 给下游；不要为了二次确认再全量扫描 feature 目录。只有 `inspect_canonical` 或候选冲突时才扩展读取。

如果需要恢复桥接信息，可参考 `.ccg/tasks/*/task.json`，但它**只作 task 状态桥 / recovery hint**，不能替代 feature 目录里的 design / plan / checklist / acceptance 真相源。详细协议见 `.codestable/reference/workflow-continuation.md`。

### 怎么判断该不该深化 Brainstorm

判断信号不是"用户描述字数少"，是用户能不能清楚说出四件事：要解决的真问题 / 核心行为 / 成功标准 / 一条明确的"不做什么"。四项都清楚时，Brainstorm Gate 已经通过，直接进 design；任一项模糊就值得进入 `cs-brainstorm` 深化。

但别强推——用户明确说"想清楚了直接做设计"就尊重。不确定时问一句让用户选。**宁可漏判，别误判**——逼一个想清楚的用户做发散是浪费。

### brainstorm vs intent

两者都是 design 前置，区别在**谁在主导收敛**：

- brainstorm：用户脑子里模糊，AI 通过 `cs-brainstorm` 对话收敛；判 case 3 时移交 `cs-roadmap`，只有 case 2 落 brainstorm note
- intent：用户自己已经想好大致做法，想先写一份 `{slug}-intent.md` 前置草稿；路由到 `cs-feat-design` 的初始化模式

这里的职责只到**路由判断**为止：`intent.md` 作为 feature 可选前置草稿的共享身份看 `.codestable/reference/shared-conventions-feature.md`，草稿骨架和初始化步骤看 `cs-feat-design`。

用户模糊触发"开一个新需求"时默认问"你想先聊清楚（brainstorm）还是自己写草稿（intent）？"，别自己挑。

---

## 质量执行约束

- **Hard-required**：用户需求，以及续作 / 指定 feature 命中时的 canonical artifact 与 fresh status。
- **On-demand**：attention、shared feature conventions、architecture、requirements、roadmap、compound 与代码检索仅在路由或复用判断命中时读取。
- **证据**：路由输出必须说明当前 stage、理由、confidence、blocker 与下一 skill；不可仅凭 bridge hint。
- 共同底线见 `.codestable/reference/skill-quality-contract.md`。

## 退出条件

- [ ] 已判定新需求、已有 feature continuation、fastforward 或 roadmap/brainstorm 分流
- [ ] 已核验 canonical artifact，而非仅接受用户口头阶段说明
- [ ] 唯一且无 blocker 的下一阶段已直接 handoff
- [ ] 多候选、scope 扩张或缺少 checkpoint 时已明确阻断原因和用户决策

## 与 issue 工作流的边界

- feature：从来没有的东西要加进来（新功能 / 新能力）
- issue：本来应该好的东西坏了（bug / 异常 / 文档错误 / 性能问题）

完整判据见 `.codestable/reference/terminology.md` 第 1 节。

灰色地带：feature 实现时发现的 bug 记成新 issue，不在 feature PR 顺手修。

---

## 相关文档

- `.codestable/reference/system-overview.md` — CodeStable 体系总览
- `.codestable/reference/shared-conventions.md` — 跨阶段共享口径、目录结构、checklist 生命周期
- `.codestable/attention.md` — CodeStable 启动注意事项和项目硬约束
- 项目架构总入口 — 方案设计阶段需要查
