---
name: sql-verification
description: SQL与前后端绑定验证技能。当需要验证数据库SQL能否正确执行、查询结果列名是否与DataGridView的DataPropertyName绑定一致、增删改业务是否可用时使用。
agent_created: true
---

# SQL 与前后端绑定验证

## 用途

在本机无法编译 C# 的情况下，用 PowerShell 直连 SQL Server，验证后端 SQL 与前端绑定的正确性。这是 qa-reviewer 的核心手段。

## 验证脚本

使用 `scripts/check_database.ps1`（本仓库提供），覆盖：

### 1. 环境检查
- SQL Server (SQLEXPRESS) 服务运行中
- BaseballDb 可连接
- 5 张表存在且有测试数据

### 2. 查询 SQL 验证（关键）
实际执行每个表格的查询 SQL，比对返回列名与 DataPropertyName：

```powershell
$cmd.CommandText = "select l.id, l.username, l.operation, l.amount, l.op_time from borrow_log l"
$da = New-Object System.Data.SqlClient.SqlDataAdapter($cmd)
$dt = New-Object System.Data.DataTable
$da.Fill($dt) | Out-Null
$actual = @($dt.Columns | ForEach-Object { $_.ColumnName })
# 与 DataPropertyName 列表比对
```

6 个表格：MainView、CategoryView、UserView、EquipmentView、BorrowDetail.dgv1/dgv2，全部要匹配。

### 3. 增删改业务验证（事务回滚）
用事务包裹，最后 Rollback，不污染测试数据：
- 添加分类/用户
- 借出登记（插记录 + 扣库存）
- 归还结算（改状态 + 回补库存 + 写流水）
- 删除记录

### 4. 权限隔离验证
会员 SQL（`where username='xxx'`）执行正常。

## 判定

- 任一查询列名与绑定不匹配 → BLOCKER
- 任一增删改 SQL 执行失败 → BLOCKER
- 数据量在回滚后变化 → BLOCKER（事务未生效/污染数据）

## 输出验证报告

记录：各表格行数、列名匹配结果、增删改影响行数、回滚后数据量。
