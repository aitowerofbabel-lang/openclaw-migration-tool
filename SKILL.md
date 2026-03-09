# Migration Tool - OpenClaw 配置导出/导入技能

> 一键导出/导入你的OpenClaw配置，支持预设模板和选择性导入

## 功能

当用户想导出/导入/分享OpenClaw配置时使用此技能。

## 预设模板

| 模板 | 说明 | 包含内容 |
|------|------|----------|
| **minimal** | 最小配置 | SOUL.md, USER.md, AGENTS.md |
| **standard** | 标准配置 | 配置 + Skills |
| **full** | 完整配置 | 所有内容 |

## 导出命令

```powershell
# 使用默认模板(minimal)导出
powershell -File D:\openclaw\workspace\skills\migration-tool\scripts\export.ps1

# 指定模板
powershell -File D:\openclaw\workspace\skills\migration-tool\scripts\export.ps1 -Template full
```

## 导入命令

```powershell
# 交互式导入
powershell -File D:\openclaw\workspace\skills\migration-tool\scripts\import.ps1

# 指定导入包
powershell -File D:\openclaw\workspace\skills\migration-tool\scripts\import.ps1 -Path "openclaw-export-2026-03-09"
```

## 导入时的冲突处理

当目标文件已存在时，会让你选择：
1. 全部覆盖
2. 全部跳过
3. 选择性处理

## 导出位置

所有导出包保存在：`C:\temp\openclaw\exports\`

## 使用场景

1. 分享给朋友 - 让朋友的龙虾快速达到你的水平
2. 备份配置 - 定期备份你的配置
3. 迁移配置 - 从一台电脑迁移到另一台

## 触发关键词

- "导出配置"
- "导入配置"
- "备份配置"
- "分享我的配置"
- "迁移"
