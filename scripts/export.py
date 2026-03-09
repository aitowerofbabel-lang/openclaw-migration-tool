#!/usr/bin/env python3
"""
OpenClaw Migration Tool - Export (增强版)
支持预设模板和选择性导出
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
EXPORT_DIR = Path("C:/temp/openclaw/exports")

# 可导出的文件及描述
EXPORT_FILES = {
    "SOUL.md": "AI的性格和思维模式",
    "MEMORY.md": "长期记忆",
    "USER.md": "用户信息",
    "AGENTS.md": "代理配置",
    "TOOLS.md": "工具配置",
    "HEARTBEAT.md": "心跳配置",
    "IDENTITY.md": "AI身份信息",
}

# 可导出的目录及描述
EXPORT_DIRS = {
    "skills": "所有自定义Skills",
    "scripts": "所有脚本",
    "memory": "每日记忆文件",
}

# 预设模板
TEMPLATES = {
    "minimal": {
        "name": "Minimal 最小配置",
        "description": "仅包含核心配置，适合全新安装",
        "files": ["SOUL.md", "USER.md", "AGENTS.md"],
        "dirs": [],
    },
    "standard": {
        "name": "Standard 标准配置",
        "description": "包含配置+Skills，平衡选择",
        "files": ["SOUL.md", "USER.md", "AGENTS.md", "TOOLS.md", "HEARTBEAT.md"],
        "dirs": ["skills"],
    },
    "full": {
        "name": "Full 完整配置",
        "description": "包含所有内容，完整迁移",
        "files": list(EXPORT_FILES.keys()),
        "dirs": list(EXPORT_DIRS.keys()),
    },
    "custom": {
        "name": "Custom 自定义",
        "description": "自己选择要导出的内容",
        "files": [],
        "dirs": [],
    },
}

# 敏感文件（不导出）
SENSITIVE_FILES = [".env", "credentials", "*.key", "*.pem", "*.token"]

def get_export_name():
    timestamp = datetime.now().strftime("%Y-%m-%d")
    return f"openclaw-export-{timestamp}"

def should_exclude(path):
    path_str = str(path)
    for pattern in SENSITIVE_FILES:
        if pattern.startswith("*"):
            if path_str.endswith(pattern[1:]):
                return True
        elif pattern in path_str:
            return True
    return False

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

def show_templates():
    """显示预设模板"""
    print("\n📋 可用模板：")
    print("-" * 40)
    for key, template in TEMPLATES.items():
        print(f"\n【{key.upper()}】 {template['name']}")
        print(f"   {template['description']}")
        if template['files']:
            print(f"   文件: {', '.join(template['files'])}")
        if template['dirs']:
            print(f"   目录: {', '.join(template['dirs'])}")
    print("\n" + "-" * 40)

def get_template(template_name):
    """获取模板"""
    if template_name not in TEMPLATES:
        print(f"错误：未知模板 '{template_name}'")
        return None
    return TEMPLATES[template_name]

def export_workspace(export_path, selected_files, selected_dirs):
    """导出workspace目录"""
    workspace_export = export_path / "workspace"
    workspace_export.mkdir(parents=True, exist_ok=True)
    
    exported = []
    skipped = []
    
    for file in selected_files:
        src = WORKSPACE_DIR / file
        if src.exists():
            dst = workspace_export / file
            shutil.copy2(src, dst)
            exported.append(f"workspace/{file}")
        else:
            skipped.append(f"workspace/{file} (不存在)")
    
    for dir_name in selected_dirs:
        src = WORKSPACE_DIR / dir_name
        if src.exists() and src.is_dir():
            dst = workspace_export / dir_name
            shutil.copytree(src, dst, dirs_exist_ok=True)
            exported.append(f"workspace/{dir_name}/")
        else:
            skipped.append(f"workspace/{dir_name}/ (不存在)")
    
    return exported, skipped

def create_readme(export_path, exported, skipped, template_name, options):
    """创建README文件"""
    readme = export_path / "README.md"
    template = TEMPLATES.get(template_name, {})
    
    content = f"""# OpenClaw 配置导出

**导出时间**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**模板**: {template.get('name', 'Custom')}

## 导出选项

```json
{{
    "template": "{template_name}",
    "files": {json.dumps(selected_files, ensure_ascii=False)},
    "dirs": {json.dumps(selected_dirs, ensure_ascii=False)},
    "options": {json.dumps(options, ensure_ascii=False)}
}}
```

## 导出内容

### 已导出
"""
    for item in exported:
        content += f"- {item}\n"
    
    if skipped:
        content += "\n### 跳过\n"
        for item in skipped:
            content += f"- {item}\n"
    
    content += """
## 使用方法

1. 将此文件夹复制到你的OpenClaw工作目录
2. 使用导入工具选择性导入

## 敏感信息

以下内容未包含（需要手动配置）：
- API Keys
- 飞书凭证
- 其他敏感凭证

---
*由Migration Tool自动生成*
"""
    
    readme.write_text(content, encoding="utf-8")
    return content

def create_clawd(export_path, template_name):
    """创建CLAWD引导文件"""
    clawd = export_path / "CLAWD.md"
    template = TEMPLATES.get(template_name, {})
    
    files_list = template.get('files', [])
    dirs_list = template.get('dirs', [])
    
    content = f"""# OpenClaw 引导配置

