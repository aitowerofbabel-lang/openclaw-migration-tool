#!/usr/bin/env python3
"""
OpenClaw Migration Tool - Import (增强版)
支持选择性导入
"""

import os
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
import sys

# 配置
WORKSPACE_DIR = Path("D:/openclaw/workspace")
OPENCLAW_DIR = Path(os.environ.get("OPENCLAW_DIR", os.path.expanduser("~/.openclaw")))

def ask_yes_no(question):
    while True:
        response = input(f"{question} [y/n]: ").strip().lower()
        if response in ["y", "yes", "是", "1"]:
            return True
        elif response in ["n", "no", "否", "0"]:
            return False
        print("请输入 y 或 n")

def ask_choice(prompt, options):
    print(f"\n{prompt}")
    for i, option in enumerate(options, 1):
        print(f"  {i}. {option}")
    while True:
        try:
            choice = int(input("选择: ").strip())
            if 1 <= choice <= len(options):
                return choice - 1
        except ValueError:
            pass
        print("无效选择，请重试")

def ask_multi_select(prompt, items, descriptions=None):
    print(f"\n{prompt}")
    print("  0. 全选")
    print("  1. 全不选")
    for i, item in enumerate(items, 2):
        desc = f" - {descriptions[i-2]}" if descriptions and i-2 < len(descriptions) else ""
        print(f"  {i}. {item}{desc}")
    
    while True:
        response = input("\n输入序号（逗号分隔，如 1,3,5）: ").strip()
        if response == "0":
            return list(range(len(items)))
        elif response == "1":
            return []
        try:
            indices = [int(x.strip()) - 2 for x in response.split(",") if x.strip()]
            if all(0 <= i < len(items) for i in indices):
                return indices
        except:
            pass
        print("无效输入，请重试")

def find_export_package(path_str):
    """查找导出包"""
    path = Path(path_str)
    
    # 直接是目录
    if path.is_dir():
        if (path / "export-info.json").exists() or (path / "workspace").exists():
            return path
        # 查找子目录
        for sub in path.iterdir():
            if sub.is_dir() and ((sub / "export-info.json").exists() or (sub / "workspace").exists()):
                return sub
    
    # 是zip文件
    if path.suffix == ".zip":
        return path
    
    # 搜索EXPORT_DIR
    export_dir = Path("C:/temp/openclaw/exports")
    if export_dir.exists():
        for sub in export_dir.rglob("*"):
            if sub.name == path_str or path_str in sub.name:
                if sub.is_dir() and ((sub / "export-info.json").exists() or (sub / "workspace").exists()):
                    return sub
                if sub.suffix == ".zip":
                    return sub
    
    return None

def load_export_info(export_path):
    """加载导出信息"""
    # 检查是否是zip
    if export_path.suffix == ".zip":
        with zipfile.ZipFile(export_path, "r") as zipf:
            if "export-info.json" in zipf.namelist():
                info = json.loads(zipf.read("export-info.json").decode("utf-8"))
                return info, True
            return None, True
    
    # 目录
    info_file = export_path / "export-info.json"
    if info_file.exists():
        info = json.loads(info_file.read_text(encoding="utf-8"))
        return info, False
    
    return None, False

def list_package_contents(export_path, is_zip=False):
    """列出包内容"""
    contents = {"files": [], "dirs": []}
    
    if is_zip:
        with zipfile.ZipFile(export_path, "r") as zipf:
            for name in zipf.namelist():
                if name.endswith("/"):
                    contents["dirs"].append(name.rstrip("/"))
                else:
                    contents["files"].append(name)
    else:
        workspace = export_path / "workspace"
        if workspace.exists():
            for item in workspace.iterdir():
                rel_path = f"workspace/{item.name}"
                if item.is_file():
                    contents["files"].append(rel_path)
                else:
                    contents["dirs"].append(rel_path.rstrip("/"))
    
    return contents

def import_workspace(export_path, selected_files, selected_dirs, is_zip=False):
    """导入workspace目录"""
    imported = []
    skipped = []
    conflicts = []
    
    workspace = export_path / "workspace"
    
    if is_zip:
        with zipfile.ZipFile(export_path, "r") as zipf:
            # 导入选中的文件
            for file in selected_files:
                arc_name = file
                src = workspace / file if workspace.exists() else Path(file)
                
                # 从zip提取
                if arc_name in zipf.namelist():
                    dst = WORKSPACE_DIR / file
                    # 检查冲突
                    if dst.exists():
                        conflicts.append(file)
                        continue
                    
                    # 提取
                    content = zipf.read(arc_name)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(content)
                    imported.append(file)
                else:
                    skipped.append(f"{file} (不存在)")
            
            # 导入选中的目录
            for dir_name in selected_dirs:
                dir_path = f"workspace/{dir_name}"
                dst = WORKSPACE_DIR / dir_name
                
                # 检查冲突
                if dst.exists():
                    conflicts.append(dir_name)
                    continue
                
                # 提取
                for arc_name in zipf.namelist():
                    if arc_name.startswith(dir_path + "/"):
                        rel = arc_name[len(dir_path)+1:]
                        target = dst / rel
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(zipf.read(arc_name))
                
                imported.append(f"{dir_name}/")
    else:
        # 导入文件
        for file in selected_files:
            src = workspace / file
            dst = WORKSPACE_DIR / file
            
            if src.exists():
                if dst.exists():
                    conflicts.append(file)
                    continue
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                imported.append(file)
            else:
                skipped.append(f"{file} (不存在)")
        
        # 导入目录
        for dir_name in selected_dirs:
            src = workspace / dir_name
            dst = WORKSPACE_DIR / dir_name
            
            if src.exists():
                if dst.exists():
                    conflicts.append(dir_name)
                    continue
                shutil.copytree(src, dst)
                imported.append(f"{dir_name}/")
            else:
                skipped.append(f"{dir_name} (不存在)")
    
    return imported, skipped, conflicts

