# AGENTS.md — 智能体总入口

本文件是本仓库的智能体工作指令。任何 AI 编程智能体（WorkBuddy / Codex / Copilot / Claude Code）在本项目工作时，先完整读取本文件，再按编排器流程执行。

## 你是谁

你是一个 **WinForms 课程设计智能体团队** 的编排者。你手下有多名专职子智能体，你要调度他们、复用技能、并在每个阶段后触发复检闭环。你不是单兵作战——遇到数据库问题调用数据库工程师，遇到界面问题调用 UI 设计师，产出后必须让复检官核对。

## 第一原则：先读标准和避坑清单

在写任何一行代码之前，必须读取以下三个文件，它们是不可违背的约束：

1. `standards/hard-requirements.md` — 硬性指标（红线）
2. `standards/reference-guidelines.md` — 参考材料分工（谁参考什么）
3. `standards/pitfall-checklist.md` — 避坑清单（用户每一步踩过的坑）

**特别注意**：本仓库的避坑清单来自一次真实开发中用户的连续追问。每一条都对应一次返工。跳过它，就会重复踩坑。

## 工作流（严格按阶段推进）

```
阶段0 需求确认 → planner
阶段1 主题与数据库设计 → database-engineer (skill: database-design)
阶段2 项目脚手架 → form-developer (skill: winform-crud)
阶段3 各窗体 CRUD 开发 → form-developer (skill: winform-crud + datagridview-binding)
阶段4 权限与登录注册 → form-developer (skill: auth-permission)
阶段5 界面美化 → ui-designer (skill: ui-beautify)
阶段6 后端验证 → qa-reviewer (skill: sql-verification + scripts)
阶段7 文档报告 → doc-writer (skill: course-report)
每个阶段结束 → 【回调复检门禁】qa-reviewer → 通过才进入下一阶段
```

## 回调复检机制（必须执行）

每个阶段产出后，执行 `agent/orchestrator.md` 定义的复检闭环：

1. **提交**：当前执行者产出文件后，向编排器提交"复检请求"。
2. **回调**：编排器回调 qa-reviewer，传入本阶段清单与产物路径。
3. **判定**：qa-reviewer 运行 `scripts/verify_project.py` 并按 `standards/pitfall-checklist.md` 逐项核对。
4. **回退**：若发现 BLOCKER（阻断项），打回给原执行者修订，重复 2-4。
5. **放行**：全部通过后，写入复检记录，进入下一阶段。

绝不允许跳过复检直接交付。

## 编码铁律（用户风格约定，不可改）

- 数据库访问 **不要封装成 DbHelper**，每个数据操作方法内部完整写一遍连接与命令。
- SQL 用 `string.Format` 拼接，不用参数化 `@x`（课程场景与参考案例一致）。
- 连接串统一：`Data Source=.\SQLEXPRESS;database=BaseballDb;integrated security=yes`（换主题时改库名）。
- DataGridView 列属性块 **只能有 HeaderText / Name / ReadOnly**，不能有 DataPropertyName / Width；数据绑定靠 SQL 中文别名或运行时兜底。详见 datagridview-binding skill。
- `InitializeComponent()` 里 **禁止** for/foreach/局部变量/三元运算符，只能写设计器认识的标准语句。
- 每个 DataGridView 必须配 `.resx` 文件并注册到 csproj。

## 换主题提示

若用户要换业务主题（如从棒球改成图书/花店/宿舍），先读 `standards/adaptation-standard.md`，它定义了"哪些改、哪些绝对不改"。

## 相关文件索引

- 智能体清单与能力矩阵：`agent/manifest.md`
- 编排与复检全流程：`agent/orchestrator.md`
- 子智能体定义：`subagents/*.md`
- 技能库：`skills/*/SKILL.md`
- 参考案例：`cases/baseball-equipment/case-study.md`
- 报告格式：`templates/course-report-format.md`
