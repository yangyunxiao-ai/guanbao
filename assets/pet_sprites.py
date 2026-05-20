"""
馆宝精灵 V8 — 圆球腿 + 莲台(圆盘花瓣) + 合十手臂 + 弹跳 + 全表情
QPainter 矢量，96×130
"""
from PyQt6.QtGui import QImage,QColor,QPainter,QPainterPath,QPen,QBrush
from PyQt6.QtCore import QRectF,QPointF,Qt
import math

SZ=96; LEG_H=10; LOTUS_H=24; TOTAL_H=SZ+LEG_H+LOTUS_H
RW=SZ; RH_=TOTAL_H
NIL=QColor(0,0,0,0)

def _img():return QImage(SZ,TOTAL_H,QImage.Format.Format_ARGB32)

# ═══════ 袈裟换装 (V11) ═══════
ROBE_PALETTES={
    '大红':{'RB':QColor(0xC8,0x2C,0x1C),'RB2':QColor(0xE0,0x40,0x28),'DT':QColor(0xCC,0x2C,0x2A)},
    '暗红':{'RB':QColor(0x8B,0x1A,0x1A),'RB2':QColor(0xA0,0x30,0x28),'DT':QColor(0x6B,0x0A,0x0A)},
    '藏青':{'RB':QColor(0x1A,0x3A,0x5C),'RB2':QColor(0x2A,0x5A,0x8C),'DT':QColor(0x0A,0x1A,0x2A)},
    '明黄':{'RB':QColor(0xD4,0xA0,0x17),'RB2':QColor(0xF0,0xC0,0x40),'DT':QColor(0x8B,0x60,0x08)},
}
CURRENT_PALETTE='大红'  # 运行时可变

# ═══════ 颜色 ═══════
SK=QColor(0xF5,0xD0,0xA0);SK2=QColor(0xE8,0xBC,0x88)
HR=QColor(0x4A,0x38,0x28);HR2=QColor(0x5C,0x48,0x36)
EY=QColor(0x1A,0x08,0x04);EP=QColor(0x08,0x04,0x02)
WH=QColor(0xFF,0xFF,0xFF)
BL=QColor(0xFF,0xAA,0x99,130);BL2=QColor(0xFF,0x88,0x77,160)
MT=QColor(0xC0,0x40,0x30)
GL=QColor(0xF0,0xBB,0x22);GL2=QColor(0xFF,0xD8,0x44)
BU=QColor(0x4A,0x90,0xD9);BU2=QColor(0x6A,0xAA,0xE8)
LP=QColor(0xFF,0xCC,0xDD);LP2=QColor(0xFF,0x88,0xAA);LP3=QColor(0xFF,0x66,0x88)
LC=QColor(0xFF,0xFF,0x80)

def _rb():return ROBE_PALETTES[CURRENT_PALETTE]['RB']
def _rb2():return ROBE_PALETTES[CURRENT_PALETTE]['RB2']
def _dt():return ROBE_PALETTES[CURRENT_PALETTE]['DT']

# 身体偏移（为腿腾空间，整体上移）
BODY_Y=-6  # 额外上移

# ═══════ 基础部件 ═══════

def draw_body(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen)
    rb,rb2=_rb(),_rb2()
    p.setBrush(QBrush(rb))
    p.drawRoundedRect(QRectF(cx-22,cy+24,44,26),8,8)
    p.setBrush(QBrush(rb2))
    p.drawRoundedRect(QRectF(cx-16,cy+26,32,24),6,6)
    p.setBrush(QBrush(GL))
    p.drawRoundedRect(QRectF(cx-20,cy+26,40,5),2,2)
    p.setBrush(QBrush(_dt()))
    p.drawRoundedRect(QRectF(cx-5,cy+28,10,6),2,2)
    p.setBrush(QBrush(GL2))
    p.drawRoundedRect(QRectF(cx-3,cy+29,6,4),1,1)

