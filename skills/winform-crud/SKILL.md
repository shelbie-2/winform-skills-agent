---
name: winform-crud
description: WinForms 标准CRUD窗体开发技能。当需要创建"查询区+DataGridView+表单录入+增删改按钮"的信息管理窗体、搭建项目脚手架或配 resx 时使用。
agent_created: true
---

# WinForms CRUD 窗体开发

## 用途

创建符合课程要求、结构统一、设计器可编辑的 CRUD 窗体，并搭建项目脚手架。

## 标准三文件结构

每个窗体必须有三件套，缺一不可：
- `Xxx.cs` — 业务逻辑，构造函数只调 `InitializeComponent()`
- `Xxx.Designer.cs` — 控件声明与布局
- `Xxx.resx` — 资源文件（**即使为空也要有**，且注册到 csproj）

> 缺 resx 会导致 VS 设计器加载异常，DataGridView 列不显示。

## 窗体布局模式

```
┌─────────────────────────────┐
│ 标题 Label                  │
│ 查询区：关键词 + 下拉 + 查询/重置 │
│ DataGridView（ReadOnly，按索引访问）│
│ GroupBox：表单录入字段 + 增改删清空 │
└─────────────────────────────┘
```

## 数据库访问风格（用户明确要求，不可改）

**不要封装 DbHelper**。每个数据操作内部完整写：

```csharp
SqlConnection myConn = new SqlConnection();
myConn.ConnectionString = "Data Source=.\\SQLEXPRESS;database=BaseballDb;integrated security=yes";
string sql = string.Format("select ... where ... like '%{0}%'", key);
SqlCommand cmd = new SqlCommand(sql, myConn);
SqlDataAdapter sda = new SqlDataAdapter(cmd);
DataTable dt = new DataTable();
sda.Fill(dt);
dgv.DataSource = dt;
```

SQL 用 `string.Format` 拼接，不用参数化（课程场景约定）。

## 事件处理器

- 用命名方法（非 lambda），设计器友好：`btnAdd.Click += new EventHandler(this.btnAdd_Click);`
- 所有绑定的方法必须在 .cs 中定义，否则设计器/编译报错。

## 交互约定

- 下拉框重置：`SelectedIndex = -1`（不显示内容），搜索判断用 `>= 0`。
- 单元格访问：`Cells[0]` 索引方式。
- 删除前确认 `MessageBox.Show(..., MessageBoxButtons.YesNo)`。

## csproj 注册

- 每个 `.cs` 用 `<Compile Include>`，Designer.cs 加 `<DependentUpon>`
- 每个 `.resx` 用 `<EmbeddedResource Include>`，加 `<DependentUpon>`
- 图片资源用 `<None Include>` + `<CopyToOutputDirectory>PreserveNewest`

## 自检清单

- [ ] 三件套齐全
- [ ] 构造函数只调 InitializeComponent
- [ ] 数据库方法未封装
- [ ] 事件方法全部定义
- [ ] 下拉重置 -1
- [ ] Cells 索引访问
- [ ] csproj 全部注册且文件存在
