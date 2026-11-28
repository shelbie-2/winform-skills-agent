---
name: datagridview-binding
description: DataGridView 预定义列绑定技能。当需要"表格提前绑定字段、写好列名、设计器可见"或遇到 DataGridView 列在设计器里空白、列又被清掉、DataPropertyName 绑不上数据时使用。本技能沉淀了一次真实开发中反复返工的全部教训。
agent_created: true
---

# DataGridView 预定义列绑定

## 用途

在 WinForms 设计器里为 DataGridView 预先定义好列（字段名、中文列头、数据绑定），并保证：
- 设计器中能看到列
- VS 反复保存后列不丢失
- 运行时数据能正确填入

这是整个开发中最容易返工的环节，务必严格按本技能执行。

## 一、VS 设计器认可的精确列格式

让用户**保存一次设计器**，然后读取 VS 真实生成的列代码，格式如下（这是唯一被设计器稳定识别的格式）：

```csharp
// 开头：列对象 new（第一个列不带数字）
this.dgv = new System.Windows.Forms.DataGridView();
this.Column = new System.Windows.Forms.DataGridViewTextBoxColumn();
this.Column1 = new System.Windows.Forms.DataGridViewTextBoxColumn();
this.Column2 = new System.Windows.Forms.DataGridViewTextBoxColumn();

// 表格配置块：AutoGenerateColumns=false，AddRange 每列单独一行
this.dgv.AutoGenerateColumns = false;
this.dgv.Columns.AddRange(new System.Windows.Forms.DataGridViewColumn[] {
this.Column,
this.Column1,
this.Column2});

// 列属性块：只能有 HeaderText / Name / ReadOnly
// 
// 账号
// 
this.Column1.HeaderText = "账号";
this.Column1.Name = "Column1";
this.Column1.ReadOnly = true;
```

字段声明区（每个字段单独一行）：
```csharp
private System.Windows.Forms.DataGridViewTextBoxColumn Column;
private System.Windows.Forms.DataGridViewTextBoxColumn Column1;
private System.Windows.Forms.DataGridViewTextBoxColumn Column2;
```

### 关键规则（违反必返工）

1. **字段名用 `Column` / `Column1` / `Column2`**（第一个不带数字），不要用中文列名，也不要用 `colXxx`。
2. **列属性块只能有 HeaderText / Name / ReadOnly 三个属性**。绝对不能有 `DataPropertyName` 和 `Width`——VS 保存时会把整段列创建代码清掉。
3. **AddRange 每列单独一行**，注释用中文列名（`// 账号`）。
4. **中文列名放 HeaderText**（界面显示用）。
5. **单元格访问用索引**：`Cells[0]` / `Cells[1]`，不要用 `Cells["列名"]`。

## 二、数据绑定的处理（关键矛盾）

VS 格式里不能写 DataPropertyName，但数据要绑到列上。解决方案二选一：

### 方案 A：SQL 用中文别名（简单）

SQL 查询用中文别名，DataTable 列名即为中文，HeaderText 与之匹配即可自动填充：
```sql
select l.id as 流水编号, l.username as 账号 from borrow_log l
```

### 方案 B：运行时兜底 Ensure（推荐，更稳）

在窗体 Load 里检查列是否完整/是否绑定，不够则重建并绑定真实字段名。**这段代码在 .cs 里，VS 保存设计器不会删它**：

```csharp
private void EnsureLogColumns()
{
    string[] headers = { "流水编号", "账号", "操作类型", "金额", "操作时间" };
    string[] fields = { "id", "username", "operation", "amount", "op_time" };
    if (dgvLog.Columns.Count < 5 || string.IsNullOrEmpty(dgvLog.Columns[0].DataPropertyName))
    {
        dgvLog.AutoGenerateColumns = false;
        dgvLog.Columns.Clear();
        for (int i = 0; i < headers.Length; i++)
        {
            DataGridViewTextBoxColumn col = new DataGridViewTextBoxColumn();
            col.HeaderText = headers[i];
            col.DataPropertyName = fields[i];
            col.Name = "colLog" + i;
            col.ReadOnly = true;
            dgvLog.Columns.Add(col);
        }
    }
}
// Load 开头调用
private void Form_Load(object sender, EventArgs e) { EnsureLogColumns(); /* ... */ }
```

此时 SQL 用真实字段名（不用别名）：
```sql
select l.id, l.username, l.operation from borrow_log l
```

## 三、设计器反复清列的根治

**现象**：明明写好了列，VS 打开设计器一保存，列创建代码就没了，只剩字段声明；表格变空。

**原因**：VS 只序列化它"认识"的列对象。手写列若格式不对（字段名/属性不符），保存时被视为无效而清理。

**对策**：Designer.cs 写标准格式（第一节）+ .cs 里写 Ensure 兜底（第二节方案 B）。双保险，VS 再怎么清，运行时都能恢复。

## 四、常见报错与修复

| 报错 | 原因 | 修复 |
|---|---|---|
| 设计器空白，列没了 | 列属性含 DataPropertyName/Width 被清理 | 删掉这两个属性 + Ensure 兜底 |
| "未能加载程序集 Animation" | 字段名冲突（如 Label 被改名成 Column12 与列字段撞名） | 重命名冲突控件，检查 Controls.Add 未误加列对象 |
| "需要标识符"，设计器加载失败 | InitializeComponent 里有 for/循环/局部变量 | 展开成逐条语句 |
| 列显示 Column1 但没数据 | DataPropertyName 没绑定 | 用方案 A 或 B |

## 五、复检要点

qa-reviewer 检查：
- [ ] 列字段名为 Column/Column1...
- [ ] 列属性块无 DataPropertyName/Width
- [ ] AddRange 每列一行
- [ ] Cells 按索引访问
- [ ] 每表格有 resx
- [ ] 有 Ensure 兜底或 SQL 中文别名
- [ ] 运行 `scripts/verify_project.py` 核对列数
