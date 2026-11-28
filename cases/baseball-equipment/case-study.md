# 案例：棒球器材管理系统

本案例是整套技能库的**参考实现**，展示了 7 个 skill 协同产出的完整成果。换主题时以本案例为蓝本，按 `standards/adaptation-standard.md` 改编。

## 基本信息

- **技术栈**：.NET Framework 4.8 + WinForms + ADO.NET 直连 + SQL Server SQLEXPRESS
- **数据库**：BaseballDb，5 张表（users / categories / equipment / borrow_records / borrow_log）
- **角色**：管理员 / 会员
- **视图数**：11 个窗体

## 核心业务闭环

```
器材入库 → 借出登记（扣库存）→ 归还结算（按天数×日租金×数量算费、回补库存、写流水）→ 明细与流水查询
```

## 数据表骨架

| 表 | 作用 |
|---|---|
| users | 账号、密码、角色、个人信息 |
| categories | 器材分类字典 |
| equipment | 器材主表（含库存、状态、日租金、押金） |
| borrow_records | 借用明细（数量、借出/归还时间、费用） |
| borrow_log | 操作流水 |

主外键：equipment.category_id → categories.id、borrow_records.equipment_id → equipment.id 等（真实 FK 约束）。

## 功能清单

- 登录 / 注册 / 修改个人信息（含改密码）
-器材管理（增删改查、库存）
- 分类管理（管理员）
- 用户管理（管理员）
- 借还登记（TreeView + ListView + 右键菜单，借出/归还结算闭环）
- 借用明细（双 DataGridView 联查）
- 主界面流水查询与删除
- 权限隔离：会员只能看自己的流水/记录

## 界面截图

见 `screens/` 目录。整体风格为左侧深色导航栏 + 右侧主内容区 + 顶部大图横幅 + 六宫格卡片。

## 目录内容

- `database/schema-and-sql.txt` — 建表、测试数据、全部业务 SQL
- `docs/user-guide.txt` — 使用说明
- `screens/` — 界面截图

## 复检记录（摘要）

- 6 个表格查询 SQL 列名与 DataPropertyName 100% 匹配（PowerShell 直连验证）
- 增删改业务（借出扣库存、归还回补+写流水、删除）事务回滚验证通过
- 设计器列丢失、字段冲突、for 循环报错等问题均已按 `standards/pitfall-checklist.md` 修复

## 复用了哪些 skill

| 阶段 | skill |
|---|---|
| 数据库 | database-design |
| 窗体 CRUD | winform-crud + datagridview-binding + auth-permission |
| 界面 | ui-beautify |
| 验证 | sql-verification |
| 文档 | course-report |
