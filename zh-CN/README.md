# 显示配置管理器 · 中文版说明

本仓库是 [exytral/DisplayProfileManager](https://github.com/exytral/DisplayProfileManager) 的中文版 fork。界面已完整汉化，且**不会被后续更新冲掉**。

## 中文版原理

| 项目 | 说明 |
|---|---|
| 上游源码 | 保持原样，不修改任何 `.cs` / `.xaml` 文件 |
| 翻译词典 | `zh-CN/strings.json`，英文原文 → 中文译文 |
| 汉化时机 | 构建时由 `zh-CN/tools/apply.py` 精确替换界面文本 |
| 更新源 | 构建时改写为指向本中文版仓库 |
| 自动发布 | 上游发新版 → GitHub Actions 自动同步、汉化、编译、发布 |

这样做的好处：同步上游时**零代码冲突**，翻译词典独立维护，上游功能升级自动继承。

## 下载与安装

1. 打开本仓库 [Releases](../../releases/latest) 页面
2. 下载 `DisplayProfileManager-<版本>-x64-zh-CN-Portable.zip`
3. 解压到任意目录（建议 `D:\APP\Display Profile Manager`）
4. 运行 `DisplayProfileManager.exe`

如已有英文版，先退出并卸载英文版，再用中文版即可。

## 更新

程序内「设置 → 检查新版本」指向**本中文版仓库**。看到新版本后下载中文版压缩包覆盖解压即可，界面始终保持中文。

## 翻译维护

- 词典：`zh-CN/strings.json`（`strings` 对象，key 为英文原文，value 为译文）
- 空字符串 value 表示**故意保留英文**（内部标识符、日志令牌、贡献者名、GUID 等）
- 词库更新流程：
  ```bash
  python zh-CN/tools/extract.py    # 提取新版源码中的候选文本
  python zh-CN/tools/merge.py      # 与现有词典合并，列出待翻译项
  # 编辑 zh-CN/strings.json 补齐翻译
  python zh-CN/tools/apply.py --verify  # 试运行，确认覆盖数
  ```
- 构建时脚本只替换 UI 上下文里的字符串字面量，不会改动路径、日志、内部标记

## 手动触发构建

GitHub 仓库 → Actions → 「中文版自动发布」→ Run workflow。可指定上游版本号，默认取上游最新 Release。

## 已知限制

- 目前仅发布 x64 便携版（如需 x86/ARM64/安装版，可在 workflow 中扩展）
- 上游新增的界面文本在词典补齐前会短暂显示英文；补齐后下次发布即为中文
- 第三方主题文件（`.xaml`）中的英文不受本词典影响

## 许可

本项目遵循上游 MIT 许可证，详见 `LICENSE` 与 `THIRD-PARTY-LICENSES.md`。
