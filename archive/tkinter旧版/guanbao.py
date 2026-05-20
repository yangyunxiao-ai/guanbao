#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
馆宝 (GuanBao) - 大同市档案馆桌面精灵
A HermesPet-style pixel sprite desktop companion.
3 forms: 馆宝·档(档案管理员熊) / 馆宝·佛(云冈大佛) / 馆宝·悬(悬空寺)
"""

import tkinter as tk
import threading
import random
import time
import sys
import os

# ──────────────────────────── CONFIG ────────────────────────────
PIXEL_SIZE = 12
SPRITE_W = 32
SPRITE_H = 32
WIN_W = SPRITE_W * PIXEL_SIZE  # 384
WIN_H = SPRITE_H * PIXEL_SIZE  # 384
FPS = 8
MOVE_INTERVAL = 3.0  # seconds between moves
BLINK_INTERVAL = 4.0  # seconds between blinks
BLINK_DURATION = 0.15  # seconds eyes closed

# ──────────────────────────── QUOTES ────────────────────────────
QUOTES = {
    "guan": [
        "📜 《档案法》第七条：\n机关、团体、企业事业单位\n和其他组织的档案机构，\n应当建立档案工作责任制。",
        "📦 依法治档，\n守护历史记忆！",
        "🏛️ 大同市档案馆——\n存史·资政·育人",
        "📋 归档范围要明确，\n保管期限要规范。",
        "🔍 档案是历史的原始记录，\n是不可再生的文化资源。",
    ],
    "buddha": [
        "🪷 云冈石窟——\n世界文化遗产，\n北魏皇家石窟艺术的瑰宝。",
        "🙏 昙曜五窟，\n大佛庄严，\n千年微笑照古今。",
        "🏔️ 山堂水殿，\n烟寺相望——\n郦道元笔下的云冈奇观。",
        "🕊️ 云冈石窟开凿于\n公元460年，\n现存主要洞窟45个。",
        "✨ 第20窟露天大佛，\n云冈的标志，\n世界美术史上的奇迹。",
    ],
    "xuankong": [
        "⛰️ 悬空寺——\n建于北魏太和十五年，\n距今1500余年。",
        "🏯 悬空寺三教合一：\n佛、道、儒共处一堂。",
        "🌉 上延霄客，下绝嚣浮——\n悬空寺，\n天下巨观也。",
        "🗿 悬空寺距地面约50米，\n以榫卯结构嵌入悬崖，\n巧夺天工。",
        "🪨 悬空寺为全国重点\n文物保护单位，\n2010年入选《时代周刊》\n世界十大奇险建筑。",
    ],
}

# ──────────────────────────── SPRITES ────────────────────────────

# Color map: letter → "#RRGGBB" or None (transparent)
def build_color_map(form):
    """Return {char: color_hex} for the given form."""
    if form == "guan":
        return {
            ".": None,        # transparent
            "B": "#4a3728",   # dark brown (body)
            "b": "#6b4c3a",   # medium brown
            "L": "#8b6914",   # light brown (ears/snout)
            "S": "#d4a574",   # skin (face)
            "W": "#ffffff",   # white (eyes)
            "K": "#1a1a2e",   # black (pupils, nose)
            "R": "#c0392b",   # red (archive stamp)
            "F": "#2980b9",   # blue (folder)
            "G": "#7f8c8d",   # gray (collar)
        }
    elif form == "buddha":
        return {
            ".": None,
            "H": "#6b5b4f",   # dark stone (hair)
            "P": "#8b7b6f",   # stone gray (hair)
            "L": "#d4c4a8",   # light stone (face - Yungang土黄)
            "W": "#f5e6d2",   # cream white (face)
            "b": "#a08060",   # mid brown (shadow)
            "h": "#c4a574",   # bronze (ear)
            "s": "#b4a484",   # skin shadow
            "S": "#e8d8b8",   # light skin
            "G": "#8b6914",   # gold-brown (胸饰)
            "K": "#2c1810",   # dark (眉眼)
        }
    elif form == "xuankong":
        return {
            ".": None,
            "R": "#8b2500",   # red (pillars)
            "r": "#a0522d",   # dark red
            "G": "#808080",   # gray (cliff)
            "g": "#696969",   # dark gray (cliff shadow)
            "W": "#f0e6d3",   # cream (wall)
            "w": "#d4c4a8",   # tan (wood)
            "K": "#2c2c2c",   # dark (windows/doors)
            "b": "#4169e1",   # blue (sky tiles)
            "Y": "#cd853f",   # yellow-brown (roof tiles)
        }
    return {}


def load_sprite(form):
    """Return 32x32 2D list of characters for the given form."""
    if form == "guan":
        return [
            list(r) for r in [
                "................................",
                "............BBBBBBBB............",
                "..........BBBBBBBBBBBB..........",
                "........BBbbbbbbbbbbBB..........",
                ".......BbbbbbbbbbbbbbB..........",
                ".......BbbSSSSSSSSbbB...........",
                "......BbbSSSSSSSSSSbbB..........",
                "......BbbSSWKKWSSSSbbB..........",
                "......BbbSSWKKWSSSSbbB..........",
                "......BbbSSSSKKSSSSbbB..........",
                "......BbbSSSSSSSSSSbbB..........",
                ".......BbbSSSSSSSSbbB...........",
                ".......BbbSSSSSSSSbbB...........",
                ".......BBbbbbbbbbbbBB.....FFFF..",
                ".......BBBBBbbbbBBBBB.....FFFF..",
                ".......BBBBBBBBBBBBBB....FFFFFF..",
                ".......BBBBBBBBBBBBBB...FFFFFFF..",
                "......BBBBBBBBBBBBBBBB.FRFFFFRF..",
                "......BBBBBBBBBBBBBBBB.FRFFFFRF..",
                "......BBBBBBBBBBBBBBBB.FFFFFFF...",
                "......BBBBBBGGGGBBBBBB..FFFFF....",
                "......BBBBBGGGGGBBBBB............",
                "......BBBBBGGGGGBBBBB............",
                "......BBBBBGGGGGBBBBB............",
                ".......BBLBLBLBLBBBL.............",
                ".......BBBBB..BBBBB..............",
                ".......BBBBB..BBBBB..............",
                ".......BBBBB..BBBBB..............",
                ".......BBBBB..BBBBB..............",
                ".......BBBBB..BBBBB..............",
                "........BBBB..BBBB...............",
                "................................",
            ]
        ]
    elif form == "buddha":
        return [
            list(r) for r in [
                "................................",
                "................................",
                "................................",
                "..............pppp..............",
                "............ppPPPPPPpp..........",
                "..........ppPPPPPPPPPPpp........",
                ".........ppPPPLLLLLLLLLPp........",
                "........ppPPLLLLLLLLLLLLPp......",
                ".......ppPPLLLLLLLLLLLLLLLpp....",
                ".......pPWWWWbbbWWWWWWWWLLp......",
                ".......pPWWWhbbhbbhWWWWwLLp......",
                ".......pPWWWWWWWWWWWWWWWWLp......",
                ".......pPWWWWWWsWWWWWWWWLp......",
                ".......pPLLLLLLLLLLLLLLLLLp......",
                ".......pPLLSSSSSSSSSSLLLLp......",
                "........pLLLSSSSSSSSSSLLLLp......",
                "........pLGGGGGGGGGGGGGGGLp......",
                "........pLGGGGGGGGGGGGGGGLp......",
                "........pLGGGGGGGGGGGGGGGLp......",
                "........pLGGGGGGGGGGGGGGGLp......",
                "........pLGGGGGGGGGGGGGGGLp......",
                ".........pLGGGGGGGGGGGGGLp........",
                ".........pLLLLGGGGGGGLLLLp........",
                "..........pLLLLLLLLLLLLLp..........",
                "...........pLLLLLLLLLLLp...........",
                "...........pLLLLLLLLLLLp...........",
                "...........pLLLLLLLLLLLp...........",
                "............pLLLLLLLLLLp............",
                "............pLLLLLLLLLLp............",
                "................................",
                "................................",
            ]
        ]
    elif form == "xuankong":
        return [
            list(r) for r in [
                "................................",
                "................................",
                "............gggggg..............",
                "..........gggggggggg............",
                ".........gggggggggggg...........",
                "........gggggggggggggg..........",
                ".......gGGGGggggggGGGGg.........",
                "......gGGGGGGGggGGGGGGGGg.......",
                "......gGYYYYYYYYYYYYYYGGg.......",
                ".....GGYYYYYYYYYYYYYYYYGGg......",
                ".....GGYYwwwwwwwwwwwwYYGG......",
                ".....GGYYwKKKKKKKKwYYGG.......",
                ".....GGYYwKKKKKKKKwYYGG.......",
                ".....GGYYwKKKKKKKKwYYGG.......",
                "......GGYwwwwwwwwwwwYGG........",
                "......GGYYYYYYYYYYYYYGG........",
                ".......gGGGGGGGGGGGGGg.........",
                "........RRRRR..RRRRR...........",
                "........RRRRR..RRRRR...........",
                "........RRRRR..RRRRR...........",
                "........RRRRR..RRRRR...........",
                "........RRRRR..RRRRR...........",
                "........RRRRR..RRRRR...........",
                "........RRRRR..RRRRR...........",
                "........RRRRR..RRRRR...........",
                "........rrrrr..rrrrr...........",
                "........rrrrr..rrrrr...........",
                "........rrrrr..rrrrr...........",
                "........rrrrr..rrrrr...........",
                "................................",
                "................................",
                "................................",
            ]
        ]
    return []


# Also provide a 2nd frame for blinking (eyes closed)
def load_sprite_blink(form):
    """Same sprite but with eyes closed (-- lines instead of eyes)."""
    sprite = load_sprite(form)
    if form == "guan":
        # Replace eye rows (7,8,9) — rows with eyes
        sprite[7] = list("......BbbSSS----SSSSbbB..........")
        sprite[8] = list("......BbbSSS----SSSSbbB..........")
        sprite[9] = list("......BbbSSSSKKSSSSbbB..........")
    elif form == "buddha":
        sprite = load_sprite("buddha")
        # Blink: rows 9-10 eyes close
        if len(sprite) > 10:
            sprite[9] = list(".......pPWWWWbbbWWWWWWWwLLp......")
            sprite[10] = list(".......pPWWWWbbbWWWWWWWwLLp......")
        return sprite
    elif form == "xuankong":
        # Xuankong doesn't have eyes, but add windows-on/off effect
        sprite[12] = list("...GGYYwwwwwwwwwwYYGG.......")
        sprite[13] = list("...GGYYw........wYYGG.......")
        sprite[14] = list("...GGYYw........wYYGG.......")
    return sprite


# ──────────────────────────── WINDOW ────────────────────────────
class GuanBao:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("馆宝")
        self.current_form = "guan"
        self.blinking = False
        self.running = True
        self.bubble_window = None

        # Position on screen
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.x = random.randint(100, screen_w - WIN_W - 100)
        self.y = random.randint(100, screen_h - WIN_H - 100)
        self.target_x = self.x
        self.target_y = self.y
        self.move_speed = 2

        # Configure main window
        self.root.geometry(f"{WIN_W}x{WIN_H}+{self.x}+{self.y}")
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", "white")
        self.root.configure(bg="white")

        # Canvas
        self.canvas = tk.Canvas(
            self.root, width=WIN_W, height=WIN_H,
            bg="white", highlightthickness=0
        )
        self.canvas.pack()

        # Bindings
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_right_click)

        # Menu
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="📋 馆宝·档 (档案管理员)", command=lambda: self.switch_form("guan"))
        self.menu.add_command(label="🪷 馆宝·佛 (云冈大佛)", command=lambda: self.switch_form("buddha"))
        self.menu.add_command(label="🏯 馆宝·悬 (悬空寺)", command=lambda: self.switch_form("xuankong"))
        self.menu.add_separator()
        self.menu.add_command(label="💬 说句话", command=self.show_random_quote)
        self.menu.add_separator()
        self.menu.add_command(label="❌ 退出", command=self.quit)

        # Draw initial sprite
        self.draw_sprite(load_sprite(self.current_form))

        # Start threads
        self.move_thread = threading.Thread(target=self.move_loop, daemon=True)
        self.animator_thread = threading.Thread(target=self.animator_loop, daemon=True)
        self.move_thread.start()
        self.animator_thread.start()

        # Periodic movement target
        self.root.after(500, self.pick_new_target)
        # Periodic quote
        self.root.after(30000, self.auto_quote)

        # Handle close
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

    # ────────── DRAWING ──────────
    def draw_sprite(self, sprite):
        """Draw the 32x32 sprite on canvas using ovals."""
        self.canvas.delete("sprite")
        cm = build_color_map(self.current_form)
        for row in range(SPRITE_H):
            for col in range(SPRITE_W):
                ch = sprite[row][col]
                color = cm.get(ch)
                if color is None:
                    continue  # transparent (stay white, which is masked)
                x1 = col * PIXEL_SIZE
                y1 = row * PIXEL_SIZE
                x2 = x1 + PIXEL_SIZE
                y2 = y1 + PIXEL_SIZE
                self.canvas.create_oval(
                    x1, y1, x2, y2,
                    fill=color, outline=color,
                    tags="sprite"
                )

    # ────────── FORM SWITCH ──────────
    def switch_form(self, form):
        """Switch to a different form."""
        if form == self.current_form:
            return
        self.current_form = form
        self.blinking = False
        self.draw_sprite(load_sprite(form))
        self.show_form_name_bubble()

    def show_form_name_bubble(self):
        """Show form name in bubble briefly."""
        names = {
            "guan": "📋 馆宝·档\n档案管理员前来报到！",
            "buddha": "🪷 馆宝·佛\n云冈大佛，法相庄严。",
            "xuankong": "🏯 馆宝·悬\n悬空寺，天下巨观！",
        }
        self.show_bubble(names.get(self.current_form, ""), duration=2000)

    # ────────── MOVEMENT ──────────
    def pick_new_target(self):
        """Choose a random new position to float toward."""
        if not self.running:
            return
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        margin = 50
        self.target_x = random.randint(margin, screen_w - WIN_W - margin)
        self.target_y = random.randint(margin, screen_h - WIN_H - margin)
        self.root.after(int(MOVE_INTERVAL * 1000), self.pick_new_target)

    def move_loop(self):
        """Smoothly move the window toward target position."""
        while self.running:
            dx = self.target_x - self.x
            dy = self.target_y - self.y
            dist = (dx**2 + dy**2) ** 0.5
            if dist < 5:
                time.sleep(0.05)
                continue
            step_x = dx / dist * min(self.move_speed, dist)
            step_y = dy / dist * min(self.move_speed, dist)
            self.x += int(step_x)
            self.y += int(step_y)
            try:
                self.root.geometry(f"+{self.x}+{self.y}")
            except Exception:
                pass
            time.sleep(0.03)

    def on_drag(self, event):
        """Drag the window with mouse."""
        self.x = self.root.winfo_x() + event.x - WIN_W // 2
        self.y = self.root.winfo_y() + event.y - WIN_H // 2
        self.root.geometry(f"+{self.x}+{self.y}")

    def on_release(self, event):
        """After drag, reset target to current position."""
        self.target_x = self.x
        self.target_y = self.y

    # ────────── ANIMATION (BLINK) ──────────
    def animator_loop(self):
        """Handle blinking animation."""
        while self.running:
            time.sleep(BLINK_INTERVAL)
            if not self.running:
                break
            # Blink: draw closed eyes, wait, draw open eyes
            try:
                self.root.after(0, self._draw_blink_frame)
                time.sleep(BLINK_DURATION)
                if not self.running:
                    break
                self.root.after(0, self._draw_normal_frame)
            except Exception:
                pass

    def _draw_blink_frame(self):
        self.blinking = True
        self.draw_sprite(load_sprite_blink(self.current_form))

    def _draw_normal_frame(self):
        self.blinking = False
        self.draw_sprite(load_sprite(self.current_form))

    # ────────── QUOTES & BUBBLES ──────────
    def on_click(self, event):
        """Left click: show a random quote."""
        self.show_random_quote()

    def on_right_click(self, event):
        """Right click: show context menu."""
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def show_random_quote(self):
        """Show a random quote in a speech bubble."""
        qlist = QUOTES.get(self.current_form, QUOTES["guan"])
        quote = random.choice(qlist)
        self.show_bubble(quote, duration=5000)

    def show_bubble(self, text, duration=4000):
        """Show a speech bubble near the character."""
        if self.bubble_window:
            try:
                self.bubble_window.destroy()
            except Exception:
                pass
            self.bubble_window = None

        bubble = tk.Toplevel(self.root)
        bubble.overrideredirect(True)
        bubble.wm_attributes("-topmost", True)
        bubble.configure(bg="#fffde7")

        # Position above the character
        bx = self.x + WIN_W // 2 - 120
        by = max(10, self.y - 120)
        bubble.geometry(f"240x100+{bx}+{by}")

        # Rounded look via border
        frame = tk.Frame(bubble, bg="#fffde7", highlightbackground="#d4a574",
                         highlightthickness=2, bd=0)
        frame.pack(fill="both", expand=True, padx=2, pady=2)

        label = tk.Label(
            frame, text=text, bg="#fffde7", fg="#4a3728",
            font=("Microsoft YaHei", 9), justify="left",
            wraplength=220
        )
        label.pack(padx=8, pady=8)

        self.bubble_window = bubble

        # Auto-dismiss
        bubble.after(duration, lambda: self._dismiss_bubble(bubble))

    def _dismiss_bubble(self, bubble):
        try:
            bubble.destroy()
        except Exception:
            pass
        if self.bubble_window == bubble:
            self.bubble_window = None

    def auto_quote(self):
        """Occasionally say something on its own."""
        if not self.running:
            return
        if random.random() < 0.3:
            self.show_random_quote()
        self.root.after(random.randint(20000, 60000), self.auto_quote)

    # ────────── LIFECYCLE ──────────
    def run(self):
        """Start the main loop."""
        self.root.mainloop()

    def quit(self):
        """Clean up and exit."""
        self.running = False
        try:
            if self.bubble_window:
                self.bubble_window.destroy()
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass
        sys.exit(0)


# ──────────────────────────── MAIN ────────────────────────────
if __name__ == "__main__":
    app = GuanBao()
    app.run()
