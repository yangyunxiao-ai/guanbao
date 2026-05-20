#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
大同市档案馆桌面伴侣"馆宝" v1.0
参考 HermesPet 小熊风格

设计：16x16像素精灵帧，古籍棕+大同蓝配色
特色：档案馆主题，档案员帽+眼镜+档案徽章

运行方式：
  python desk_guan.py
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

import tkinter as tk
from tkinter import font as tkfont
import random
import threading
import time
import os

from daguan_sprites import SPRITES, COLORS

# ============================================================
# 精灵渲染器
# ============================================================
class SpriteRenderer:
    def __init__(self, sprite_data, colors):
        self.sprite_data = sprite_data
        self.colors = colors

    def draw(self, canvas, x, y, scale=3):
        """在canvas上绘制精灵帧"""
        for row_idx, row in enumerate(self.sprite_data):
            for col_idx, char in enumerate(row):
                if char == '.' or char == ' ':
                    continue
                color = self.colors.get(char, '#FF0000')  # 未知字符红色警告
                px = x + col_idx * scale
                py = y + row_idx * scale
                canvas.create_rectangle(
                    px, py, px + scale, py + scale,
                    fill=color, outline=""
                )

# ============================================================
# 气泡消息系统
# ============================================================
class BubbleCanvas:
    def __init__(self, parent):
        self.canvas = tk.Canvas(parent, bg='white', bd=0, highlightthickness=0,
                                width=200, height=80)
        self.bubble_text = ""
        self.visible = False

    def show(self, text):
        self.bubble_text = text
        self.visible = True
        self.canvas.delete("all")
        # 气泡背景
        self.canvas.create_oval(5, 5, 195, 75, fill='#FFF8DC', outline='#DAA520', width=2)
        # 气泡指针
        self.canvas.create_polygon([90, 75, 100, 75, 100, 85], fill='#FFF8DC', outline='#DAA520')
        # 文字
        lines = []
        words = text.split()
        current = ""
        for w in words:
            test = (current + " " + w).strip()
            if len(test) <= 18:
                current = test
            else:
                if current:
                    lines.append(current)
                current = w
        if current:
            lines.append(current)
        if len(lines) > 3:
            lines = lines[:3]
        for i, line in enumerate(lines):
            y = 22 + i * 20
            self.canvas.create_text(100, y, text=line, font=('Microsoft YaHei', 10),
                                    fill='#5C3A1E', anchor='center')

    def hide(self):
        self.visible = False
        self.canvas.delete("all")

# ============================================================
# 档案馆知识库
# ============================================================
ARCHIVE_QUOTES = [
    "档案是历史的见证者 📜",
    "爱护档案，人人有责 🏛️",
    "大同：北魏古都，档案名城 🏯",
    "云冈石窟，世界文化遗产 🗿",
    "悬空寺，千年古建奇迹 🌟",
    "诚实守信，记录真实 📖",
    "档案工作，功在当代，利在千秋 ✨",
    "以史为鉴，面向未来 📚",
    "守护历史，传承文明 🕰️",
    "认真归档，有据可查 📋",
    "大同市档案馆，服务民生 📂",
    "卷宗整理，井井有条 🗂️",
]

TIME_GREETINGS = [
    "馆宝向您问好！😊",
    "新的一天，档案人生！🌞",
    "工作愉快，身体健康！💪",
    "记得喝水休息哦~ ☕",
]

BIRTHDAY_WISHES = [
    "祝您生日快乐！🎂",
    "档案馆为您庆祝！🎉",
    "幸福安康，岁月静好！🌸",
]

