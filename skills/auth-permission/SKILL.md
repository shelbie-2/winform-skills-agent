---
name: auth-permission
description: 登录注册与权限隔离技能。当需要实现登录/注册/修改个人信息、管理员与会员权限分层、数据按用户隔离时使用。
agent_created: true
---

# 登录注册与权限隔离

## 用途

实现课程要求的登录、注册、修改个人信息，以及至少一种用户权限（管理员/会员）并能隔离数据。

## 功能清单

1. **登录**：查 users 表校验账号密码，查 role 传入主窗体。
2. **注册**：INSERT users，校验账号是否已存在。
3. **修改个人信息**：改 real_name/gender/phone/email；可改密码（校验原密码）。
4. **权限分层**：users.role 区分管理员/会员。

## 权限隔离（SQL 层，关键）

主窗体与各查询窗体按角色拼接不同 SQL：

```csharp
// 管理员：查全部
if (Role == "管理员")
    sql = "select ... from borrow_log where username like '%{0}%'";
// 会员：强制只查自己
else
    sql = "select ... from borrow_log where username='{0}' and username like '%{1}%'";
```

**会员 SQL 必须强制带 `where username='当前用户'`**，否则数据越权。

## 权限提示（菜单入口不隐藏）

用户要求：主界面六个功能卡片全部保留显示；会员点击管理员功能时用 MessageBox 提示，而不是隐藏入口：

```csharp
if (Role != "管理员")
{
    MessageBox.Show("只有管理员才可以...！", "权限提示", MessageBoxButtons.OK, MessageBoxIcon.Information);
    return;
}
```

## 退出登录 vs 退出系统

用户要求两者区分：
- **退出系统**：`Application.Exit()`
- **退出登录**：关主窗体回登录页，不退出程序。用标记避免误退：
```csharp
private bool loggingOut = false;
private void mnuLogout_Click(...) {
    loggingOut = true;
    new Login().Show();
    this.Close();
}
private void MainView_FormClosed(...) {
    if (!loggingOut) Application.Exit();
}
```

## 自检清单

- [ ] 登录校验账号密码并取 role
- [ ] 注册检查重名
- [ ] 改个人信息/密码
- [ ] 会员 SQL 带 username 过滤
- [ ] 管理员功能有权限提示
- [ ] 退出登录与退出系统分离
