# WinForm Skills

> 一个面向 **C# WinForms + ADO.NET + SQL Server 信息系统开发** 的智能体技能库。
> 由真实课程设计（棒球器材管理系统）全流程沉淀而成，聚焦"能跑通、能交付、能复检"。

本仓库不是一个普通的代码模板，而是一个**多智能体 + 多技能融合**的知识工程：把一次完整开发中踩过的每一个坑、每一条硬性指标、每一次返工原因，都固化成智能体可执行的技能、标准与复检规则。

## 核心理念

1. **技能即流程**：每个 skill 不是零散建议，而是带步骤、带验证、带兜底的可执行流程。
2. **智能体分工**：规划、开发、UI、数据库、文档由不同子智能体承担，各司其职。
3. **回调复检闭环**：任何阶段产出后必须经复检智能体按清单核对，不通过则回退修订，形成闭环（详见 [`agent/orchestrator.md`](agent/orchestrator.md)）。
4. **踩坑即规则**：本仓库最独特之处，是把用户每一步追问暴露的问题（列绑定丢失、设计器报错、字段名冲突等）全部写进 [`standards/pitfall-checklist.md`](standards/pitfall-checklist.md) 与对应 skill。

## 仓库结构

```
winform-skills/
├── AGENTS.md                  # 智能体总入口（给 Codex/Copilot/WorkBuddy 读的指令）
├── agent/                     # 智能体核心
│   ├── manifest.md            # 智能体清单与能力矩阵
│   ├── orchestrator.md        # 编排器 + 回调复检机制（核心）
│   └── memory-contract.md     # 智能体间上下文/记忆传递契约
├── subagents/                 # 各专职子智能体定义
│   ├── planner.md             # 规划师：需求拆解、主题确定
│   ├── database-engineer.md   # 数据库工程师：建表、主外键、SQL
│   ├── ui-designer.md         # UI 设计师：布局、图片、配色
│   ├── form-developer.md      # 窗体开发：CRUD、事件、权限
│   ├── qa-reviewer.md         # 复检官：回调复检、门禁判定
│   └── doc-writer.md          # 文档撰写：课程设计报告
├── skills/                    # 技能库（7 个 skill）
│   ├── database-design/
│   ├── winform-crud/
│   ├── datagridview-binding/
│   ├── auth-permission/
│   ├── ui-beautify/
│   ├── sql-verification/
│   └── course-report/
├── standards/                 # 标准与准则
│   ├── hard-requirements.md   # 硬性指标（红线，不可违背）
│   ├── reference-guidelines.md# 参考准则（四类参考材料如何各司其职）
│   ├── adaptation-standard.md # 改编标准（如何把案例换成任意主题）
│   └── pitfall-checklist.md   # 避坑清单（每一步踩过的坑）
├── cases/                     # 完整案例
│   └── baseball-equipment/    # 棒球器材管理系统（含数据库、截图、源码结构）
├── assets/                    # 参考图片素材
│   ├── reference-ui/          # 参考界面图（7 张）
│   └── banner/                # 棒球主题配图
├── templates/                 # 参考报告格式
│   └── course-report-format.md
└── scripts/                   # 自动化复检脚本
    ├── verify_project.py      # 综合复检：列绑定/字段冲突/事件/csproj
    └── check_database.ps1     # 数据库直连验证（PowerShell）
```

## 快速开始

1. 让智能体读取 [`AGENTS.md`](AGENTS.md) 获取完整工作指令。
2. 编排器 [`orchestrator.md`](agent/orchestrator.md) 会按阶段调度子智能体与技能。
3. 每个阶段结束自动触发 qa-reviewer 复检；复检清单见 [`scripts/verify_project.py`](scripts/verify_project.py)。
4. 换主题开发时，先读 [`standards/adaptation-standard.md`](standards/adaptation-standard.md)。

## 适用边界

- 技术栈：.NET Framework 4.7.2/4.8 + WinForms + ADO.NET 直连 + SQL Server。
- 风格约定：**数据库访问不封装**，每个方法内完整写 `SqlConnection/SqlCommand/SqlDataAdapter`；SQL 用 `string.Format` 拼接（与参考案例一致）。
- 这些约定是课程场景下的刻意选择，不适用于生产环境（生产应使用参数化查询与连接封装）。

## 许可

MIT License。参考图片来自 Pexels / 课程提供参考素材，仅用于教学与演示。
