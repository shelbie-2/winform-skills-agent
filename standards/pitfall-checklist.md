# Pitfall Checklist — 避坑清单（复检核心依据）

**这份清单来自一次真实课程设计中用户的连续追问。每一条都对应一次返工。跳过任何一条，就会重复踩坑。**

复检官按此清单判定 BLOCKER / WARN / PASS。编号用于回退修订时引用。

---

## A. DataGridView 列绑定（返工最多的重灾区）

- [ ] **A1** 表格列必须提前在设计器里定义好，不能只靠运行时 AutoGenerateColumns。
- [ ] **A2** 列字段名用 `Column`/`Column1`/`Column2`（第一个不带数字），不要用中文列名或 colXxx。
- [ ] **A3** 列属性块**只能有 HeaderText/Name/ReadOnly**，**不能有 DataPropertyName 和 Width**——否则 VS 保存时整段清理。
- [ ] **A4** AddRange 每列单独一行，注释用中文列名。
- [ ] **A5** 单元格访问用 `Cells[0]` 索引，不用 `Cells["列名"]`。
- [ ] **A6** 数据绑定用 SQL 中文别名，或运行时 Ensure 兜底补 DataPropertyName。二选一，不可都不做。
- [ ] **A7** VS 反复清列时，Designer 标准格式 + .cs 里 Ensure 兜底双保险。
- [ ] **A8** DataPropertyName 要绑**数据库真实字段名**（id/username/...），不是中文别名；若绑真实字段则 SQL 去掉 `as 中文别名`。
- [ ] **A9** 每个 DataGridView 必须配 `.resx`，否则设计器加载异常。

## B. 设计器报错与字段冲突

- [ ] **B1** `InitializeComponent()` 里**禁止 for/foreach/局部数组/三元运算符**——会导致"需要标识符"、设计器打不开。展开成逐条语句。
- [ ] **B2** 批量改名后检查字段重名/类型冲突。曾把 Label 改名成 Column12 与列字段冲突，报"未能加载程序集 Animation"。
- [ ] **B3** `Controls.Add` 不能误加列对象（列不是 Control）。
- [ ] **B4** 所有事件绑定的方法必须在 .cs 中定义，否则编译/设计器报错。
- [ ] **B5** 连锁替换错误要核对：曾出现 a0~a5 应为 j~o、Column32 应为 Column9。

## C. 数据库访问风格

- [ ] **C1** 数据库访问**不要封装 DbHelper**，每个方法内完整写连接与命令。
- [ ] **C2** SQL 用 `string.Format` 拼接，不用参数化 `@x`（课程场景约定）。
- [ ] **C3** 连接串统一：`Data Source=.\SQLEXPRESS;database=BaseballDb;integrated security=yes`。
- [ ] **C4** 必须建立真实主外键，不是逻辑关联（参考案例的缺口）。

## D. 功能与权限

- [ ] **D1** 登录校验账号密码并取 role。
- [ ] **D2** 注册检查账号是否已存在。
- [ ] **D3** 修改个人信息（含改密码）。
- [ ] **D4** 会员 SQL 强制带 `where username='当前用户'`，防止越权。
- [ ] **D5** 管理员功能对会员用 MessageBox 提示，不隐藏入口（用户明确要求六卡片全显示）。
- [ ] **D6** 重置下拉框 `SelectedIndex = -1`（不显示内容），不是 0；搜索判断用 `>= 0`。
- [ ] **D7** 退出登录 ≠ 退出系统：退出登录回登录页不退出程序，用 loggingOut 标记避免误退。
- [ ] **D8** 窗口不要默认最大化（`WindowState = Normal`）。

## E. 界面与图片

- [ ] **E1** 图片从 CC0 图库下载后**必须实际查看**，确认主题正确（曾误把板球/篮球当棒球）。
- [ ] **E2** 图片加载放 `.cs` 的 Load 事件，用 try-catch 兜底；不放 Designer.cs。
- [ ] **E3** 横幅铺满用 `StretchImage`；Zoom 只显示中间一小块。
- [ ] **E4** 图片配置 csproj 的 CopyToOutputDirectory，并复制到输出目录。
- [ ] **E5** 换图时若文件被占用，用新文件名并改代码引用。
- [ ] **E6** Theme.cs 之类的辅助类若用户要求删除，把引用内联到使用处并删 csproj 项。

## F. 验证与交付

- [ ] **F1** 用 PowerShell 直连数据库验证 6 个表格查询列名与绑定匹配。
- [ ] **F2** 增删改 SQL 用事务回滚验证，不污染测试数据。
- [ ] **F3** 报告章节参考模板，内容按实际主题重写，不留旧主题痕迹。
- [ ] **F4** 打包命名 `**级**班项目(学号姓名).rar`，含数据库+源码+文档。

---

## 复检判定规则

| 编号分组 | 违反后果 |
|---|---|
| A、B 组任一条 | **BLOCKER**（设计器打不开/数据绑不上，必须回退） |
| C、D 组任一条 | **BLOCKER**（违反红线或功能错误） |
| E 组 | E1/E2 **BLOCKER**，其余 WARN |
| F 组 | F1/F2 **BLOCKER**（交付前必验），其余 WARN |

## 使用方式

qa-reviewer 复检时逐条核对，记录每条 PASS/FAIL。FAIL 的条目编号写入回退修订单，执行智能体按编号查对应 skill 的具体修复方法。
