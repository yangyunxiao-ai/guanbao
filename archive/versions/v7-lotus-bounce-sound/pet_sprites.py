"""
馆宝精灵 V7 — 莲花底座 + 弹跳 + 音效
QPainter 矢量，96×120 含莲花，12种表情
"""
from PyQt6.QtGui import QImage,QColor,QPainter,QPainterPath,QPen,QBrush
from PyQt6.QtCore import QRectF,QPointF,Qt,QRect
import math

SZ=96; LOTUS_H=28; TOTAL_H=SZ+LOTUS_H
RW=SZ; RH_=TOTAL_H
NIL=QColor(0,0,0,0)

def _img():return QImage(SZ,TOTAL_H,QImage.Format.Format_ARGB32)

# ═══════ 颜色 ═══════
SK=QColor(0xF5,0xD0,0xA0);SK2=QColor(0xE8,0xBC,0x88)
HR=QColor(0x4A,0x38,0x28);HR2=QColor(0x5C,0x48,0x36)
EY=QColor(0x1A,0x08,0x04);EP=QColor(0x08,0x04,0x02)
WH=QColor(0xFF,0xFF,0xFF)
BL=QColor(0xFF,0xAA,0x99,130);BL2=QColor(0xFF,0x88,0x77,160)
MT=QColor(0xC0,0x40,0x30)
RB=QColor(0xC8,0x2C,0x1C);RB2=QColor(0xE0,0x40,0x28)
GL=QColor(0xF0,0xBB,0x22);GL2=QColor(0xFF,0xD8,0x44)
BU=QColor(0x4A,0x90,0xD9);BU2=QColor(0x6A,0xAA,0xE8)
DT=QColor(0xCC,0x2C,0x2A)
LP=QColor(0xFF,0xCC,0xDD);LP2=QColor(0xFF,0x88,0xAA);LP3=QColor(0xFF,0x66,0x88)
LG=QColor(0x66,0xBB,0x66);LG2=QColor(0x88,0xCC,0x66)
LC=QColor(0xFF,0xFF,0x80)

# ═══════ 基础部件 ═══════

def draw_body(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(RB))
    p.drawRoundedRect(QRectF(cx-22,cy+26,44,28),8,8)
    p.setBrush(QBrush(RB2))
    p.drawRoundedRect(QRectF(cx-16,cy+28,32,26),6,6)
    p.setBrush(QBrush(GL))
    p.drawRoundedRect(QRectF(cx-20,cy+28,40,5),2,2)
    p.setBrush(QBrush(DT))
    p.drawRoundedRect(QRectF(cx-5,cy+30,10,6),2,2)
    p.setBrush(QBrush(GL2))
    p.drawRoundedRect(QRectF(cx-3,cy+31,6,4),1,1)

def draw_face(p):
    cx,cy=SZ/2,SZ/2-6
    p.setBrush(QBrush(SK));p.setPen(QPen(SK2,1.5))
    p.drawEllipse(QRectF(cx-30,cy-28,60,56))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(SK))
    p.drawEllipse(QRectF(cx-36,cy-10,12,24));p.drawEllipse(QRectF(cx+24,cy-10,12,24))
    p.setBrush(QBrush(SK2))
    p.drawEllipse(QRectF(cx-33,cy-5,7,14));p.drawEllipse(QRectF(cx+26,cy-5,7,14))

def draw_hair(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(HR))
    for dx in(-8,-1,6):
        p.drawEllipse(QRectF(cx+dx,cy-36,12,12));p.drawEllipse(QRectF(cx+dx-2,cy-34,16,10))
    p.setBrush(QBrush(HR2));p.drawEllipse(QRectF(cx-3,cy-38,8,8))
    p.setBrush(QBrush(GL));p.drawEllipse(QRectF(cx-2,cy-39,6,6))

def draw_cheeks(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(BL))
    p.drawEllipse(QRectF(cx-26,cy-1,11,7));p.drawEllipse(QRectF(cx+15,cy-1,11,7))

def draw_deep_cheeks(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(BL2))
    p.drawEllipse(QRectF(cx-27,cy-2,13,8));p.drawEllipse(QRectF(cx+14,cy-2,13,8))

def draw_nose(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(SK2))
    p.drawEllipse(QRectF(cx-2,cy,5,3))

def draw_dot(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(DT))
    p.drawEllipse(QRectF(cx-2,cy-19,4,4))

def draw_scroll(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(QColor(0xF8,0xEC,0xB8)))
    p.drawRoundedRect(QRectF(cx-40,cy+14,10,20),3,3)
    p.setBrush(QBrush(QColor(0x8B,0x5A,0x2B)))
    p.drawRoundedRect(QRectF(cx-41,cy+12,12,4),2,2)
    p.drawRoundedRect(QRectF(cx-41,cy+32,12,4),2,2)