def draw_face(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setBrush(QBrush(SK));p.setPen(QPen(SK2,1.5))
    p.drawEllipse(QRectF(cx-30,cy-28,60,56))
    p.setPen(Qt.PenStyle.NoPen)
    # 耳朵
    p.setBrush(QBrush(SK))
    p.drawEllipse(QRectF(cx-36,cy-10,12,24));p.drawEllipse(QRectF(cx+24,cy-10,12,24))
    p.setBrush(QBrush(SK2))
    p.drawEllipse(QRectF(cx-33,cy-5,7,14));p.drawEllipse(QRectF(cx+26,cy-5,7,14))

def draw_hair(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(HR))
    for dx in(-8,-1,6):
        p.drawEllipse(QRectF(cx+dx,cy-36,12,12));p.drawEllipse(QRectF(cx+dx-2,cy-34,16,10))
    p.setBrush(QBrush(HR2));p.drawEllipse(QRectF(cx-3,cy-38,8,8))
    p.setBrush(QBrush(GL));p.drawEllipse(QRectF(cx-2,cy-39,6,6))

def draw_cheeks(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(BL))
    p.drawEllipse(QRectF(cx-26,cy-1,11,7));p.drawEllipse(QRectF(cx+15,cy-1,11,7))

def draw_deep_cheeks(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(BL2))
    p.drawEllipse(QRectF(cx-27,cy-2,13,8));p.drawEllipse(QRectF(cx+14,cy-2,13,8))

def draw_nose(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(SK2))
    p.drawEllipse(QRectF(cx-2,cy,5,3))

def draw_dot(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(_dt()))
    p.drawEllipse(QRectF(cx-2,cy-19,4,4))

def draw_scroll(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(QColor(0xF8,0xEC,0xB8)))
    p.drawRoundedRect(QRectF(cx-40,cy+14,10,20),3,3)
    p.setBrush(QBrush(QColor(0x8B,0x5A,0x2B)))
    p.drawRoundedRect(QRectF(cx-41,cy+12,12,4),2,2)
    p.drawRoundedRect(QRectF(cx-41,cy+32,12,4),2,2)

def draw_ribbon(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(BU))
    p.drawRoundedRect(QRectF(cx+32,cy+20,10,26),4,4)
    p.setBrush(QBrush(BU2));p.drawRoundedRect(QRectF(cx+33,cy+22,4,4),1,1)

# ═══════ 圆球腿 (V8新增) ═══════

def draw_legs(p,frame_i=0,walking=False):
    """两条圆球腿，走路交替上下"""
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen)
    # 腿从袈裟底部伸出
    leg_y=cy+48
    if walking:
        # 走路：左腿右腿交替偏移
        offsets=[(-2,0),(2,0)] if frame_i%2==0 else [(2,0),(-2,0)]
    else:
        offsets=[(0,0),(0,0)]
    # 左腿
    p.setBrush(QBrush(_rb()))
    p.drawEllipse(QRectF(cx-16+offsets[0][0],leg_y+offsets[0][1],12,10))
    # 右腿
    p.drawEllipse(QRectF(cx+4+offsets[1][0],leg_y+offsets[1][1],12,10))
    # 鞋底小圆（深红）
    p.setBrush(QBrush(QColor(0x80,0x18,0x10)))
    p.drawEllipse(QRectF(cx-15+offsets[0][0],leg_y+6+offsets[0][1],10,4))
    p.drawEllipse(QRectF(cx+5+offsets[1][0],leg_y+6+offsets[1][1],10,4))

# ═══════ 莲花台座 (V8) ═══════

