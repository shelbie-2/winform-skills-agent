---
name: database-design
description: 信息系统数据库设计技能。当需要为课程设计建立 SQL Server 数据库（至少4张表、真实主外键、测试数据、业务SQL）时使用。
agent_created: true
---

# 数据库设计

## 用途

为 C# WinForms 信息系统设计 SQL Server 数据库，满足课程硬性指标：至少 4 张表、真实主外键关联、覆盖核心业务。

## 标准表结构（5 表骨架）

参考案例的成熟骨架，换主题时套用：

| 表 | 作用 | 关键字段 |
|---|---|---|
| users | 用户与权限 | id, username, password, role, real_name, gender, phone, email |
| categories | 分类字典 | id, category_name, description |
| 业务主表 | 核心对象（如 equipment） | id, name, category_id(FK), ... , stock, status |
| 明细表 | 业务记录（如 borrow_records） | id, username, item_id(FK), quantity, dates, fee |
| 流水表 | 操作日志（如 borrow_log） | id, username, operation, amount, op_time |

## 铁律

1. **表数 ≥ 4**；**必须建立真实 FOREIGN KEY**（参考花店案例的缺口就是只有逻辑关联，正式版必须补真实外键）。
2. users 表必须有 `role` 字段区分权限。
3. 有流水表支撑核心业务闭环。
4. 数据库名默认 BaseballDb；连接串：`Data Source=.\SQLEXPRESS;database=BaseballDb;integrated security=yes`。
5. 查询 SQL **用真实字段名**，不用 `as 中文别名`（与 DataGridView 绑定约定一致，详见 datagridview-binding）。

## 交付物 sql.txt 内容

1. CREATE DATABASE / USE
2. 5 张表 CREATE TABLE（含主外键）
3. 测试数据 INSERT
4. 各窗体查询 SQL 示例
5. 增删改 SQL 示例（借出扣库存、归还回补+写流水等）

## SQL 风格（用户明确要求）

- 用 `string.Format` 拼接，不用参数化 `@x`（课程场景约定）。
- 但数据库方法内部完整写连接，不封装 DbHelper。

## 验证

用 `scripts/check_database.ps1` 直连 SQL Server 执行全部查询与增删改（事务回滚），确认列名与 DataPropertyName 匹配。