def draw_ribbon(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(BU))
    p.drawRoundedRect(QRectF(cx+32,cy+20,10,26),4,4)
    p.setBrush(QBrush(BU2));p.drawRoundedRect(QRectF(cx+33,cy+22,4,4),1,1)

# ═══════ 莲花底座 (V7新增) ═══════

def draw_lotus(p,breath=0):
    """呼吸莲花：8瓣，breath 0.0~1.0 控制开合"""
    cx,base=SZ/2,SZ+8
    scale=1.0+breath*0.08
    # 茎
    p.setPen(QPen(LG,2))
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawLine(QPointF(cx,base-10),QPointF(cx,base+2))
    # 花瓣
    p.setPen(Qt.PenStyle.NoPen)
    for i in range(8):
        angle=i*math.pi/4-math.pi/2
        rx=6*scale if i%2==0 else 4*scale
        ry=16*scale if i%2==0 else 13*scale
        px=cx+math.cos(angle)*6;py=base+math.sin(angle)*6
        p.save();p.translate(px,py);p.rotate(i*45)
        color=LP if i%2==0 else LP2
        p.setBrush(QBrush(color))
        p.drawEllipse(QRectF(-rx,-ry,2*rx,2*ry))
        p.restore()
    # 花心
    p.setBrush(QBrush(LC));p.drawEllipse(QRectF(cx-5,base-4,10,8))
    p.setBrush(QBrush(GL));p.drawEllipse(QRectF(cx-3,base-3,6,6))

# ═══════ 眼睛变体 ═══════

def draw_eyes_neutral(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-17,cy-10,15,14));p.drawEllipse(QRectF(cx+2,cy-10,15,14))
    p.setBrush(QBrush(EY))
    p.drawEllipse(QRectF(cx-14,cy-8,9,9));p.drawEllipse(QRectF(cx+5,cy-8,9,9))
    p.setBrush(QBrush(EP))
    p.drawEllipse(QRectF(cx-11,cy-6,4,4));p.drawEllipse(QRectF(cx+8,cy-6,4,4))
    p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-13,cy-8,3,3));p.drawEllipse(QRectF(cx+7,cy-8,3,3))

def draw_eyes_happy(p):
    cx,cy=SZ/2,SZ/2-6
    pen=QPen(EY,2.5);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-17,cy-2);path.cubicTo(cx-14,cy-14,cx-7,cy-14,cx-4,cy-2);p.drawPath(path)
    path=QPainterPath();path.moveTo(cx+2,cy-2);path.cubicTo(cx+5,cy-14,cx+12,cy-14,cx+15,cy-2);p.drawPath(path)

def draw_eyes_surprised(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-19,cy-13,18,17));p.drawEllipse(QRectF(cx+1,cy-13,18,17))
    p.setBrush(QBrush(EY))
    p.drawEllipse(QRectF(cx-15,cy-10,10,10));p.drawEllipse(QRectF(cx+5,cy-10,10,10))
    p.setBrush(QBrush(EP))
    p.drawEllipse(QRectF(cx-12,cy-8,4,4));p.drawEllipse(QRectF(cx+8,cy-8,4,4))
    p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-14,cy-10,3,3));p.drawEllipse(QRectF(cx+7,cy-10,3,3))

def draw_eyes_shy(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-17,cy-8,15,12));p.drawEllipse(QRectF(cx+2,cy-8,15,12))
    p.setBrush(QBrush(EY))
    p.drawEllipse(QRectF(cx-11,cy-7,8,8));p.drawEllipse(QRectF(cx+8,cy-7,8,8))
    p.setBrush(QBrush(EP))
    p.drawEllipse(QRectF(cx-8,cy-5,3,3));p.drawEllipse(QRectF(cx+11,cy-5,3,3))
    p.setBrush(QBrush(WH))
    p.drawEllipse(QRectF(cx-10,cy-7,2,2));p.drawEllipse(QRectF(cx+10,cy-7,2,2))