def draw_lotus_throne(p,breath=0):
    """莲台：圆盘形台座，花瓣环绕侧边"""
    cx,top=SZ/2,SZ+LEG_H+2
    bw,bh=30,7
    scale=1.0+breath*0.03
    # 台座侧面
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(QColor(0xE8,0x70,0x80)))
    p.drawRoundedRect(QRectF(cx-bw-2,top+bh-1,(bw+2)*2,8),4,4)
    # 花瓣环绕
    petal_colors=[LP,LP2,LP3,LP2,LP,LP2,LP3]
    for i in range(7):
        offset=(i-3)*8.5
        sc=1 if i%2==0 else 0.85
        rx,ry=7*sc*scale,7*sc*scale
        px=cx+offset;py=top+bh+4
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(petal_colors[i]))
        p.drawEllipse(QRectF(px-4,py-5,rx,ry))
    # 台面（俯视椭圆，浅粉金边）
    p.setBrush(QBrush(QColor(0xFF,0xE0,0xE8)))
    p.setPen(QPen(GL,1.5))
    p.drawEllipse(QRectF(cx-bw,top,bw*2,bh))
    # 台面纹路
    p.setPen(QPen(QColor(0xF0,0xBB,0x22,100),1))
    for i in range(7):
        off=(i-3)*7
        if -bw+4<off<bw-4:
            p.drawLine(QPointF(cx+off,top+2),QPointF(cx+off,top+bh-2))
    # 金环
    p.setPen(QPen(GL,1.5));p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawEllipse(QRectF(cx-bw-1,top-1,(bw+1)*2,bh+2))

def draw_lotus(p,breath=0):
    draw_lotus_throne(p,breath)

# ═══════ 手臂系统 (V8) ═══════

def draw_arms_prayer(p):
    """简笔小手臂合十"""
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(SK))
    # 左臂
    p.save();p.translate(cx-18,cy+18);p.rotate(-50)
    p.drawRoundedRect(QRectF(0,-3,14,6),3,3);p.restore()
    # 右臂
    p.save();p.translate(cx+14,cy+18);p.rotate(50)
    p.drawRoundedRect(QRectF(-14,-3,14,6),3,3);p.restore()
    # 合十双掌
    p.setBrush(QBrush(SK));p.setPen(QPen(SK2,1))
    p.drawEllipse(QRectF(cx-3,cy+16,7,10))
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(GL))
    p.drawEllipse(QRectF(cx-2,cy+17,5,3))

def draw_arms_wave(p,frame_i):
    """挥手举右手"""
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(SK))
    if frame_i in(1,2):
        p.save();p.translate(cx+12,cy+5);p.rotate(-60+frame_i*10)
        p.drawRoundedRect(QRectF(0,-4,16,7),4,4);p.restore()
        p.setBrush(QBrush(SK))
        p.drawEllipse(QRectF(cx+28,cy-2+frame_i*3,10,10))

# ═══════ 眼睛变体 ═══════

def draw_eyes_neutral(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-17,cy-10,15,14));p.drawEllipse(QRectF(cx+2,cy-10,15,14))
    p.setBrush(QBrush(EY))
    p.drawEllipse(QRectF(cx-14,cy-8,9,9));p.drawEllipse(QRectF(cx+5,cy-8,9,9))
    p.setBrush(QBrush(EP))
    p.drawEllipse(QRectF(cx-11,cy-6,4,4));p.drawEllipse(QRectF(cx+8,cy-6,4,4))
    p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-13,cy-8,3,3));p.drawEllipse(QRectF(cx+7,cy-8,3,3))

def draw_eyes_happy(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    pen=QPen(EY,2.5);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-17,cy-2);path.cubicTo(cx-14,cy-14,cx-7,cy-14,cx-4,cy-2);p.drawPath(path)
    path=QPainterPath();path.moveTo(cx+2,cy-2);path.cubicTo(cx+5,cy-14,cx+12,cy-14,cx+15,cy-2);p.drawPath(path)

def draw_eyes_surprised(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-19,cy-13,18,17));p.drawEllipse(QRectF(cx+1,cy-13,18,17))
    p.setBrush(QBrush(EY))
    p.drawEllipse(QRectF(cx-15,cy-10,10,10));p.drawEllipse(QRectF(cx+5,cy-10,10,10))
    p.setBrush(QBrush(EP))
    p.drawEllipse(QRectF(cx-12,cy-8,4,4));p.drawEllipse(QRectF(cx+8,cy-8,4,4))
    p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-14,cy-10,3,3));p.drawEllipse(QRectF(cx+7,cy-10,3,3))

