---
name: cs-feat-plan
description: feature 流程阶段 2——基于已批准的 `{slug}-design.md` 生成 `{slug}-plan.md` 与 `{slug}-checklist.yaml`，在进入实现前形成独立确认关口。触发：用户说"开始出计划"、"生成 plan"、"设计已过开始拆执行步骤"，或 `{slug}-design.md` 已 approved 但 plan/checklist 尚未落齐。
---

# cs-feat-plan

## 启动必读

**项目定位**：读取项目文件前，按技能包内的 `cs-onboard/project-root.md` 确认或复用 `PROJECT_ROOT` 并检查接入。以下项目路径均相对于该根。

- **Hard-required**：`.codestable/attention.md`、已批准的 design 与已有 plan / checklist（如有）。
- **On-demand**：创建或核对路径时读 `.codestable/reference/shared-conventions-core.md`；核对产物职责时读 `.codestable/reference/shared-conventions-feature.md`；生成或更新 checklist 前读 `.codestable/reference/shared-conventions-checklist.md`。

**缓存优化**：本轮已读且未变更的材料直接复用；未命中条件的按需材料不读。

`cs-feat-design` 负责把"做什么 / 为什么做 / 范围到哪"为人类拍板清楚；`cs-feat-plan` 接手后只做一件事：基于已批准 design 生成 `plan.md` (step source) 与 `checklist.yaml` (status carrier)。其中 checklist 的 `steps` 从 plan 的推进顺序派生，`checks` 从 design 各节约束派生。用户在进入实现前有一个单独的执行计划确认关口。

> 共享路径与命名约定看 `.codestable/reference/shared-conventions-core.md`。`plan.md` 是 step source，`checklist.yaml` 是 status carrier；详细生命周期看 `.codestable/reference/shared-conventions-feature.md` 和 `.codestable/reference/shared-conventions-checklist.md`；本阶段不改 scope。

---

## 启动检查

1. **design 已批准**——`{slug}-design.md` 必须存在且 `status=approved`
2. **尚未进入实现**——若代码已开始改动，先和用户确认是回补 plan，还是回 design 重新收口
3. **feature 目录已存在**——不在本阶段新建 feature 目录
4. **上下文读全**——读 approved design 全文 + `.codestable/attention.md` + 相关 shared conventions / architecture + `.codestable/reference/workflow-continuation.md`（如本次是短回复续作或涉及 task 状态桥）
5. **核对现有代码落点**——按已批准 design 的第 1 / 1.5 / 2 节引用，定向复查负责模块、现有契约、扩展点和测试接缝；确认这次改动能放在现有结构内，而不是把“读代码”留给实施第一步。只读决定步骤所需的源码，不重做 design 搜索。

代码现状与已批准的边界、核心规则或模式假设冲突，或关键归属无法从 design 确定 → 带着具体差异退回 `cs-feat-design` 确认，不能在 plan 偷换方案。旧 design 无第 1.5 节不单因格式阻塞；能从其现有决策和代码核实边界就继续，已批准的旧 plan 不因缺新格式重做。

---

## 本阶段产出

1. `{slug}-plan.md`
2. `{slug}-checklist.yaml`

两者都放在 feature 目录内；落盘后都要做 YAML/frontmatter 校验。

---

## 生成原则

### 1. plan 只承接已批准 design

- 不重复术语表、需求摘要、明确不做
- 不新增 design 未批准的范围
- 只回答：按什么顺序做、从现有代码哪里切入、每步怎么判断完成；内部实现细节归 `cs-feat-impl`

### 2. checklist 从 design + plan 派生

- `steps`：来自 design 的推进策略切片 + plan 的分步计划；跨层 feature 必须切成可独立验证的端到端切片，禁止按前端 / 后端 / 数据层这类技术层水平堆任务
- `checks`：来自 design 第 1/1.5/2/3 节的范围守护、归属/依赖约束、名词契约、流程级约束、挂载点与验收场景；为受影响的领域不变量和结构边界保留可验证的检查
- checklist 不写大段解释，解释留在 plan

### 3. 本阶段有独立 checkpoint