def draw_eyes_think(p):
    cx,cy=SZ/2,SZ/2-6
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
    cx,cy=SZ/2,SZ/2-6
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
    cx,cy=SZ/2,SZ/2-6
    pen=QPen(EY,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawLine(QPointF(cx-14,cy+2),QPointF(cx-8,cy-1))
    p.drawLine(QPointF(cx+6,cy-1),QPointF(cx+12,cy+2))

# ═══════ 嘴变体 ═══════

def draw_mouth_smile(p):
    cx,cy=SZ/2,SZ/2-6
    pen=QPen(MT,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-6,cy+6);path.cubicTo(cx-2,cy+12,cx+2,cy+12,cx+6,cy+6);p.drawPath(path)

def draw_mouth_happy(p):
    cx,cy=SZ/2,SZ/2-6
    pen=QPen(MT,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-8,cy+4);path.cubicTo(cx-4,cy+14,cx+4,cy+14,cx+8,cy+4);p.drawPath(path)

def draw_mouth_surprised(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(QPen(MT,1.5));p.setBrush(QBrush(QColor(0x40,0x10,0x10)))
    p.drawEllipse(QRectF(cx-4,cy+6,8,8))

def draw_mouth_neutral(p):
    cx,cy=SZ/2,SZ/2-6
    pen=QPen(MT,1.5);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawLine(QPointF(cx-3,cy+7),QPointF(cx+3,cy+7))

def draw_mouth_angry(p):
    cx,cy=SZ/2,SZ/2-6
    pen=QPen(MT,2);pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(pen);p.setBrush(Qt.BrushStyle.NoBrush)
    path=QPainterPath();path.moveTo(cx-5,cy+8);path.cubicTo(cx-2,cy+4,cx+2,cy+4,cx+5,cy+8);p.drawPath(path)

def draw_prayer_hands(p):
    cx,cy=SZ/2,SZ/2-6
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(SK))
    p.drawRoundedRect(QRectF(cx-3,cy+24,3,10),2,2)
    p.drawRoundedRect(QRectF(cx+0,cy+24,3,10),2,2)
    p.setBrush(QBrush(GL))
    p.drawEllipse(QRectF(cx-4,cy+22,8,5))

# ═══════ 帧生成 ═══════

def make_base(p):
    draw_body(p);draw_face(p);draw_hair(p);draw_cheeks(p);draw_nose(p);draw_dot(p)
    draw_scroll(p);draw_ribbon(p)

def make_base_shy(p):
    draw_body(p);draw_face(p);draw_hair(p);draw_deep_cheeks(p);draw_nose(p);draw_dot(p)
    draw_scroll(p);draw_ribbon(p)

EXPRESSIONS={
    'idle':      (make_base,    draw_eyes_neutral,   draw_mouth_smile,   3, False, True),
    'happy':     (make_base,    draw_eyes_happy,     draw_mouth_happy,   2, False, False),
    'surprised': (make_base,    draw_eyes_surprised, draw_mouth_surprised,1, False, False),
    'shy':       (make_base_shy,draw_eyes_shy,       draw_mouth_smile,   2, False, False),
    'think':     (make_base,    draw_eyes_think,     draw_mouth_neutral, 2, False, False),
    'angry':     (make_base,    draw_eyes_angry,     draw_mouth_angry,   1, False, False),
    'prayer':    (make_base,    draw_eyes_closed,    draw_mouth_smile,   2, True, False),
    'sleep':     (make_base,    draw_eyes_closed,    draw_mouth_neutral, 2, False, False),
    'wave':      (make_base,    draw_eyes_neutral,   draw_mouth_smile,   4, False, False),
    'bounce':    (make_base,    draw_eyes_happy,     draw_mouth_happy,   4, False, False),
}

def _gen_frames(expr_name):
    base_fn,eye_fn,mouth_fn,count,add_hands,has_lotus=EXPRESSIONS[expr_name]
    frames=[]
    for i in range(count):
        img=_img();p=QPainter(img);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(0,0,SZ,TOTAL_H,NIL)
        # 弹跳偏移
        if expr_name=='bounce':
            bounce_offsets=[0,-8,-2,0]
            p.translate(0,bounce_offsets[i%4])
        base_fn(p)
        if expr_name=='idle' and i==1:
            draw_eyes_closed(p);draw_mouth_smile(p)
        else:
            eye_fn(p);mouth_fn(p)
        if add_hands:draw_prayer_hands(p)
        # WAVE
        if expr_name=='wave':
            cx,cy=SZ/2,SZ/2-6
            if i in(1,2):
                p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(SK))
                p.drawEllipse(QRectF(cx+36,cy-5+i*2,10,10))
        # SLEEP Zzz
        if expr_name=='sleep':
            p.setPen(Qt.PenStyle.NoPen);p.setBrush(QBrush(QColor(120,180,255)))
            zz=2 if i==0 else 3
            for z in range(zz):p.drawEllipse(QRectF(SZ/2+20+z*7,8+z*4,5,5))
        # 莲花
        if has_lotus:
            breath=(i%2)*0.5  # 呼吸动画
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
        # lotus on walk too
        draw_lotus(p,0.3 if dy<0 else 0)
        p.end();wf.append(img)
    sp['walk']=wf
    sp['look_left']=sp['think'];sp['look_right']=sp['think']
    return sp

REAL_W=RW;REAL_H=RH_