def draw_eyes_shy(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-17,cy-8,15,12));p.drawEllipse(QRectF(cx+2,cy-8,15,12))
    p.setBrush(QBrush(EY))
    p.drawEllipse(QRectF(cx-11,cy-7,8,8));p.drawEllipse(QRectF(cx+8,cy-7,8,8))
    p.setBrush(QBrush(EP))
    p.drawEllipse(QRectF(cx-8,cy-5,3,3));p.drawEllipse(QRectF(cx+11,cy-5,3,3))
    p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-10,cy-7,2,2));p.drawEllipse(QRectF(cx+10,cy-7,2,2))

def draw_eyes_think(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(WH));p.drawEllipse(QRectF(cx-17,cy-10,15,14))
    p.setBrush(QBrush(EY));p.drawEllipse(QRectF(cx-14,cy-8,9,9))
    p.setBrush(QBrush(EP));p.drawEllipse(QRectF(cx-11,cy-6,4,4))
    p.setBrush(QBrush(WH));p.drawEllipse(QRectF(cx-13,cy-8,3,3))
    p.setBrush(QBrush(WH));p.drawEllipse(QRectF(cx+5,cy-8,13,12))
    p.setBrush(QBrush(EY));p.drawEllipse(QRectF(cx+9,cy-7,7,8))
    p.setBrush(QBrush(EP));p.drawEllipse(QRectF(cx+11,cy-5,3,3))
    p.setBrush(QBrush(WH));p.drawEllipse(QRectF(cx+10,cy-7,2,2))

def draw_eyes_angry(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-17,cy-10,15,14));p.drawEllipse(QRectF(cx+2,cy-10,15,14))
    p.setBrush(QBrush(EY))
    p.drawEllipse(QRectF(cx-14,cy-8,9,9));p.drawEllipse(QRectF(cx+5,cy-8,9,9))
    p.setBrush(QBrush(EP))
    p.drawEllipse(QRectF(cx-12,cy-7,4,4));p.drawEllipse(QRectF(cx+7,cy-7,4,4))
    pen=QPen(HR,2.5);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawLine(QPointF(cx-17,cy-15),QPointF(cx-6,cy-11))
    p.drawLine(QPointF(cx-6,cy-11),QPointF(cx-3,cy-13))
    p.drawLine(QPointF(cx+1,cy-13),QPointF(cx+4,cy-11))
    p.drawLine(QPointF(cx+4,cy-11),QPointF(cx+15,cy-15))

