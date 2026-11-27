# 启动约定：先定位目标项目，再检查接入

这份约定随技能包发布，不依赖待检查项目中已有 `.codestable/`。`PROJECT_ROOT` 是本次任务选定的项目绝对路径，不等于会话当前目录或技能安装目录。

## 定位顺序

1. **用户点名的目标优先**：已知项目根路径时直接验证该路径；只给了项目内文件或子目录时，从其所在目录运行 `git rev-parse --show-toplevel`。只给项目名时，在当前目录、当前 Git 根或已知工作区的直接子目录中精确匹配，并用该目录自身的 Git 根或 `.codestable/` 验证。不要因为当前目录也是仓库就忽略用户点名的项目。
2. **同项目续作**：没有新目标时，复用上游 handoff 或本会话已确认的 `PROJECT_ROOT`；显式切换项目后重新定位，不复用旧项目的 attention、status 或候选。
3. **没有目标线索**：使用当前 Git 根；非 Git 项目可使用当前目录自身的 `.codestable/`，或由用户明确指定根目录。找不到唯一目标时只问项目路径，不把工作区容器判成未接入，不无界递归搜索，也不挑另一个已接入项目代替用户指定的目标。纯体系介绍不需要项目根。

可用同目录的只读 helper 统一执行检查。以下按输入选一条，脚本路径以已安装的 `cs-onboard` 目录为准；脚本不可用时，按上述规则做等价的定向检查。

```bash
python3 "<cs-onboard 目录>/scripts/probe-project.py" --project-root "<已知项目根>"
python3 "<cs-onboard 目录>/scripts/probe-project.py" --cwd "<已知工作区>" --project "<项目名>"
python3 "<cs-onboard 目录>/scripts/probe-project.py" --cwd "<当前目录或已定位的项目内目录>"
```

## 按结果继续

| 状态 | 判据与动作 |
|---|---|
| `ready` | `PROJECT_ROOT/.codestable/attention.md` 存在。按当前技能的读取预算继续；已接入，不要求重新 onboard 或迁移。 |
| `incomplete` | `.codestable` 已存在但不是目录，或缺少有效的 `attention.md`。报告目标根和具体缺项；需要 attention 的阶段先补齐该项，不判为未接入。`cs-note` 在目录有效时可补 attention；显式请求修复骨架时可走 `cs-onboard`。 |
| `not_onboarded` | 已确认项目根，且其 `.codestable` 不存在。此时才建议针对该根运行 `cs-onboard`，不要写到父目录。 |
| `unresolved` / `error` | 目标不唯一、无法定位或无法检查。报告冲突、路径或权限问题；不建议初始化，不写文件。 |

`ready` 是启动判据，不保证各阶段所需文件齐全；后续若有缺项或读取权限错误，报告具体文件，不重新判定接入。后续项目文件、`.codestable/` 和 `.ccg/` 路径统一相对于 `PROJECT_ROOT`；工具调用显式传入工作目录或使用绝对路径。Handoff 传递项目绝对路径和接入状态，子技能被直接调用时也先定位。缓存只在同一项目内复用。

例如：当前目录是 `/work/workspace/`，用户说“给 `shop` 项目的导入失败提个 issue”，应先验证 `/work/workspace/shop/`；如果那里有 `.codestable/attention.md`，进入 `cs-issue-report`，而不是给 `/work/workspace/` 建骨架。
