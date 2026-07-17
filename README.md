# UnWatermark 视频水印清除工具

简洁高效的视频水印清除工具，自动识别并移除视频中的水印。

## 功能

- 选择视频后自动提取预览帧
- 支持拖拽视频文件到窗口
- 自动下载 ffmpeg（首次运行）
- 智能去水印（支持左上角/右下角/全屏水印）
- 实时处理进度显示
- 极简 UI，一键操作

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行
python unwatermark.py
```

> 首次运行会自动下载 ffmpeg（约 30MB），仅需一次。

## 依赖

- Python 3.8+
- tkinter（Python 自带）
- Pillow
- tkinterdnd2
- requests

## 使用方法

1. 启动程序
2. 点击「选择视频」或拖拽视频文件到窗口
3. 点击「开始处理」
4. 处理后的视频保存在原视频同目录，文件名标注 `_无水印`

## 开源协议

MIT License

## 免责声明

本工具仅供学习研究使用，请勿用于侵犯他人合法权益的场景。用户使用本工具所产生的任何法律责任由用户自行承担。


## ZIP 安装（通用方式）

项目提供 ZIP 包，适用于各类工具平台（Hermes Agent、WorkBuddy、MCP 等）的导入安装。

### 从 ZIP 安装

```bash
# 1. 下载并解压
unzip UnWatermark.zip -d /path/to/projects/

# 2. 安装依赖
cd /path/to/projects/UnWatermark
pip install -r requirements.txt

# 3. 运行
python unwatermark.py
```

ZIP 包内含 `manifest.json` 元信息文件，各类工具可自动识别项目结构和依赖。

### 作为 Hermes Agent Skill 安装

```bash
# 方式一：从本地目录安装
hermes skill install /path/to/UnWatermark

# 方式二：从 ZIP 解压后安装
unzip UnWatermark.zip
hermes skill install ./UnWatermark

# 方式三：从 GitHub 安装（SKILL.md 直链）
hermes skills install https://raw.githubusercontent.com/your-username/UnWatermark/main/SKILL.md
```

安装后，对话中提及以下关键词会自动加载该技能：

- `remove watermark from video`
- `unwatermark`
- `视频水印清除`

### 作为 WorkBuddy / MCP 工具导入

```bash
# 解压到 WorkBuddy skills 目录
unzip UnWatermark.zip -d ~/.workbuddy/skills/

# 或在 WorkBuddy 中运行
workbuddy skill import /path/to/UnWatermark.zip
```

> 具体导入方式取决于目标工具——ZIP 包的标准结构（`manifest.json` + `SKILL.md` + 源码）兼容多数支持 ZIP 导入的工具平台。

## 项目文件结构

```
UnWatermark/
├── unwatermark.py       # 主程序（纯 Python，539 行）
├── SKILL.md             # Hermes Agent 技能文件
├── manifest.json        # 通用导入元信息
├── README.md            # 本文件
├── LICENSE              # MIT 协议
├── requirements.txt     # 依赖清单
└── .gitignore           # Git 排除规则
```

## 开源协议

本项目基于 MIT 协议开源。

## 免责声明

本工具仅供学习研究使用，请勿用于侵犯他人合法权益的场景。
