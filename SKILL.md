---
name: unwatermark
description: UnWatermark — an open-source video watermark removal tool with tkinter GUI, auto-ffmpeg download, and Tokyo Night dark theme.
category: software-development
triggers:
  - remove watermark from video
  - video watermark removal
  - unwatermark
  - tkinter video tool
  - ffmpeg watermark clear
---

# UnWatermark — 视频水印清除工具

一键清除视频水印的开源 Python 工具，带 tkinter 图形界面。

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行
python unwatermark.py
```

首次运行会自动下载 ffmpeg（约 30MB），仅需一次。

## 系统要求

- Python 3.8+
- Windows / macOS / Linux
- ffmpeg（自动下载，也可自行安装到 PATH）

## 使用说明

1. **选择视频** — 点击「选择视频」按钮或拖拽文件到窗口
2. **预览** — 自动提取第 1 秒画面作为预览
3. **处理** — 点击「开始处理」，等待进度条走完
4. **输出** — 处理后的视频在原文件同目录，文件名标注 `_无水印`

### 参数说明

- **缩放比例**：默认 1.15x（放大后裁切左上角，适配主流短视频平台水印位置）
- **水印类型**：支持左上角 logo 水印、右下角文字水印、全屏网格水印

## 常见问题

### CMD 窗口弹窗（仅 Windows）

所有 ffmpeg 子进程调用已使用 `subprocess.CREATE_NO_WINDOW` 隐藏控制台窗口，正常使用不会闪窗。

### 中文路径乱码

ffmpeg 子进程输出用 `text=False` + `stderr.decode('utf-8', errors='replace')` 处理，不会因 gbk 解码崩溃。

### 拖拽支持

依赖 `tkinterdnd2` 库，未安装时回退到纯按钮操作，不影响核心功能。

## 技术架构

```
unwatermark.py         # 主程序（539行）
├── _find_ffmpeg()     # 自动定位或下载 ffmpeg
├── _auto_download_ffmpeg()  # 后台静默下载
├── ModernProgressBar  # 自绘 Canvas 进度条
├── WatermarkRemoverApp      # 核心 GUI 类
│   ├── select_video()
│   ├── _extract_preview()
│   ├── _process_video()
│   └── _get_video_info()
└── main()             # 入口
```

## 已知限制

- 大体积视频（>2GB）处理较慢，受限于 ffmpeg 的 CPU 解码性能
- 不支持批量处理（单次一个视频）
- 撤销操作需重新选择原视频

## 依赖

| 包 | 版本 | 用途 |
|---|---|---|
| Pillow | >=10.0 | 预览帧图片处理 |
| requests | >=2.28 | 自动下载 ffmpeg |
| tkinterdnd2 | >=0.3 | 拖拽支持（可选） |

## 参考

- [FFmpeg 官方文档](https://ffmpeg.org/documentation.html)
- [tkinterdnd2](https://github.com/pmgagne/tkinterdnd2)
