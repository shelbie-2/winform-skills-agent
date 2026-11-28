---
name: ui-beautify
description: WinForms 界面美化技能。当需要让界面更像高级Web网站、用PictureBox加图片、改成侧边栏+主内容区布局、换横幅图时使用。
agent_created: true
---

# WinForms 界面美化

## 用途

把朴素的 WinForms 界面改造成"高级 Web 网站"观感：左侧深色导航栏 + 右侧主内容区 + 顶部大图横幅 + 彩色卡片。

## 图片素材

1. **来源**：Pexels / Pixabay 等 CC0 免费可商用图库。
2. **必须验证**：下载后用图像查看工具实际看图，确认主题正确。曾误把板球、篮球、足球当棒球图——务必看图后再用。
3. **存放**：项目 `Resources/` 目录，csproj 配 `<CopyToOutputDirectory>PreserveNewest`。
4. **加载方式（关键）**：在窗体 `.cs` 的 Load 事件里读取，**绝不放 Designer.cs**：
```csharp
try {
    string imgPath = Path.Combine(Application.StartupPath, "Resources", "img_banner.jpg");
    if (File.Exists(imgPath)) picBanner.Image = Image.FromFile(imgPath);
} catch { }
```
5. **铺满横幅**：`SizeMode = PictureBoxSizeMode.StretchImage`（Zoom 只显示中间一小块）。

## 布局模板（侧边栏 + 主内容区）

```
窗体 1280x800
├─ 顶部 MenuStrip (高25)
├─ 左侧 sidePanel (215px, 深色 #122A21)
│   ├─ 品牌标题 + 副标题
│   └─ 导航按钮 8个 (导航按钮逐条定义，禁止循环)
└─ 右侧 mainPanel (填充)
    ├─ picBanner 横幅 (1025x280) + bannerShade 半透明遮罩 + 标题
    ├─ pnlCards 六宫格卡片 (3x2)
    ├─ panelBanner 查询条
    └─ dgvLog 表格
```

配色参考：主绿 #1AAD6F，深绿 #108957，卡片用绿/蓝/橙/紫/青/红六色。

## 设计器铁律（违反必报错）

1. **InitializeComponent 里禁止 for/foreach/局部数组/三元运算符**。曾因用 for 循环批量设导航按钮导致设计器报"需要标识符"、整个窗体打不开。必须展开成逐条语句：
```csharp
this.navEquipment.BackColor = Color.FromArgb(26,52,41);
this.navEquipment.Location = new Point(12, 100);
// ... 每个按钮都逐条写
```
2. **字段名唯一**：批量改名后检查重名。曾把 Label 改成 Column12 与列字段冲突，报"未能加载程序集 Animation"。
3. **事件方法齐全**：Designer 里绑定的每个方法都要在 .cs 定义。

## 换图注意

运行中的程序会占用图片文件导致无法覆盖。换图时用新文件名（如 img_banner2.jpg）并改代码引用，或先关闭程序。

## 自检清单

- [ ] 图片实际查看确认主题
- [ ] 图片加载在 .cs 的 Load
- [ ] StretchImage 铺满
- [ ] csproj 配图片复制
- [ ] InitializeComponent 无循环/局部变量
- [ ] 字段名无冲突
- [ ] 事件方法齐全
- [ ] 括号平衡
