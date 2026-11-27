---
name: cs-issue-fix
description: issue 流程阶段 3——按已确认根因和方案定点修复、验证、写 {slug}-fix-note.md 落档。两个入口：标准路径从 analyze 来，快速通道从 report 直接来。触发：用户说"开始修 bug"、"按分析修"、"动手改代码"。只动方案声明的文件，不顺手优化。
---

# cs-issue-fix

## 启动必读

**项目定位**：读取项目文件前，按技能包内的 `cs-onboard/project-root.md` 确认或复用 `PROJECT_ROOT` 并检查接入。以下项目路径均相对于该根。

- **Hard-required**：`.codestable/attention.md`、已确认的 analysis 或快速通道 draft fix-note，以及修复范围与验证方式。
- **On-demand**：创建或核对路径时读 `.codestable/reference/shared-conventions-core.md`；检索沉淀、写代码、收尾时分别读 `.codestable/reference/shared-conventions.md` 第 5、7、3-4 节。

**缓存优化**：本轮已读且未变更的材料直接复用；未命中条件的按需材料不读。

根因和方案已经确定（标准路径在 analysis、快速通道在 report 阶段口头确认过），你的活是按方案改代码、验证效果、写下修复记录。

fix 阶段最容易出问题的不是改代码本身，而是**改的过程中冒出的"顺手"冲动**——顺手优化、顺手重构、顺手加抽象。每项单独看说得通，但合在一个 PR 里让别人分不清"这次到底为了修 bug 改了什么"。

> 共享路径与命名约定看 `.codestable/reference/shared-conventions-core.md` 和 `cs-issue` 的"文件放哪儿"。

---

## 两种入口

### 标准路径（有 analysis）

1. **方案已确认**——读 analysis，确认 `doc_type=issue-analysis` 且 `status=confirmed`，第 5 节用户选定了哪个方案
2. **上下文读全**：analysis 全文 + report 全文 + analysis 第 1 节定位的所有代码 + `.codestable/attention.md` + 沉淀目录搜索：
   - `python .codestable/tools/search-yaml.py --dir .codestable/compound --filter doc_type=trick --filter status=active --query "{关键词}"`——确认修复方式不违背已有库用法 / 模式
   - 同样命令换 `--filter doc_type=explore`——确认修复点和已有证据不冲突
3. **自动进入修复**——若 canonical artifacts 已唯一确认根因与方案路径，就直接按方案 X 修改 {文件列表} 并开始修复；只在影响面扩张、候选方案反复、或前置重构会改变 scope 时停下来要求用户重新拍板

### 快速通道（无 analysis，从 report 直接触发）

进入这个入口时 AI 在 report 阶段已读过代码并对根因有把握。

1. **先恢复已确认记录**——有 draft fix-note 就读取其中的根因、方案、范围、验证方式与确认记录；已在 report 阶段批准的方案直接执行，不重问
2. **只有确认缺失时补齐**——明确陈述 `{文件}:{行号}` 的根因，以及改哪里、怎么改与验证方式；等用户明确同意再动手
3. **先留 canonical 决策记录**——复用已有 draft fix-note；尚未建档则按快速通道模板建立 `status: draft` 的 `{slug}-fix-note.md`，先填第 1-3 节，绝不只留在对话里
4. 读 `.codestable/attention.md`
5. **补搜沉淀目录**——快速通道也要查一遍 `compound/`（trick + explore），避免误把已知边界条件当新问题
6. **短回复 continuation-first**——如果用户这轮输入只是 `继续 / 确认 / 同意 / 按这个修 / 跳过 / 继续下一步`，先读 draft fix-note 恢复已确认的根因与方案，再检查代码修改 / 验证状态；必要时再参考 `.ccg/tasks/*/task.json` 作为恢复桥，但不把 task 文件当成 fix 真相源
7. 用户已在 report 阶段确认根因与修复方案后，后续 continuation 不再重复补问"现在开始修吗"；除非出现新的 scope blocker、多个候选根因、或前置重构分歧

---

## 实现期间的约束

### 只改已确认方案里声明的文件

标准路径的范围来自 analysis 第 5 节"推荐方案"的"影响面"；快速通道来自 draft fix-note 第 3 节。超出范围的文件——哪怕顺眼——**不动**。

发现范围外值得改的记一条"顺手发现"不改代码：

```markdown
> 顺手发现：{文件:行号} {问题简述}。不在本次修复范围，可后续另开 issue。
```

为什么这么严：顺手改的代码不在分析里，验收对不上，git blame 分不清哪些改动是为这个 bug。

### 改动最小化

修复只针对根因，**不引入新抽象、新接口、新模式**。如果发现"要把这个改好得先重构 X"——停下来跟用户确认是否在这个 issue 里做重构，还是拆成独立工作。

为什么：bug 修复天然窄场景，引入新抽象意味着只有这一个使用点支撑——典型过早抽象。

### 代码质量反射检查

修 bug 看似动作小但 AI 写修复代码一样会漂——大文件再塞特殊处理、大类再加方法、为绕开边界加 `if` 分支。反射检查见 `shared-conventions.md` 第 7 节（写代码时的反射检查）。