# ============================================================
# 馆宝主类
# ============================================================
class GuanBao:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("馆宝 - 大同市档案馆桌面伴侣")
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)

        # 窗口大小（16x16像素精灵 * 3倍 + 气泡高度）
        self.scale = 3
        self.sprite_size = 29 * self.scale
        self.bubble_h = 100
        self.win_w = 220
        self.win_h = self.sprite_size + self.bubble_h + 20

        self.root.geometry(f"{self.win_w}x{self.win_h}+100+100")

        # 半透明背景框架
        self.frame = tk.Frame(self.root, bg='#F5F5F5', cursor='fleur')
        self.frame.pack(fill='both', expand=True)

        # 气泡画布
        self.bubble = BubbleCanvas(self.frame)
        self.bubble.canvas.place(x=10, y=5, width=200, height=self.bubble_h)

        # 精灵画布
        self.sprite_canvas = tk.Canvas(
            self.frame, bg='#F5F5F5', bd=0, highlightthickness=0,
            width=self.win_w, height=self.sprite_size + 10
        )
        self.sprite_canvas.place(x=0, y=self.bubble_h, width=self.win_w, height=self.sprite_size + 10)

        # 当前帧
        self.current_sprite = 'idle'
        self.frame_index = 0
        self.color_key = 'white'

        # 动画控制
        self.anim_lock = threading.Lock()
        self.current_animation = None
        self.anim_frames = []
        self.anim_index = 0

        # 拖拽
        self.drag_data = {"x": 0, "y": 0}
        self.frame.bind("<Button-1>", self.on_drag_start)
        self.frame.bind("<B1-Motion>", self.on_drag_motion)
        self.sprite_canvas.bind("<Button-1>", self.on_drag_start)
        self.sprite_canvas.bind("<B1-Motion>", self.on_drag_motion)

        # 事件绑定
        self.root.bind("<Button-3>", self.on_right_click)
        self.root.bind("<Double-Button-1>", self.on_double_click)

        # 时间
        self.last_bubble_time = time.time()
        self.bubble_duration = 8

        # 启动动画
        self.schedule_animation('idle')
        self.show_bubble(random.choice(TIME_GREETINGS))

        # 定时任务
        self.check_timer()

        self.root.mainloop()

    def draw_sprite(self):
        """绘制当前精灵帧"""
        self.sprite_canvas.delete('all')
        sprite_data = SPRITES[self.current_sprite]
        renderer = SpriteRenderer(sprite_data, COLORS)
        x = (self.win_w - 16 * self.scale) // 2
        y = 5
        renderer.draw(self.sprite_canvas, x, y, self.scale)

    def schedule_animation(self, name):
        """播放动画序列"""
        if name not in ['idle', 'happy', 'wave', 'think', 'sleep']:
            name = 'idle'
        self.current_animation = name
        self.anim_frames = ['idle'] * 10  # 默认静止
        if name == 'idle':
            self.anim_frames = ['idle'] * 20 + ['blink'] + ['idle'] * 10
        elif name == 'happy':
            self.anim_frames = ['happy'] * 8 + ['idle'] * 15
        elif name == 'wave':
            self.anim_frames = ['wave'] * 5 + ['idle'] * 20
        elif name == 'think':
            self.anim_frames = ['think'] * 8 + ['idle'] * 15
        elif name == 'sleep':
            self.anim_frames = ['sleep'] * 30 + ['idle'] * 5
        self.anim_index = 0

    def next_frame(self):
        """动画帧更新"""
        with self.anim_lock:
            if self.anim_frames:
                self.current_sprite = self.anim_frames[self.anim_index]
                self.anim_index = (self.anim_index + 1) % len(self.anim_frames)
        self.draw_sprite()

    def show_bubble(self, text):
        """显示气泡消息"""
        self.bubble.show(text)
        self.last_bubble_time = time.time()

    def check_timer(self):
        """定时检查"""
        now = time.time()
        # 气泡超时自动切换
        if self.bubble.visible and (now - self.last_bubble_time) > self.bubble_duration:
            self.bubble.hide()
            # 随机显示档案知识
            if random.random() < 0.3:
                self.after_ms(3000, lambda: self.show_bubble(random.choice(ARCHIVE_QUOTES)))
        # 定时动画
        if not self.bubble.visible and random.random() < 0.02:
            anims = ['happy', 'wave', 'think']
            self.schedule_animation(random.choice(anims))
        # 每3秒一帧
        self.after_ms(3000, self.check_timer)

    def after_ms(self, ms, func):
        """延时执行"""
        self.root.after(ms, func)

    def on_drag_start(self, event):
        self.drag_data["x"] = event.x
        self.drag_data["y"] = event.y

    def on_drag_motion(self, event):
        delta_x = event.x - self.drag_data["x"]
        delta_y = event.y - self.drag_data["y"]
        x = self.root.winfo_x() + delta_x
        y = self.root.winfo_y() + delta_y
        self.root.geometry(f"+{x}+{y}")

    def on_right_click(self, event):
        """右键退出"""
        self.root.destroy()

    def on_double_click(self, event):
        """双击显示档案知识"""
        self.show_bubble(random.choice(ARCHIVE_QUOTES))

# ============================================================
# 启动
# ============================================================
if __name__ == "__main__":
    GuanBao()
