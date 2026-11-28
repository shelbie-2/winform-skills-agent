#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_project.py — WinForms 项目综合静态复检脚本

依据 standards/pitfall-checklist.md 做机器可判定的检查：
  A. DataGridView 列绑定格式
  B. 设计器语法（循环/局部变量）与字段冲突
  C. resx 与 csproj 完整性
  D. 括号平衡与事件绑定

用法：
  python verify_project.py <项目源码目录>
示例：
  python verify_project.py "D:/.../WindowsFormsApp1"
"""
import sys, os, re, glob, collections

def read(path):
    with open(path, encoding="utf-8-sig", errors="ignore") as f:
        return f.read()

def strip_code(s):
    s = re.sub(r"//[^\n]*", "", s)
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r'@?"([^"\\]|\\.)*"', '""', s)
    s = re.sub(r"'([^'\\]|\\.)*'", "''", s)
    return s

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    cs_files = glob.glob(os.path.join(root, "*.cs"))
    designer_files = [f for f in cs_files if f.endswith(".Designer.cs")]
    blockers, warns, passes = [], [], []

    # ---- 括号平衡 ----
    for f in cs_files:
        s2 = strip_code(read(f))
        for o, c in [("{", "}"), ("(", ")")]:
            if s2.count(o) != s2.count(c):
                blockers.append(f"[B4] 括号不平衡: {os.path.basename(f)}")
    passes.append("括号平衡检查")

    # ---- 设计器禁用语法 ----
    for f in designer_files:
        s = read(f)
        name = os.path.basename(f)
        # 只检查 InitializeComponent 方法体
        m = re.search(r"private void InitializeComponent\(\)\s*\{(.*?)\n\s*\}", s, re.S)
        body = m.group(1) if m else s
        if re.search(r"\b(for|foreach)\s*\(", body):
            blockers.append(f"[B1] InitializeComponent 含循环: {name}")
        if re.search(r"\b\w+\[\]\s+\w+\s*=", body):
            blockers.append(f"[B1] InitializeComponent 含局部数组: {name}")
        if re.search(r"\?\s*(System\.Drawing|Color|true|false|\d)", body):
            blockers.append(f"[B1] InitializeComponent 含三元运算符: {name}")
    passes.append("设计器语法检查（无循环/局部数组/三元）")

    # ---- 字段类型冲突 ----
    for f in designer_files:
        s = read(f)
        news = re.findall(r"this\.(\w+) = new System\.Windows\.Forms\.(\w+)", s)
        names = collections.defaultdict(set)
        for nm, typ in news:
            names[nm].add(typ)
        for nm, typs in names.items():
            if len(typs) > 1:
                blockers.append(f"[B2] 字段类型冲突: {os.path.basename(f)} 的 {nm} = {typs}")
    passes.append("字段类型冲突检查")

    # ---- 列对象误加入 Controls ----
    for f in designer_files:
        s = read(f)
        cols = set(re.findall(r"this\.(Column\d*) = new System\.Windows\.Forms\.DataGridViewTextBoxColumn", s))
        for m in re.finditer(r"Controls\.Add\(this\.(\w+)\)", s):
            if m.group(1) in cols:
                blockers.append(f"[B3] Controls.Add 误加列对象: {os.path.basename(f)} {m.group(1)}")
    passes.append("列对象误加入控件集合检查")

    # ---- DataGridView 列属性块（不应含 DataPropertyName/Width）----
    for f in designer_files:
        s = read(f)
        if "DataGridViewTextBoxColumn" in s:
            if "DataPropertyName" in s:
                warns.append(f"[A3] Designer 含 DataPropertyName（VS 保存可能清理）: {os.path.basename(f)}")
            if re.search(r"this\.Column\d*\.Width\s*=", s):
                warns.append(f"[A3] Designer 列含 Width: {os.path.basename(f)}")
    passes.append("列属性块检查")

    # ---- Cells 按索引访问 ----
    for f in cs_files:
        if f.endswith(".Designer.cs"):
            continue
        s = read(f)
        if re.search(r'Cells\["[\u4e00-\u9fa5]', s):
            warns.append(f"[A5] 存在按中文列名访问 Cells: {os.path.basename(f)}")
    passes.append("Cells 索引访问检查")

    # ---- 事件绑定方法齐全 ----
    defined_all = set()
    for f in cs_files:
        defined_all.update(re.findall(r"\b(?:private|public|protected|internal)\s+void\s+(\w+)\s*\(", read(f)))
    for f in designer_files:
        s = read(f)
        handlers = set(re.findall(r"EventHandler\(this\.(\w+)\)", s))
        missing = handlers - defined_all
        if missing:
            blockers.append(f"[B4] 事件方法缺失: {os.path.basename(f)} -> {sorted(missing)}")
    passes.append("事件绑定方法检查")

    # ---- 每个 DataGridView 配 resx ----
    forms = set()
    for f in designer_files:
        forms.add(os.path.basename(f).replace(".Designer.cs", ""))
    for form in forms:
        resx = os.path.join(root, form + ".resx")
        if not os.path.exists(resx):
            blockers.append(f"[A9] 缺 resx: {form}.resx")
    passes.append("resx 配套检查")

    # ---- csproj 完整性 ----
    proj = glob.glob(os.path.join(root, "*.csproj"))
    if not proj:
        blockers.append("[F] 找不到 csproj")
    else:
        content = read(proj[0])
        items = re.findall(r'(?:Compile|EmbeddedResource|None)\s+Include="([^"]+)"', content)
        for it in items:
            p = os.path.join(root, it.replace("\\", os.sep))
            if not os.path.exists(p) and not it.endswith(".resx"):
                warns.append(f"[F] csproj 引用文件不存在: {it}")

    # ---- 输出报告 ----
    print("=" * 60)
    print("WinForms 项目静态复检报告")
    print("=" * 60)
    print(f"扫描目录: {root}")
    print(f"源码文件: {len(cs_files)}  设计器文件: {len(designer_files)}")
    print("-" * 60)
    print(f"[PASS]   检查项: {len(passes)}")
    for p in passes:
        print(f"   ✓ {p}")
    print("-" * 60)
    print(f"[WARN]   {len(warns)} 项")
    for w in warns:
        print(f"   ! {w}")
    print("-" * 60)
    print(f"[BLOCKER] {len(blockers)} 项")
    for b in blockers:
        print(f"   ✗ {b}")
    print("=" * 60)
    verdict = "BLOCKER — 必须回退修订" if blockers else ("WARN — 可放行但需说明" if warns else "PASS — 放行")
    print(f"判定: {verdict}")
    return 1 if blockers else 0

if __name__ == "__main__":
    sys.exit(main())