如果用户这轮输入只是 `继续 / 确认 / 同意 / 跳过 / 继续下一步` 这类短回复，先按 continuation-first 恢复已有 feature 目录状态：
- 已有 `plan.md` + `checklist.yaml` 且 `plan.md` 为 `status=approved` → 直接交给 `cs-feat-impl`，不重复生成或确认
- 已有 `plan.md` + `checklist.yaml` 但 `plan.md` 为 `status=draft` → 恢复到本阶段 checkpoint，只等待用户确认执行顺序
- 只有其一存在或内容不完整 → 补缺失项再统一汇报
- 多个候选 feature 目录 → 停下来让用户选，不猜
- `.ccg/tasks/*/task.json` 只作恢复桥，不替代 feature 目录中的 design / plan / checklist 真相源

plan/checklist 落盘后，要明确进入实现前的独立关口：确认对象是**执行顺序与步骤切分**，不是再次确认已经 approved 的 design 意图。若 canonical artifacts 已唯一表明"plan/checklist 已确认可执行"，则后续由 `cs-feat-impl` 直接接手，不再重复补一轮"要不要现在开始实现"。

### 4. 沿现有扩展点拆步，不套固定模板

- 每步写明**设计依据 → 代码落点 → 可见结果 → 验证入口**：引用已批准的决策或章节、已核实的模块/路径和契约或扩展点，以及该步结束时新增或保留的可测试行为。新增路径要标“拟新增”，同时指向现有归属目录或集成范例。
- 以实际依赖关系排序。从可独立验证的最窄业务切片做起，相关测试随切片走，不先把所有层都搭完才验证。如果 design 2.5 批准了微重构，保持它为行为不变、独立可验证的首步。
- 将复用方式、领域不变量、调用方向或已批准的模式落实为具体动作和检查。例如“从既有入口调用规则所有者；非法状态被拒绝且不写入”，而不是“实现 Service/Repository”“使用策略模式”。不确定的是内部写法时留给 implement；不确定的是角色归属或契约时回 design。

---

## 流程

### 1. 生成 `{slug}-plan.md`

按 `reference.md` 里的 plan 模板生成：
- 执行目标
- 分步计划
- 风险与回退
- 与 checklist 的映射

### 2. 生成 `{slug}-checklist.yaml`

按同一 reference 里的 checklist 模板生成：
- 顶层写入 `evidence_contract: v1`
- `steps`
- `checks`
- 每个 step / check 都有稳定 `id`、`verification.method`、`verification.expected` 和初始 `evidence`

### 3. 校验

- `python .codestable/tools/validate-yaml.py --file {slug}-plan.md`
- `python .codestable/tools/validate-yaml.py --file {slug}-checklist.yaml --yaml-only`

### 4. 汇报、确认并落盘 plan 批准状态

固定汇报：

```markdown
## plan 阶段完成汇报

### 新生成的文件
- {slug}-plan.md
- {slug}-checklist.yaml

### 核心步骤摘要
- Step 1: ...
- Step 2: ...

### 是否改了 design scope？
- 否

### 校验结果
- plan frontmatter：通过 / 失败
- checklist yaml：通过 / 失败
- checklist evidence contract：v1
```

首次汇报后停在实现前关口：确认对象是执行顺序与步骤切分，不是已批准的 design 意图。用户明确回复 `继续 / 确认 / 同意 / 继续下一步` 后，必须把 `{slug}-plan.md` frontmatter 的 `status` 从 `draft` 改为 `approved`，再直接切到 `cs-feat-impl`；该 canonical 状态已存在时，不得重复补一轮“要不要开始实现”。

---

## 质量执行约束

- **Hard-required**：approved design、现有 feature artifact、执行顺序与风险。
- **On-demand**：architecture、roadmap、compound、requirements 仅在 approved design 直接引用时读取。
- **证据**：每个 step 指明触碰范围、退出信号、验证方式与回退；plan/checklist 映射可被工具校验。
- 共同底线见 `.codestable/reference/skill-quality-contract.md`。

## 退出条件

- [ ] `{slug}-plan.md` 已生成
- [ ] `{slug}-checklist.yaml` 已生成
- [ ] 两者校验通过
- [ ] 未越权改写 design scope
- [ ] 每步已绑定设计依据、经核实的代码落点和验证入口；受影响的领域与结构约束已映射至 `checks`
- [ ] 已向用户汇报执行顺序
- [ ] 用户已明确确认执行顺序时，`plan.md` 已写为 `status=approved`

---

## 退出后

用户确认 plan 后告诉用户：

> 执行计划已批准，现在进入阶段 3 分步实现（`cs-feat-impl`）。