issue-fix 比 feature-implement 更谨慎：**触发反射信号但结论是"该拆"时默认不在本次 PR 做**——按"改动最小化"记成顺手发现。唯一例外是"不拆就没法干净修这个 bug"，那停下来跟用户确认"修这个 bug 的前置是 {重构动作}，合进来还是拆出去单独做"。

### 每完成一处改动必须汇报

修复汇报模板见同目录 `reference.md`，**不允许含糊汇报**。汇报后停下等用户回复。

---

## 验证清单

修复改完后逐项核对：

- [ ] **复现步骤验证**——按 report 第 2 节或快速 fix-note 第 1 节走一遍，问题不再出现
- [ ] **期望行为验证**——report 第 3 节或快速 fix-note 第 1 节的"期望行为"现在确实发生
- [ ] **影响面回归**——analysis 第 4 节或快速 fix-note 第 3 节声明的范围逐一冒烟；没有 analysis 不等于跳过回归
- [ ] **前端改动浏览器验证**（如涉及）——按 `.codestable/attention.md` 的硬要求执行，不能只 typecheck
- [ ] **相关测试通过**——有测试覆盖到修复区域就跑一遍

---

## 修复未生效时：日志调试升级

走完验证清单仍**问题复现**或行为与期望不符——**别在原有猜测上反复试错**，切换到日志调试模式重新收集运行时证据。

为什么切换：反复试错本质是猜测在原假设下还有什么可能性，但如果原假设就错了再猜也是绕圈。日志强制看实际运行时数据，往往一眼看出原假设哪里偏了。

日志调试步骤、用户取日志提示词、循环限制见同目录 `reference.md`。

---

## 写 {slug}-fix-note.md

验证通过后补全 `{slug}-fix-note.md` 的改动、验证与遗留内容，再将 frontmatter 从 `status: draft` 改为 `status: completed`。新建 fix-note 必须声明 `evidence_contract: v1`，并包含 `## 验证证据` 与 `## 遗留风险`。标准路径可在此时新建；快速通道必须复用确认后已建的 draft。两种模板都在同目录 `reference.md`；验证尚未完成时不得提前写 completed。

---

## 质量执行约束

- **Hard-required**：confirmed analysis 或 draft fast-path fix-note、修复范围、复现步骤与验证方式。
- **On-demand**：architecture、compound、浏览器与日志调试只在根因、影响面或验证失败命中时使用。
- **证据**：fix-note 记录改动、复现验证、回归结果、命令结果、残余风险和用户确认；新 fix-note 遵守 `evidence_contract: v1`，验证证据必须包含结果、责任方和日期。
- 共同底线见 `.codestable/reference/skill-quality-contract.md`。

## 退出条件

- [ ] 所有改动文件已提交或列清单
- [ ] 验证清单全部勾选
- [ ] `{slug}-fix-note.md` 已建并填写完整，frontmatter 为 `status: completed`
- [ ] 新 fix-note 声明 `evidence_contract: v1`，且 `## 验证证据` / `## 遗留风险` 完整
- [ ] 没有未处理的"顺手发现"（都进后续 issue 列表）
- [ ] 没有范围外改动（或已和用户确认）
- [ ] 用户明确确认修复完成

---

## 收尾提交

按 `shared-conventions.md` 第 4 节（收尾提交）"scoped-commit"规则执行。本阶段：

- **提交范围**：修复代码 + `{slug}-fix-note.md` + 本次一并更新的 report / analysis
- 修复闭环后告诉用户"修复验证已完成，`{slug}-fix-note.md` 已落盘"，紧接着问是否需要 commit

---

## 退出后

按实际路径汇报：标准路径告知 report + analysis + fix-note 已存档；快速通道告知 fix-note 已存档，不声称生成了不存在的 report / analysis。

按 `shared-conventions.md` 第 3 节（阶段收尾推荐）"issue-fix"收尾推荐顺序各问一句（用户"不用"立即跳过）：

1. 暴露了值得复用的坑点 → "沉淀 learning？（`cs-learn`）"
2. 沉淀出长期约束 / 规约 / 技术决定 → "归档决定？（`cs-decide`）"
3. 这个 bug 暴露了项目通用的硬约束 / 命令陷阱 / 环境设置（一两行能讲清、CodeStable 技能每次启动都该知道）→ "记到 attention.md？（`cs-note`）"
4. 最后问是否代为提交。同意时按收尾提交规则执行

建议：把 issue 目录文件和代码改动放同一次提交方便追溯；"顺手发现"另开 `cs-issue-report` 处理别塞这个 PR。

修复中发现问题实际是功能缺失（不是 bug）→ 建议另开 `cs-feat`，别在 issue 工作流里偷偷做新功能。

---

## 容易踩的坑

- 修完没走验证清单就宣告"修好了"
- 顺手改了 analysis 范围外的代码
- 修复引入新抽象 / 接口但没停下来确认
- `{slug}-fix-note.md` 没建就宣告完成
- 发现影响面回归有问题但写"轻微影响可忽略"——要修到干净
- 前端改动只 typecheck 就报通过
- 用户没明确说"修复完成"就结束
- 修复未生效继续原假设上反复猜测试错，不切换到日志调试
- 日志调试结束后没清理临时 log 就提交
- 收尾时没问用户是否代为 commit
- 用户没明确同意就 `git commit`
