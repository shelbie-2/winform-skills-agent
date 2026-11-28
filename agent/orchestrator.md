# Orchestrator — 多智能体编排器与回调复检机制

本文件定义智能体团队的协作方式，是整个仓库的"大脑"。核心是：**阶段化流水线 + 回调复检闭环**。

## 1. 智能体角色矩阵

| 智能体 | 文件 | 职责 | 调用的 skill |
|---|---|---|---|
| planner | `subagents/planner.md` | 需求拆解、主题确定、功能清单 | — |
| database-engineer | `subagents/database-engineer.md` | 建表、主外键、业务 SQL | database-design |
| ui-designer | `subagents/ui-designer.md` | 布局、图片、配色、PictureBox | ui-beautify |
| form-developer | `subagents/form-developer.md` | 窗体 CRUD、事件、权限 | winform-crud, datagridview-binding, auth-permission |
| qa-reviewer | `subagents/qa-reviewer.md` | 回调复检、门禁判定、SQL 验证 | sql-verification |
| doc-writer | `subagents/doc-writer.md` | 课程设计报告 | course-report |

## 2. 阶段流水线

每个阶段有明确输入/输出/门禁：

```
Stage 0  需求与主题
   IN: 用户描述   OUT: spec.md（主题、功能、表设计草案）
   GATE: planner 自检主题是否落在课程要求内

Stage 1  数据库
   IN: spec.md    OUT: sql.txt（5表+主外键+测试数据+SQL示例）
   GATE: DB 工程师自检 → qa 复检（表数≥4、主外键存在、SQL可执行）

Stage 2  脚手架与登录注册
   IN: sql.txt    OUT: 项目结构 + Login/Register/UserInfo/MainView
   GATE: qa 复检（resx 齐全、事件方法齐全、权限分支存在）

Stage 3  各业务窗体 CRUD
   IN: 项目骨架  OUT: 各功能窗体
   GATE: qa 复检（DataGridView 列格式、Cells 索引访问、CRUD 完整）

Stage 4  权限隔离
   IN: 窗体       OUT: 管理员/会员数据隔离
   GATE: qa 复检（非管理员 SQL 含 username 过滤）

Stage 5  界面美化
   IN: 功能完整版 OUT: 图片+新布局
   GATE: qa 复检（PictureBox 加载在 .cs、InitializeComponent 无循环）

Stage 6  后端验证
   IN: 全部代码   OUT: 验证报告
   GATE: qa 复检（6 表格列名与 DataPropertyName 匹配、增删改可执行）

Stage 7  文档交付
   IN: 全部成果   OUT: 课程设计报告 + 打包说明
   GATE: qa 复检（报告章节齐全、命名符合规范）
```

## 3. 回调复检闭环（核心机制）

复检不是可选项，而是每个阶段的强制门禁。闭环如下：

```
┌──────────┐   产出    ┌──────────┐   回调    ┌────────────┐
│ 执行智能体 │ ───────> │ 编排器    │ ───────> │ qa-reviewer│
└──────────┘          └──────────┘          └────────────┘
      ^                                            │
      │              发现 BLOCKER                   │ 判定
      └──────────── 回退修订 <───────────────────────┘
                          │ 全部通过
                          v
                    ┌──────────┐
                    │ 阶段放行  │ → 进入下一阶段
                    └──────────┘
```

### 3.1 提交（Submit）

执行智能体完成阶段产出后，向编排器提交复检请求，包含：
- 阶段编号
- 产物文件路径列表
- 自己完成的自检结果

### 3.2 回调（Callback）

编排器回调 qa-reviewer，传入：
- 阶段对应的复检清单（`standards/pitfall-checklist.md` 的对应小节）
- 产物路径
- 自动化脚本 `scripts/verify_project.py`

### 3.3 判定（Verdict）

qa-reviewer 按三级判定：

| 等级 | 含义 | 处理 |
|---|---|---|
| **BLOCKER** | 会导致功能失效/设计器报错/数据绑定失败 | 回退重做，不得放行 |
| **WARN** | 不影响运行但违反约定 | 记录，可放行但需说明 |
| **PASS** | 符合全部要求 | 放行 |

### 3.4 回退（Rollback）

发现 BLOCKER 时，编排器把问题清单打回给原执行智能体，注明：
- 问题现象（用户会看到什么）
- 违反的清单条目编号
- 修复方向（引用对应 skill 的具体章节）

执行智能体修订后重新提交，重复 3.2-3.4。

### 3.5 放行（Release）

全部 PASS 后，qa-reviewer 写入复检记录（见 `agent/memory-contract.md`），阶段放行。

## 4. 复检清单来源

复检清单不是凭空写的，而是来自真实返工记录。三类来源：

1. **硬性指标**：`standards/hard-requirements.md`（数据库≥4表、登录注册、权限等）。
2. **避坑清单**：`standards/pitfall-checklist.md`（用户每一步追问暴露的问题）。
3. **自动检查**：`scripts/verify_project.py`（列绑定、字段冲突、事件绑定、csproj）。

## 5. 上下文与记忆传递

见 `agent/memory-contract.md`。关键原则：每个阶段产物写入共享记忆，下一阶段智能体必须先读上一阶段的复检记录再开工，避免信息丢失导致返工。

## 6. 编排器伪代码

```python
def run_pipeline(spec):
    memory = load_memory()
    for stage in STAGES:
        executor = assign_agent(stage)          # 分配执行智能体
        artifacts = executor.execute(spec, memory)
        submit(artifacts, stage)                # 提交
        verdict = qa_reviewer.review(           # 回调复检
            artifacts,
            checklist=load_checklist(stage),
            auto_script='scripts/verify_project.py'
        )
        while verdict.has_blocker():
            executor.revise(verdict.blockers)   # 回退修订
            artifacts = executor.execute(spec, memory)
            verdict = qa_reviewer.review(artifacts, checklist, auto_script)
        memory.record(stage, artifacts, verdict)  # 写入记忆
        release(stage)                          # 放行
    return memory
```
