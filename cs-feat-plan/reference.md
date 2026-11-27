# feature-plan 阶段参考模板

本文件提供 `cs-feat-plan` 使用的 `{slug}-plan.md` 与 `{slug}-checklist.yaml` 参考格式。

## 1. `{slug}-plan.md` frontmatter

```markdown
---
doc_type: feature-plan
feature: 2026-04-12-user-auth
design: user-auth-design.md
status: draft
---
```

生成初稿时使用 `status: draft`；用户确认执行顺序与步骤切分后，`cs-feat-plan` 必须将其改为 `status: approved`，这是进入 `cs-feat-impl` 的 canonical 前提。

## 2. `{slug}-plan.md` 正文结构

```markdown
# {slug} execution plan

## 1. 执行目标

一句话说明：这份 plan 只承接已批准 design，回答“按什么顺序做、每步怎么判断完成”。

## 2. 分步计划

### Step 1 — {步骤标题}
- **目标**：{这一步要达成什么}
- **设计依据**：{已批准 design 的章节或决策编号}
- **代码落点**：{已有路径/符号及接入点；拟新增项注明归属位置和参照}
- **依赖**：{需要的既有契约或已完成步骤；无依赖可省略}
- **关键判断点**：{这一步里唯一容易分叉的地方一句话说清楚——不写代码，只写"遇到 X 情况怎么选"}
- **退出信号**：{什么现象代表这一步完成}
- **验证**：{项目现有命令或测试入口 + 预期结果；结构检查可用架构测试或针对性 diff 审查}

### Step 2 — ...

## 3. 风险与回退

- 风险 R1：{可能踩坑}
- 回退 / 止损：{如果这一步走偏，怎么停下来}

## 4. 与 checklist 的映射

- Step 1 → checklist.steps[0]
- Step 2 → checklist.steps[1]
```

## 3. `{slug}-checklist.yaml` 格式

```yaml
feature: {feature 目录名}
created: YYYY-MM-DD
evidence_contract: v1

steps:
  - id: step-1
    action: "{plan 中的可验证切片及动作}"
    exit_signal: "{退出信号，可独立验证}"
    verification:
      method: command | typecheck | test | grep | manual
      expected: "{期望观察结果}"
    evidence:
      result: pending
      verified_at: null
      verified_by: null
    status: pending

checks:
  - id: check-1
    item: "{检查项描述}"
    source: "{design 章节 / 决策 / 场景}"
    verification:
      method: command | typecheck | test | grep | manual
      expected: "{期望观察结果}"
    evidence:
      result: pending
      verified_at: null
      verified_by: null
    status: pending
```

`evidence_contract: v1` 是新生成 checklist 的硬要求。条目变为
`done` / `passed` 前，必须把 `evidence.result` 写成具体命令或观察结果，
`verified_at` 写 `YYYY-MM-DD`，`verified_by` 写 `ai | user | ci`。
详细规则见 `.codestable/reference/evidence-contract.md`。

## 4. 派生规则

- `plan.md` 只承接 approved design，不重复需求摘要与术语表
- `checklist.yaml` 从 design + plan 共同派生
- `steps` 与 plan 的可验证切片一一对应，不重复正文的代码落点或函数级细节
- `checks` 不允许编造 design 里不存在的条目
- `id` 必须在当前 checklist 内稳定且唯一，后续回写不得因排序改变含义

## 5. 示例：沿现有导入入口添加预览

以下为示意路径，不是目标项目事实。假设 design 1.5 已核实 `settlement/import_service` 是用例入口、`settlement/validation` 拥有校验规则；决策 D1 复用校验，预览不得进入提交写入路径，也不新增平行规则。

- **Step 1 — 在既有导入用例接通一个预览场景**：按 D1 在校验后的已批准挂载点返回预览结果，不调用写入契约。沿现有导入集成测试入口验证本步：预览返回校验结果且存储无变化，正式导入行为仍与原测试一致。
- **派生检查**：`source: "D1 / design §3"`；分别核对预览不写入、正式导入回归通过。不要以“预览层已搭好”或“采用策略模式”作为退出信号。