这是从别人的OpenClaw导入的配置。

## 导出模板

{template.get('name', 'Custom')}
{template.get('description', '')}

## 包含内容

"""
    for f in files_list:
        content += f"- {f}\n"
    for d in dirs_list:
        content += f"- {d}/\n"
    
    content += """
## 下一步

1. 使用导入工具选择性导入
2. 查看 SOUL.md 了解AI的性格
3. 根据需要修改配置

---
*由Migration Tool自动生成*
"""
    
    clawd.write_text(content, encoding="utf-8")

def create_export_info(export_path, template_name, selected_files, selected_dirs, options):
    """创建导出信息文件"""
    info = {
        "version": "2.0",
        "template": template_name,
        "exported_files": selected_files,
        "exported_dirs": selected_dirs,
        "options": options,
        "export_time": datetime.now().isoformat(),
    }
    info_file = export_path / "export-info.json"
    info_file.write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")

def export(interactive=True, template_name=None):
    """执行导出"""
    selected_files = []
    selected_dirs = []
    options = {}
    
    if interactive:
        print("\n" + "=" * 50)
        print("  🦞 OpenClaw 配置导出工具")
        print("=" * 50)
        
        # 选择模板
        show_templates()
        print("\n【第一步】选择预设模板：")
        template_keys = list(TEMPLATES.keys())
        choice = ask_choice("选择模板：", [TEMPLATES[k]["name"] for k in template_keys])
        template_name = template_keys[choice]
        
        template = TEMPLATES[template_name]
        
        if template_name == "custom":
            # 自定义选择
            print("\n【第二步】选择配置文件：")
            file_descriptions = [EXPORT_FILES.get(f, "") for f in EXPORT_FILES.keys()]
            file_indices = ask_multi_select("选择配置文件：", list(EXPORT_FILES.keys()), file_descriptions)
            selected_files = [list(EXPORT_FILES.keys())[i] for i in file_indices]
            
            print("\n【第三步】选择目录：")
            dir_descriptions = [EXPORT_DIRS.get(d, "") for d in EXPORT_DIRS.keys()]
            dir_indices = ask_multi_select("选择目录：", list(EXPORT_DIRS.keys()), dir_descriptions)
            selected_dirs = [list(EXPORT_DIRS.keys())[i] for i in dir_indices]
        else:
            selected_files = template.get("files", [])
            selected_dirs = template.get("dirs", [])
        
        # 高级选项
        print("\n【第四步】高级选项：")
        options = {
            "include_hidden": ask_yes_no("包含隐藏文件？"),
            "compress": ask_yes_no("压缩为zip文件？"),
        }
        
        # 确认
        print("\n" + "=" * 50)
        print("  📦 导出确认")
        print("=" * 50)
        print(f"模板: {template['name']}")
        print(f"配置文件: {', '.join(selected_files) or '无'}")
        print(f"目录: {', '.join(selected_dirs) or '无'}")
        
        if not ask_yes_no("\n确认导出？"):
            print("已取消导出")
            return None
    else:
        # 非交互模式
        if template_name and template_name in TEMPLATES:
            template = TEMPLATES[template_name]
            selected_files = template.get("files", [])
            selected_dirs = template.get("dirs", [])
        else:
            selected_files = list(EXPORT_FILES.keys())
            selected_dirs = list(EXPORT_DIRS.keys())
    
    # 创建导出目录
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    
    export_name = get_export_name()
    export_path = EXPORT_DIR / export_name
    
    i = 1
    while export_path.exists():
        export_path = EXPORT_DIR / f"{export_name}-{i}"
        i += 1
    
    export_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\n⏳ 正在导出到 {export_path}...")
    
    # 导出
    exported, skipped = export_workspace(export_path, selected_files, selected_dirs)
    
    # 创建文件
    create_readme(export_path, exported, skipped, template_name, options)
    create_clawd(export_path, template_name)
    create_export_info(export_path, template_name, selected_files, selected_dirs, options)
    
    # 压缩
    if options.get("compress"):
        zip_path = export_path.with_suffix(".zip")
        print(f"\n📦 正在压缩...")
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for item in export_path.rglob("*"):
                if item.is_file():
                    arcname = item.relative_to(export_path)
                    zipf.write(item, arcname)
        # 删除原目录
        shutil.rmtree(export_path)
        export_path = zip_path
        print(f"✅ 已压缩为: {export_path.name}")
    
    print(f"\n✅ 导出成功!")
    print(f"📁 位置: {export_path}")
    print(f"\n已导出 ({len(exported)} 项):")
    for item in exported:
        print(f"   ✓ {item}")
    
    if skipped:
        print(f"\n跳过 ({len(skipped)} 项):")
        for item in skipped:
            print(f"   - {item}")
    
    return str(export_path)

if __name__ == "__main__":
    # 支持命令行参数
    interactive = "--non-interactive" not in sys.argv
    template = None
    for arg in sys.argv[1:]:
        if arg in TEMPLATES:
            template = arg
    export(interactive=interactive, template_name=template)
