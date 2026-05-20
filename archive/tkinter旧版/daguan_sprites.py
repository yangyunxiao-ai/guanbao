"""
大同市档案馆桌面伴侣"馆宝"像素精灵帧生成器
参考 HermesPet 小熊设计风格
配色：古籍棕 + 大同蓝 + 米白
"""

# ============================================================
# 像素颜色定义
# ============================================================
COLORS = {
    'white':      '#FFF8E7',   # 米白（脸、身体主色）
    'brown':      '#8B5A2B',   # 古籍棕（头发、帽子）
    'brown_dark': '#5C3A1E',   # 深棕（帽子阴影）
    'blue':       '#4A90D9',   # 大同蓝（档案馆主题色）
    'blue_dark':  '#2C5F8A',   # 深蓝（帽子装饰）
    'skin':       '#FFDAB9',   # 肤色（耳朵内）
    'black':      '#2D2D2D',   # 黑色（眼睛）
    'nose':       '#4A3728',   # 鼻子（深棕）
    'blush':      '#FFB6C1',   # 腮红（粉色）
    'gold':       '#DAA520',   # 金色（徽章）
    'transparent': None,        # 透明
}

# 16x16精灵帧（字符串图，.为透明）
# 馆宝设计：小熊脸 + 档案员帽 + 眼镜 + 腮红 + 微笑

GUANBAO_IDLE = [
    #   0         1
    #   0123456789012345
    "................",   # 0
    "...bb.......bb...",   # 1  帽子顶角
    "..bbb.....bbb..",   # 2
    "..bb.......bb..",   # 3
    ".bbbbbbbbbbbbb.",   # 4  帽檐
    ".bbbbbbbbbbbbb.",   # 5
    ".bbbbbbbbbbbbb.",   # 6  帽子主体
    "..bbbSSSSbbb..",   # 7  眼镜腿 + 帽檐
    "..bSSSSSSSSb..",   # 8  眼镜框
    ".WSSbb..bbSSW.",   # 9  眼镜+眼+鼻子
    ".WSSbb..bbSSW.",   # 10 眼镜+眼
    "..bSS....SSb..",   # 11 眼镜下
    "...bR....Rb...",   # 12 腮红
    "...bb....bb...",   # 13 嘴
    "....W....W....",   # 14
    "....WW..WW....",   # 15 微笑
    ".WWWW....WWWW.",   # 16
    ".WWWW....WWWW.",   # 17
    "WWWWW....WWWWW",   # 18 肩膀
    "WWWWW....WWWWW",   # 19
    "WWWWW....WWWWW",   # 20  白胸
    "WWWWW....WWWWW",   # 21
    ".WWWW....WWWW.",   # 22
    ".WWWW.GG.WWWW.",   # 23  档案徽章
    ".WWWW....WWWW.",   # 24
    ".WWWW....WWWW.",   # 25
    "..WW....WW....",   # 26
    "..WW....WW....",   # 27  脚
    "................",   # 28
]

GUANBAO_BLINK = [
    "................",
    "...bb.......bb...",
    "..bbb.....bbb..",
    "..bb.......bb..",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    "..bbbSSSSbbb..",
    "..bSSSSSSSSb..",
    ".WSSWWWWWWWSSW.",   # 闭眼（横线）
    ".WSSWWWWWWWSSW.",
    "..bSS....SSb..",
    "...bR....Rb...",
    "...bb....bb...",
    "....W....W....",
    "....WW..WW....",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    ".WWWW....WWWW.",
    ".WWWW.GG.WWWW.",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "..WW....WW....",
    "..WW....WW....",
    "................",
]

GUANBAO_HAPPY = [
    "................",
    "...bb.......bb...",
    "..bbb.....bbb..",
    "..bb.......bb..",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    "..bbbSSSSbbb..",
    "..bSSSSSSSSb..",
    ".WSSbb..bbSSW.",
    ".WSSbb..bbSSW.",
    "..bSS....SSb..",
    "...bRR..RRb...",   # 腮红更强
    "...bb....bb...",
    "....W....W....",
    "..WWWW..WWWW..",   # 大笑嘴
    ".WWWWWWWWWWWW.",
    ".WWWW....WWWW.",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    ".WWWW....WWWW.",
    ".WWWW.GG.WWWW.",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "..WW....WW....",
    "..WW....WW....",
    "................",
]

GUANBAO_SLEEP = [
    "................",
    "...bb.......bb...",
    "..bbb.....bbb..",
    "..bb.......bb..",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    "..bbbSSSSbbb..",
    "..bSSSSSSSSb..",
    ".WSSbb..bbSSW.",
    ".WSSbb..bbSSW.",
    "..bSS....SSb..",
    "...bR....Rb...",
    "...bb....bb...",
    "....W....W....",
    "....WW..WW....",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    ".WWWW....WWWW.",
    ".WWWW.GG.WWWW.",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "..WW....WW....",
    "..WW....WW....",
    "..bbb....bbb..",   # 低头睡觉
]

GUANBAO_WAVE = [
    "................",
    "...bb.......bb...",
    "..bbb.....bbb..",
    "..bb.......bb..",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    "..bbbSSSSbbb..",
    "..bSSSSSSSSb..",
    ".WSSbb..bbSSW.",
    ".WSSbb..bbSSW.",
    "..bSS....SSb..",
    "...bR....Rb...",
    "...bb....bb...",
    "....W....W....",
    "....WW..WW....",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    ".WWWW....WWWW.",
    ".WWWW.GG.WWWW.",
    ".WWWW....WWWW.",
    "..WW....WW....",
    "........WW....",   # 招手
    ".......WW.....",   # 招手
]

GUANBAO_THINK = [
    "................",
    "...bb.......bb...",
    "..bbb.....bbb..",
    "..bb.......bb..",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbb.",
    "..bbbSSSSbbb..",
    "..bSSSSSSSSb..",
    ".WSSbb..bbSSW.",
    ".WSSbb..bbSSW.",
    "..bSS....SSb..",
    "...bR....Rb...",
    "...bb....bb...",
    "....W....W....",
    "....WW..WW....",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    "WWWWW....WWWWW",
    ".WWWW....WWWW.",
    ".WWWW.GG.WWWW.",
    ".WWWW....WWWW.",
    ".WWWW....WWWW.",
    "..WW....WW....",
    "..WW....WW....",
    ".bbb......bbb.",   # 歪头思考
]

# 所有帧（按顺序播放）
SPRITES = {
    'idle': GUANBAO_IDLE,
    'blink': GUANBAO_BLINK,
    'happy': GUANBAO_HAPPY,
    'sleep': GUANBAO_SLEEP,
    'wave': GUANBAO_WAVE,
    'think': GUANBAO_THINK,
}

# 动画序列
ANIMATIONS = {
    'idle': ['idle', 'idle', 'idle', 'blink', 'idle', 'idle'],
    'happy': ['happy', 'idle', 'idle'],
    'wave': ['wave', 'wave', 'wave', 'idle'],
    'think': ['think', 'idle', 'think', 'idle'],
    'sleep': ['sleep'],
}