def draw_eyes_closed(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    pen=QPen(EY,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawLine(QPointF(cx-14,cy+2),QPointF(cx-8,cy-1))
    p.drawLine(QPointF(cx+6,cy-1),QPointF(cx+12,cy+2))

# ═══════ 嘴变体 ═══════

def draw_mouth_smile(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    pen=QPen(MT,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-6,cy+6);path.cubicTo(cx-2,cy+12,cx+2,cy+12,cx+6,cy+6);p.drawPath(path)

def draw_mouth_happy(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    pen=QPen(MT,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-8,cy+4);path.cubicTo(cx-4,cy+14,cx+4,cy+14,cx+8,cy+4);p.drawPath(path)

def draw_mouth_surprised(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    p.setPen(QPen(MT,1.5));p.setBrush(QBrush(QColor(0x40,0x10,0x10)))
    p.drawEllipse(QRectF(cx-4,cy+6,8,8))

def draw_mouth_neutral(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    pen=QPen(MT,1.5);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawLine(QPointF(cx-3,cy+7),QPointF(cx+3,cy+7))

def draw_mouth_angry(p):
    cx,cy=SZ/2,SZ/2+BODY_Y
    pen=QPen(MT,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-5,cy+8);path.cubicTo(cx-2,cy+4,cx+2,cy+4,cx+5,cy+8);p.drawPath(path)

# ═══════ 帧生成 ═══════

EXPRESSIONS={
    'idle':      (3, True,  False, False),   # count, has_lotus, add_hands, walking
    'happy':     (2, False, False, False),
    'surprised': (1, False, False, False),
    'shy':       (2, False, False, False),
    'think':     (2, False, False, False),
    'angry':     (1, False, False, False),
    'prayer':    (2, True,  True,  False),
    'sleep':     (2, True,  False, False),
    'wave':      (4, True,  False, False),
    'bounce':    (4, True,  False, False),
}

def make_base(p):
    draw_body(p);draw_face(p);draw_hair(p);draw_cheeks(p);draw_nose(p);draw_dot(p)
    draw_scroll(p);draw_ribbon(p)

def make_base_shy(p):
    draw_body(p);draw_face(p);draw_hair(p);draw_deep_cheeks(p);draw_nose(p);draw_dot(p)
    draw_scroll(p);draw_ribbon(p)

BASE_FNS={'idle':make_base,'happy':make_base,'surprised':make_base,
          'shy':make_base_shy,'think':make_base,'angry':make_base,
          'prayer':make_base,'sleep':make_base,'wave':make_base,'bounce':make_base}

EYE_FNS={'idle':draw_eyes_neutral,'happy':draw_eyes_happy,'surprised':draw_eyes_surprised,
         'shy':draw_eyes_shy,'think':draw_eyes_think,'angry':draw_eyes_angry,
         'prayer':draw_eyes_closed,'sleep':draw_eyes_closed,'wave':draw_eyes_neutral,
         'bounce':draw_eyes_happy}

MOUTH_FNS={'idle':draw_mouth_smile,'happy':draw_mouth_happy,'surprised':draw_mouth_surprised,
           'shy':draw_mouth_smile,'think':draw_mouth_neutral,'angry':draw_mouth_angry,
           'prayer':draw_mouth_smile,'sleep':draw_mouth_neutral,'wave':draw_mouth_smile,
           'bounce':draw_mouth_happy}

def _gen_frames(expr_name):
    count,has_lotus,add_hands,walking=EXPRESSIONS[expr_name]
    base_fn=BASE_FNS[expr_name];eye_fn=EYE_FNS[expr_name];mouth_fn=MOUTH_FNS[expr_name]
    frames=[]
    for i in range(count):
        img=_img();p=QPainter(img);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(0,0,SZ,TOTAL_H,NIL)
        # 弹跳
        if expr_name=='bounce':
            bounce_y=[0,-8,-2,0];p.translate(0,bounce_y[i%4])
        # 主体
        base_fn(p)
        if expr_name=='idle' and i==1:
            draw_eyes_closed(p);draw_mouth_smile(p)
        else:
            eye_fn(p);mouth_fn(p)
        # 腿
        draw_legs(p,i,walking or expr_name in('walk',))
        # 手臂
        if add_hands:draw_arms_prayer(p)
        elif expr_name=='wave':draw_arms_wave(p,i)
        # SLEEP Zzz
        if expr_name=='sleep':
            p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(QColor(120,180,255)))
            zz=2 if i==0 else 3
            for z in range(zz):p.drawEllipse(QRectF(SZ/2+20+z*7,8+z*4,5,5))
        # 莲台
        if has_lotus:
            breath=(i%2)*0.5
            draw_lotus(p,breath)
        p.end();frames.append(img)
    return frames

def generate_all_sprites():
    sp={}
    for name in EXPRESSIONS:sp[name]=_gen_frames(name)
    # walk
    wf=[]
    for dy in(-1,1):
        img=_img();p=QPainter(img);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(0,0,SZ,TOTAL_H,NIL)
        p.translate(0,dy)
        make_base(p);draw_eyes_neutral(p);draw_mouth_smile(p)
        draw_legs(p,1 if dy>0 else 0,True)
        draw_lotus(p,0.3 if dy<0 else 0)
        p.end();wf.append(img)
    sp['walk']=wf
    sp['look_left']=sp['think'];sp['look_right']=sp['think']
    return sp

REAL_W=RW;REAL_H=RH_
