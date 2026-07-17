#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
视频水印清除工具
自动清除左上角、右下角水印
使用方法：选择视频 -> 点击开始处理
"""

import os
import sys
import subprocess
import json
import threading
from tkinter import Tk as TkBase, Label, Button, Frame, messagebox, filedialog, Canvas, StringVar, Entry
import tkinterdnd2
from PIL import Image, ImageTk
import io

# ====== Windows 隐藏 CMD 弹窗 ======
if sys.platform == "win32":
    _HIDE_WINDOW = subprocess.CREATE_NO_WINDOW
else:
    _HIDE_WINDOW = 0


# ====== 查找 ffmpeg（支持 PyInstaller 打包模式） ======
def _find_ffmpeg() -> str:
    """返回 ffmpeg 可执行路径（支持自动下载）"""
    # 1. 打包模式下，先看解压目录
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        candidates = [
            os.path.join(sys._MEIPASS, 'ffmpeg.exe'),
            os.path.join(sys._MEIPASS, 'bin', 'ffmpeg.exe'),
            os.path.join(sys._MEIPASS, 'tools', 'ffmpeg.exe'),
        ]
        for p in candidates:
            if os.path.exists(p):
                return p
    # 2. 同目录下
    exe_dir = os.path.dirname(os.path.abspath(__file__))
    local = os.path.join(exe_dir, 'ffmpeg.exe')
    if os.path.exists(local):
        return local
    # 3. 环境变量 PATH
    import shutil
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    # 4. 不存在 -> 自动下载
    return _auto_download_ffmpeg(exe_dir)

def _auto_download_ffmpeg(dest_dir: str) -> str:
    """自动下载静态 ffmpeg 到目标目录（首次运行）"""
    target = os.path.join(dest_dir, "ffmpeg.exe")
    if os.path.exists(target):
        return target
    
    # 用多个备用源
    urls = [
        "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip",
    ]
    zip_path = os.path.join(dest_dir, "_ffmpeg_dl.zip")
    
    for url in urls:
        try:
            import urllib.request
            import zipfile
            
            def _progress(b, bs, total):
                if total > 0:
                    pct = min(100, b * bs * 100 // total)
                    print(f"\r  正在下载 ffmpeg... {pct}%", end="")
            
            print("\n📥 首次使用需要下载 ffmpeg（约30MB）...")
            urllib.request.urlretrieve(url, zip_path, _progress)
            print()
            
            with zipfile.ZipFile(zip_path, "r") as zf:
                for name in zf.namelist():
                    if name.endswith("ffmpeg.exe") and "bin" in name:
                        zf.extract(name, dest_dir)
                        src = os.path.join(dest_dir, name)
                        if os.path.exists(src):
                            shutil.move(src, target)
                            # 清理
                            extract_base = os.path.dirname(os.path.dirname(name))
                            full_base = os.path.join(dest_dir, extract_base)
                            if os.path.exists(full_base):
                                shutil.rmtree(full_base)
                        break
            
            os.remove(zip_path)
            print(f"✅ ffmpeg 下载完成")
            return target if os.path.exists(target) else "ffmpeg"
        except Exception as e:
            print(f"  ⚠️ 下载失败: {e}")
            try:
                os.remove(zip_path)
            except:
                pass
            continue
    
    print("❌ 无法自动下载 ffmpeg，请手动下载放到程序目录")
    print("   下载地址: https://www.gyan.dev/ffmpeg/builds/")
    print("   或者安装到系统 PATH 中")
    return "ffmpeg"

_FFMPEG_PATH = _find_ffmpeg()

# ── Tokyo Night 调色板 ──────────────────────────────────────────
C_BG_DARK   = "#1a1b26"   # 最底层
C_BG_MED    = "#24283b"   # 面板/卡片层
C_BG_LIGHT  = "#2f3343"   # 控件背景
C_BORDER    = "#3b4261"   # 边框
C_TEXT      = "#a9b1d6"   # 主文字
C_TEXT_MUTED= "#565f89"   # 辅文字
C_ACCENT    = "#7aa2f7"   # 蓝色主色调
C_ACCENT2   = "#bb9af7"   # 紫色副色调
C_GREEN     = "#9ece6a"   # 成功
C_ORANGE    = "#e0af68"   # 警告
C_RED       = "#f7768e"   # 错误
C_TROUGH    = "#1f2335"   # 进度条轨道
C_FILL      = "#7aa2f7"   # 进度条填充

FONT_TITLE  = ("Microsoft YaHei UI", 13, "bold")
FONT_BTN    = ("Microsoft YaHei UI", 10)
FONT_INFO   = ("Microsoft YaHei UI", 9)
FONT_MONO   = ("Consolas", 9)


class ModernProgressBar(Canvas):
    """自绘现代风格进度条（替换 tkinter.Scale）"""
    def __init__(self, master, width=300, height=22, **kwargs):
        self._value = 0
        self._bar_height = 8
        super().__init__(master, width=width, height=height,
                         bg=C_BG_DARK, highlightthickness=0, **kwargs)
        self.bind("<Configure>", self._redraw)
        self.draw(0)

    def draw(self, value):
        self._value = max(0, min(100, value))
        self._redraw()

    def set(self, value):
        self.draw(value)

    def _redraw(self, event=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 10:
            return
        self.delete("all")
        bar_h = self._bar_height
        y0 = (h - bar_h) // 2

        # 轨道
        r = bar_h // 2
        self.create_rounded_rect(0, y0, w, y0 + bar_h, r,
                                 fill=C_TROUGH, outline="")

        # 填充
        fill_w = int(w * self._value / 100)
        if fill_w > 0:
            self.create_rounded_rect(0, y0, fill_w, y0 + bar_h, r,
                                     fill=C_FILL, outline="")

    def create_rounded_rect(self, x1, y1, x2, y2, r, **kwargs):
        points = [
            x1 + r, y1,
            x2 - r, y1,
            x2, y1,
            x2, y1 + r,
            x2, y2 - r,
            x2, y2,
            x2 - r, y2,
            x1 + r, y2,
            x1, y2,
            x1, y2 - r,
            x1, y1 + r,
            x1, y1,
        ]
        return self.create_polygon(points, smooth=True, **kwargs)


class WatermarkRemoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("视频水印清除工具 v1.0")
        screen_h = self.root.winfo_screenheight()
        win_h = min(700, screen_h - 100)
        self.root.geometry(f"900x{win_h}")
        self.root.resizable(True, True)
        self.root.configure(bg=C_BG_DARK)

        self.original_video = None
        self.processed_video = None
        self.is_processing = False

        self._setup_ui()

    def _setup_ui(self):
        # ── 顶部标题栏 ──────────────────────────────────────────
        title_frame = Frame(self.root, bg=C_BG_MED, height=48)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)

        # 底部装饰线 - 渐变感（用两条不同颜色的线）
        deco1 = Frame(title_frame, bg=C_ACCENT, height=2)
        deco1.pack(fill="x", side="bottom")
        deco2 = Frame(title_frame, bg=C_BG_DARK, height=1)
        deco2.pack(fill="x", side="bottom", before=deco1)

        Label(title_frame, text="▶  视频水印清除工具",
              font=FONT_TITLE,
              fg=C_ACCENT, bg=C_BG_MED).pack(pady=6, side="left", padx=20)

        Label(title_frame, text="v1.0",
              font=FONT_MONO,
              fg=C_TEXT_MUTED, bg=C_BG_MED).pack(pady=8, side="right", padx=20)

        # ── 主内容区域 ──────────────────────────────────────────
        main_frame = Frame(self.root, bg=C_BG_DARK)
        main_frame.pack(fill="both", expand=True, padx=16, pady=(10, 6))

        # ── 左右预览卡片 ────────────────────────────────────────
        for side, title_txt, canvas_ref, label_ref, path_var, accent in [
            ("left",  "原视频",   "orig_canvas", "orig_label", "orig_path_var", C_ACCENT),
            ("right", "处理后",   "proc_canvas", "proc_label", "proc_path_var", C_GREEN),
        ]:
            card_bg = C_BG_MED
            frame = Frame(main_frame, bg=card_bg,
                          highlightbackground=C_BORDER, highlightthickness=1)
            frame.pack(side=side, fill="both", expand=True,
                       padx=(0, 6) if side == "left" else (6, 0))

            # 卡片头部
            hdr = Frame(frame, bg=card_bg)
            hdr.pack(fill="x", padx=12, pady=(8, 2))
            Label(hdr, text=f"[ {title_txt} ]", font=FONT_BTN,
                  fg=accent, bg=card_bg).pack(side="left")

            # 预览画布
            canvas = Canvas(frame, bg=C_BG_DARK, highlightthickness=0,
                            highlightbackground=C_BORDER)
            canvas.pack(padx=12, pady=4, expand=True, fill="both")
            setattr(self, canvas_ref, canvas)

            # 状态标签
            placeholder = "拖入视频或点击选择" if "原视频" in title_txt else "等待处理..."
            label = Label(frame, text=placeholder,
                          font=FONT_INFO, fg=C_TEXT_MUTED, bg=card_bg)
            label.pack(pady=2)
            setattr(self, label_ref, label)

            # 路径显示
            var = StringVar(value="未选择文件" if "ORIGINAL" in title_txt else "未生成文件")
            Label(frame, textvariable=var,
                  font=FONT_MONO, fg=C_TEXT_MUTED, bg=card_bg).pack(pady=(0, 6))
            setattr(self, path_var, var)

        # ── 底部控制区 ──────────────────────────────────────────
        control_frame = Frame(self.root, bg=C_BG_MED)
        control_frame.pack(fill="x", side="bottom")

        # 上部分隔线
        sep = Frame(control_frame, bg=C_BORDER, height=1)
        sep.pack(fill="x")

        # 按钮行
        btn_container = Frame(control_frame, bg=C_BG_MED)
        btn_container.pack(expand=True, pady=(8, 4))

        btn_base = {
            "font": FONT_BTN,
            "activeforeground": "#ffffff",
            "width": 12, "height": 1,
            "cursor": "hand2",
            "relief": "flat",
            "bd": 0,
            "highlightthickness": 0,
        }

        self.btn_select = Button(btn_container, text="  📁 选择视频  ",
                                 command=self.select_video,
                                 fg=C_TEXT,
                                 bg=C_BG_LIGHT, activebackground=C_BORDER,
                                 **btn_base)
        self.btn_select.pack(side="left", padx=5)

        self.btn_process = Button(btn_container, text="  ⚡ 开始处理  ",
                                  command=lambda: threading.Thread(target=self.start_processing, daemon=True).start(),
                                  bg="#3d59a1", activebackground=C_ACCENT,
                                  fg="#ffffff",
                                  **btn_base)
        self.btn_process.pack(side="left", padx=5)
        self.btn_process.config(state="disabled")

        self.btn_open = Button(btn_container, text="  📂 输出目录  ",
                               command=self.open_output_folder,
                               fg=C_TEXT,
                               bg=C_BG_LIGHT, activebackground=C_BORDER,
                               **btn_base)
        self.btn_open.pack(side="left", padx=5)

        # ── 进度 + 缩放 行 ──────────────────────────────────────
        bottom_row = Frame(control_frame, bg=C_BG_MED)
        bottom_row.pack(fill="x", padx=16, pady=(4, 8))

        # 左侧：进度标签
        self.progress_label = Label(bottom_row, text="○ 就绪",
                                    font=FONT_INFO,
                                    fg=C_TEXT_MUTED, bg=C_BG_MED)
        self.progress_label.pack(side="left")

        # 中间：进度条
        self.progress_bar = ModernProgressBar(bottom_row, width=280, height=22)
        self.progress_bar.pack(side="left", padx=12, fill="x", expand=True)

        # 右侧：缩放
        scale_frame = Frame(bottom_row, bg=C_BG_MED)
        scale_frame.pack(side="right")

        Label(scale_frame, text="缩放:", font=FONT_INFO,
              fg=C_TEXT_MUTED, bg=C_BG_MED).pack(side="left", padx=2)

        self.scale_var = StringVar(value="1.20")
        scale_entry = Entry(scale_frame, textvariable=self.scale_var,
                            font=FONT_MONO, width=6,
                            bg=C_BG_DARK, fg=C_ACCENT,
                            insertbackground=C_ACCENT,
                            relief="flat", bd=0,
                            highlightthickness=1,
                            highlightbackground=C_BORDER,
                            highlightcolor=C_ACCENT)
        scale_entry.pack(side="left", padx=2)

        # 绑定拖放
        self.root.drop_target_register('FILES')
        self.root.dnd_bind('<<Drop>>', self.on_drop)

    def on_drop(self, event):
        files = self.root.tk.splitlist(event.data)
        if files:
            self.load_video(files[0])

    def select_video(self):
        filepath = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[
                ("视频文件", "*.mp4 *.mov *.avi *.mkv"),
                ("所有文件", "*.*")
            ]
        )
        if filepath:
            self.load_video(filepath)

    def load_video(self, filepath):
        self.original_video = filepath
        self.orig_path_var.set(os.path.basename(filepath))
        self.btn_process.config(state="normal")
        self.progress_label.config(text="📥 已加载视频")
        try:
            self._extract_preview(filepath, self.orig_canvas, self.orig_label)
        except Exception:
            pass

    def _extract_preview(self, video_path, canvas, label):
        try:
            result = subprocess.run(
                [_FFMPEG_PATH, "-i", video_path, "-ss", "00:00:01", "-vframes", "1", "-f", "image2pipe", "-vcodec", "mjpeg", "-y", "-"],
                capture_output=True, creationflags=_HIDE_WINDOW
            )
            if result.returncode != 0:
                label.config(text=f"❌ 预览失败: ffmpeg返回{result.returncode}")
                return
            if len(result.stdout) == 0:
                label.config(text="❌ 预览失败: 无输出")
                return
            img = Image.open(io.BytesIO(result.stdout))

            cw = canvas.winfo_width()
            ch = canvas.winfo_height()
            max_w = cw if cw > 100 else 350
            max_h = ch if ch > 100 else 300
            ratio = min(max_w / img.width, max_h / img.height)
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img = img.resize(new_size, Image.LANCZOS)

            photo = ImageTk.PhotoImage(img)
            canvas.delete("all")
            canvas.create_image(cw // 2, ch // 2, image=photo, anchor="center")
            canvas.image = photo
            label.config(text="👀 预览中...")
        except Exception as e:
            label.config(text=f"❌ 无法预览: {e}")

    def start_processing(self):
        if not self.original_video:
            messagebox.showwarning("提示", "请先选择一个视频文件！")
            return
        if self.is_processing:
            messagebox.showwarning("提示", "正在处理中，请稍候...")
            return
        self.is_processing = True
        self.btn_process.config(state="disabled", text="  ⏳ 处理中...  ")
        try:
            self._process_video()
        finally:
            self.is_processing = False
            self.root.after(0, lambda: self.btn_process.config(state="normal", text="  ⚡ 开始处理  "))

    def _process_video(self):
        try:
            scale_factor = float(self.scale_var.get())
            if scale_factor < 1.05:
                scale_factor = 1.05

            self._update_progress("🔍 正在分析视频信息...", 10)

            info = self._get_video_info(self.original_video)
            if not info:
                self._update_progress("❌ 无法获取视频信息", 0)
                self.root.after(0, lambda: messagebox.showerror("错误", "无法读取视频信息"))
                return

            w = info['width']
            h = info['height']
            self._update_progress(f"📱 视频: {w}x{h}", 20)

            new_w = int(w * scale_factor)
            new_h = int(h * scale_factor)
            crop_x = (new_w - w) // 2
            crop_y = (new_h - h) // 2

            base_name = os.path.splitext(self.original_video)[0]
            output_path = f"{base_name}_clean.mp4"

            self._update_progress("⚙ 正在处理视频...", 40)

            cmd = [
                "ffmpeg", "-i", self.original_video,
                "-vf", f"scale={new_w}:{new_h}:flags=lanczos,crop={w}:{h}:{crop_x}:{crop_y}",
                "-c:v", "libx264",
                "-preset", "fast",
                "-crf", "18",
                "-pix_fmt", "yuv420p",
                "-c:a", "copy",
                "-y", output_path
            ]

            result = subprocess.run(cmd, capture_output=True, text=False, creationflags=_HIDE_WINDOW)
            stderr = result.stderr.decode('utf-8', errors='replace')
            stdout = result.stdout.decode('utf-8', errors='replace')

            if result.returncode != 0:
                self._update_progress("❌ 处理失败", 0)
                self.root.after(0, lambda err=stderr[-200:]: messagebox.showerror("错误", f"处理失败:\n{err}"))
                return

            self._update_progress("✅ 处理完成！", 100)

            self.processed_video = output_path
            self.proc_path_var.set(os.path.basename(output_path))

            try:
                self._extract_preview(output_path, self.proc_canvas, self.proc_label)
            except Exception:
                pass

            self.proc_label.config(text="✅ 处理完成")

            self.root.after(0, lambda: messagebox.showinfo("完成",
                f"水印已清除！\n\n输出文件: {output_path}\n大小: {os.path.getsize(output_path)/1024/1024:.1f} MB"))

        except Exception as e:
            err_msg = str(e)
            self._update_progress(f"❌ 错误: {err_msg}", 0)
            self.root.after(0, lambda m=err_msg: messagebox.showerror("错误", m))

    def _get_video_info(self, video_path):
        try:
            result = subprocess.run(
                [_FFMPEG_PATH.replace("ffmpeg", "ffprobe"), "-v", "quiet", "-print_format", "json", "-show_streams", video_path],
                capture_output=True, text=False, creationflags=_HIDE_WINDOW
            )
            info = json.loads(result.stdout.decode('utf-8', errors='replace'))
            stream = info['streams'][0]

            fps_str = stream.get('r_frame_rate', '24/1')
            fps_parts = fps_str.split('/')
            fps = int(fps_parts[0]) / int(fps_parts[1]) if len(fps_parts) == 2 else 24.0

            return {
                'width': stream['width'],
                'height': stream['height'],
                'fps': fps,
                'duration': float(stream.get('duration', 0))
            }
        except Exception:
            return None

    def _update_progress(self, message, value):
        self.progress_label.config(text=message)
        self.progress_bar.set(value)
        self.root.update_idletasks()

    def open_output_folder(self):
        # 优先打开原视频所在目录（处理后视频也在同一目录）
        video_path = self.original_video or self.processed_video
        if video_path and os.path.exists(os.path.dirname(video_path)):
            folder = os.path.dirname(video_path)
        else:
            folder = os.path.dirname(os.path.abspath(__file__))
        os.startfile(folder)


# ====== 主入口 ======
def main():
    root = tkinterdnd2.Tk()
    root.title("UnWatermark 视频水印清除工具")
    root.geometry("900x700")
    root.minsize(800, 600)
    root.configure(bg=C_BG_DARK)
    
    # 居中
    root.update_idletasks()
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = (sw - 900) // 2
    y = (sh - 700) // 2
    root.geometry(f"900x700+{x}+{y}")
    
    app = WatermarkRemoverApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