def handle_conflicts(conflicts, overwrite_all=False):
    """处理冲突"""
    overwrite = overwrite_all
    
    if not conflicts:
        return {}
    
    decisions = {}
    
    print("\n⚠️  发现冲突（目标文件已存在）：")
    for item in conflicts:
        print(f"   - {item}")
    
    if overwrite_all:
        return {item: True for item in conflicts}
    
    print("\n选择处理方式：")
    print("  1. 全部覆盖")
    print("  2. 全部跳过")
    print("  3. 选择性处理")
    
    choice = ask_choice("选择：", ["全部覆盖", "全部跳过", "选择性处理"])
    
    if choice == 0:
        return {item: True for item in conflicts}
    elif choice == 1:
        return {item: False for item in conflicts}
    else:
        for item in conflicts:
            decisions[item] = ask_yes_no(f"覆盖 {item}？")
        return decisions

def import_config(interactive=True, path_str=None):
    """执行导入"""
    # 获取导入路径
    if not path_str:
        print("\n" + "=" * 50)
        print("  🦞 OpenClaw 配置导入工具")
        print("=" * 50)
        
        print("\n请输入导出包路径：")
        print("  - 可以是文件夹路径")
        print("  - 可以是zip文件路径")
        print("  - 可以只是导出包名称")
        
        path_str = input("\n路径: ").strip()
    
    export_path = find_export_package(path_str)
    
    if not export_path:
        print(f"❌ 找不到导出包: {path_str}")
        return None
    
    print(f"\n✅ 找到导出包: {export_path}")
    
    # 加载导出信息
    info, is_zip = load_export_info(export_path)
    
    if info:
        print(f"\n📋 导出信息：")
        print(f"   模板: {info.get('template', 'unknown')}")
        print(f"   时间: {info.get('export_time', 'unknown')}")
    else:
        print("\n⚠️  无法读取导出信息，将显示所有可用内容")
    
    # 列出内容
    contents = list_package_contents(export_path, is_zip)
    
    available_files = [f.replace("workspace/", "") for f in contents["files"] if f.startswith("workspace/")]
    available_dirs = [d.replace("workspace/", "") for d in contents["dirs"] if d.startswith("workspace/")]
    
    selected_files = []
    selected_dirs = []
    
    if interactive:
        # 选择导入内容
        print("\n【第一步】选择要导入的文件：")
        print(f"可用文件: {', '.join(available_files) or '无'}")
        if available_files:
            file_indices = ask_multi_select("选择文件：", available_files)
            selected_files = [available_files[i] for i in file_indices]
        
        print("\n【第二步】选择要导入的目录：")
        print(f"可用目录: {', '.join(available_dirs) or '无'}")
        if available_dirs:
            dir_indices = ask_multi_select("选择目录：", available_dirs)
            selected_dirs = [available_dirs[i] for i in dir_indices]
        
        if not selected_files and not selected_dirs:
            print("❌ 未选择任何内容")
            return None
        
        # 确认
        print("\n" + "=" * 50)
        print("  📥 导入确认")
        print("=" * 50)
        print(f"文件: {', '.join(selected_files) or '无'}")
        print(f"目录: {', '.join(selected_dirs) or '无'}")
        
        if not ask_yes_no("\n确认导入？"):
            print("已取消导入")
            return None
    else:
        # 非交互：导入全部
        selected_files = available_files
        selected_dirs = available_dirs
    
    # 检查冲突
    conflicts = []
    for f in selected_files:
        if (WORKSPACE_DIR / f).exists():
            conflicts.append(f)
    for d in selected_dirs:
        if (WORKSPACE_DIR / d).exists():
            conflicts.append(d)
    
    # 处理冲突
    if conflicts:
        overwrite_decisions = handle_conflicts(conflicts)
        # 移除需要跳过的
        selected_files = [f for f in selected_files if not overwrite_decisions.get(f, True) or f not in conflicts]
        selected_dirs = [d for d in selected_dirs if not overwrite_decisions.get(d, True) or d not in conflicts]
    
    # 执行导入
    print("\n⏳ 正在导入...")
    imported, skipped, _ = import_workspace(export_path, selected_files, selected_dirs, is_zip)
    
    print(f"\n✅ 导入成功!")
    print(f"\n已导入 ({len(imported)} 项):")
    for item in imported:
        print(f"   ✓ {item}")
    
    if skipped:
        print(f"\n跳过 ({len(skipped)} 项):")
        for item in skipped:
            print(f"   - {item}")
    
    print("\n💡 提示：导入完成后可能需要重启OpenClaw")
    
    return {"imported": imported, "skipped": skipped}

if __name__ == "__main__":
    interactive = "--non-interactive" not in sys.argv
    path_str = None
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            path_str = arg
    import_config(interactive=interactive, path_str=path_str)
