# Agent Manifest — 智能体清单与能力矩阵

## 团队组成

本智能体团队由 1 个编排器 + 6 个专职子智能体组成。

### 编排器（Orchestrator）

- **身份**：团队大脑，负责任务分解、智能体调度、复检闭环。
- **定义**：`agent/orchestrator.md`
- **能力**：阶段规划、回调触发、回退决策、放行判定。

### 子智能体

| 名称 | 定义文件 | 触发场景 | 核心能力 | 产出物 |
|---|---|---|---|---|
| planner | `subagents/planner.md` | 拿到新需求/新主题 | 需求拆解、主题设计、功能清单 | spec.md |
| database-engineer | `subagents/database-engineer.md` | 需要建库建表 | 表设计、主外键、SQL 编写 | sql.txt / schema.sql |
| ui-designer | `subagents/ui-designer.md` | 需要美化界面 | 布局重构、PictureBox、配色 | Designer.cs + Resources |
| form-developer | `subagents/form-developer.md` | 开发功能窗体 | CRUD 窗体、事件绑定、权限隔离 | 窗体 .cs/.Designer.cs |
| qa-reviewer | `subagents/qa-reviewer.md` | 每阶段产出后 | 复检、SQL 直连验证、门禁判定 | 复检记录 |
| doc-writer | `subagents/doc-writer.md` | 交付文档阶段 | 课程设计报告撰写 | .docx / 报告 md |

## 能力矩阵（Skill × Agent）

| Skill | planner | db-engineer | ui-designer | form-developer | qa-reviewer | doc-writer |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| database-design | 参考 | **主用** | 参考 | 参考 | 复检 | 参考 |
| winform-crud | — | — | 参考 | **主用** | 复检 | — |
| datagridview-binding | — | — | — | **主用** | **复检重点** | — |
| auth-permission | 参考 | — | — | **主用** | 复检 | 参考 |
| ui-beautify | — | — | **主用** | 参考 | 复检 | 参考 |
| sql-verification | — | 参考 | — | — | **主用** | — |
| course-report | 参考 | 参考 | — | — | 复检 | **主用** |

## 协作规则

1. **单一职责**：每个阶段只由主用智能体执笔，其他智能体只能提供参考意见，避免多头修改冲突。
2. **复检独立**：qa-reviewer 不参与任何阶段的编写，保证复检的独立性。
3. **记忆共享**：所有智能体通过 `agent/memory-contract.md` 定义的共享记忆交换上下文。
4. **技能优先**：执行前必须读取对应 skill 的 SKILL.md，不得凭经验自由发挥。
