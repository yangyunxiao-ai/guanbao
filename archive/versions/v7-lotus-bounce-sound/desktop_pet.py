"""
馆宝桌宠核心 V7 — 莲花呼吸 + 弹跳 + 音效 + 全交互
"""
import math, random, time
import winsound
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import QPainter, QCursor, QColor, QBrush

from assets.pet_sprites import generate_all_sprites, REAL_W, REAL_H
from assets.law_tips import get_random_tip


class PetState:
    IDLE='idle';WALK_LEFT='walk_left';WALK_RIGHT='walk_right'
    LOOK_LEFT='look_left';LOOK_RIGHT='look_right'
    WAVE='wave';SLEEP='sleep';BOUNCE='bounce'
    HAPPY='happy';SURPRISED='surprised';SHY='shy'
    THINK='think';ANGRY='angry';PRAYER='prayer'

TEMP_EXPRESSIONS={PetState.HAPPY,PetState.SURPRISED,PetState.SHY,PetState.THINK,PetState.ANGRY,PetState.PRAYER}

HIT_HEAD=QRectF(18,10,60,52)
HIT_EARS=(QRectF(6,15,16,30),QRectF(74,15,16,30))
HIT_BODY=QRectF(26,64,44,30)


class Sound:
    """用 winsound 模拟佛寺音效"""
    @staticmethod
    def bell():
        for f in(800,1200,800):winsound.Beep(f,80)
    @staticmethod
    def click_():winsound.Beep(600,60)
    @staticmethod
    def prayer():
        for _ in range(3):winsound.Beep(400,100);time.sleep(0.08)
    @staticmethod
    def startup():
        winsound.Beep(523,100);winsound.Beep(659,100);winsound.Beep(784,150)
    @staticmethod
    def happy_chime():
        winsound.Beep(880,80);winsound.Beep(1100,120)
    @staticmethod
    def hour():
        for _ in range(3):winsound.Beep(600,200);time.sleep(0.3)


class Particle:
    __slots__=('x','y','vx','vy','life','max_life')
    def __init__(self,cx,cy):
        self.x=cx+random.uniform(-15,15);self.y=cy
        self.vx=random.uniform(-0.3,0.3);self.vy=random.uniform(-0.6,-0.2)
        self.max_life=random.randint(40,80);self.life=self.max_life


class GuanBao(QWidget):
    WALK_SPEED=55;SLEEP_THRESHOLD=180;TEMP_EXPR_DURATION=2800
    BUBBLE_DURATION=6000;RANDOM_EXPR_INTERVAL=(8,16)

    def __init__(self):
        super().__init__()
        self.sprites=generate_all_sprites()
        self.state=PetState.IDLE;self.frame_index=0;self.facing_right=True
        self.prev_state=None;self._init_position()

        self.walk_steps=0;self.next_bubble_at=random.randint(3,8)
        self.current_bubble=None;self.idle_seconds=0

        self.particles=[]
        self._drag=False;self._drag_offset=QPointF()
        self.mouse_pos=QCursor.pos();self._hover=False
        self._last_hour=-1

        # lotus breath
        self.lotus_breath=0;self.lotus_phase=0

        # timers
        self.anim_timer=QTimer(self);self.anim_timer.timeout.connect(self._anim);self.anim_timer.start(33)
        self.behavior_timer=QTimer(self);self.behavior_timer.timeout.connect(self._decide);self._schedule_behavior()
        self.idle_timer=QTimer(self);self.idle_timer.timeout.connect(self._idle_tick);self.idle_timer.start(1000)
        self.expr_timer=QTimer(self);self.expr_timer.setSingleShot(True);self.expr_timer.timeout.connect(self._end_expr)

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint|Qt.WindowType.WindowStaysOnTopHint|Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(REAL_W,REAL_H)
        self.setMouseTracking(True)
        self.show()

        # 启动动画 + 音效
        QTimer.singleShot(200,lambda:Sound.startup())
        QTimer.singleShot(500,self._startup_bounce)

    def _init_position(self):
        s=QApplication.primaryScreen()
        if s:g=s.availableGeometry();self.x_pos=g.width()//2-REAL_W//2;self.y_pos=g.height()-REAL_H-60
        else:self.x_pos,self.y_pos=500,600
        self.move(int(self.x_pos),int(self.y_pos))

    def _startup_bounce(self):
        self.state=PetState.BOUNCE;self.frame_index=0
        QTimer.singleShot(1200,lambda:[setattr(self,'state',PetState.IDLE),setattr(self,'frame_index',0)])

    # ── 表情 ──

    def _set_temp_expr(self,expr):
        self.prev_state=self.state if self.state not in TEMP_EXPRESSIONS else self.prev_state
        self.state=expr;self.frame_index=0;self.update()
        self.expr_timer.start(self.TEMP_EXPR_DURATION)

    def _end_expr(self):
        if self.state in TEMP_EXPRESSIONS:
            self.state=self.prev_state or PetState.IDLE
            self.frame_index=0;self.idle_seconds=0;self.update()

    # ── 气泡 ──

    def _show_bubble(self):
        self._close_bubble()
        try:
            from pet.bubble import BubbleWidget
            tip=get_random_tip()
            bubble=BubbleWidget(tip,(int(self.x_pos),int(self.y_pos)))
            bubble.show_bubble(self.BUBBLE_DURATION)
            self.current_bubble=bubble
        except:pass
        self.walk_steps=0;self.next_bubble_at=random.randint(3,8)

    def _close_bubble(self):
        if self.current_bubble:
            try:self.current_bubble.close()
            except:pass
            self.current_bubble=None

    def _update_bubble(self):
        if self.current_bubble:
            try:self.current_bubble.update_pet_pos((int(self.x_pos),int(self.y_pos)))
            except:pass

    # ── 粒子 ──

    def _emit_particles(self,count=2):
        cx=self.x()+REAL_W//2;cy=self.y()+20
        for _ in range(count):self.particles.append(Particle(cx,cy))

    def _update_particles(self):
        n=[];head_y=self.y()+10
        for p in self.particles:
            p.x+=p.vx;p.y+=p.vy;p.life-=1
            if p.life>0 and p.y>head_y:n.append(p)
        self.particles=n

    # ── 动画 ──

    def _current_frames(self):
        return self.sprites.get(self.state,self.sprites['idle'])

    def _anim(self):
        frames=self._current_frames()
        if len(frames)>1:
            self.frame_index=(self.frame_index+1)%len(frames)

        # lotus breath
        if self.state==PetState.IDLE:
            self.lotus_phase+=0.05
            self.lotus_breath=(math.sin(self.lotus_phase)+1)/2

        if self.state==PetState.WALK_LEFT:
            self.x_pos-=self.WALK_SPEED*0.033;self._clamp();self.move(int(self.x_pos),int(self.y_pos))
            self.walk_steps+=1;self._check_bubble();self._update_bubble()
        elif self.state==PetState.WALK_RIGHT:
            self.x_pos+=self.WALK_SPEED*0.033;self._clamp();self.move(int(self.x_pos),int(self.y_pos))
            self.walk_steps+=1;self._check_bubble();self._update_bubble()
        elif self.state==PetState.BOUNCE:
            if self.frame_index==0:self.move(int(self.x_pos),int(self.y_pos))
            else:self.move(int(self.x_pos),int(self.y_pos))

        # particles
        if self.state==PetState.IDLE and random.random()<0.15:self._emit_particles(2)
        self._update_particles()

        # 整点报时
        h=time.localtime().tm_hour
        if h!=self._last_hour and time.localtime().tm_min==0:
            self._last_hour=h
            Sound.hour()

        self.update()

    def _check_bubble(self):
        if self.walk_steps>=self.next_bubble_at:
            self._show_bubble();self.state=PetState.IDLE;self.frame_index=0

    def _clamp(self):
        s=QApplication.primaryScreen()
        if s:g=s.availableGeometry();self.x_pos=max(0,min(self.x_pos,g.width()-REAL_W))

    # ── 行为 ──

    def _schedule_behavior(self):
        self.behavior_timer.start(random.randint(1000,3000))

    def _decide(self):
        self.behavior_timer.stop()
        if self.state==PetState.IDLE and random.random()<0.25:
            expr=random.choice([PetState.HAPPY,PetState.SHY,PetState.THINK,PetState.PRAYER,PetState.BOUNCE])
            if expr==PetState.BOUNCE:
                self.state=expr;self.frame_index=0
                QTimer.singleShot(1200,lambda:[setattr(self,'state',PetState.IDLE),setattr(self,'frame_index',0)])
            else:
                self._set_temp_expr(expr)
        if self._hover:
            mx=self.mouse_pos.x();my=REAL_W//2+self.x()
            if mx<my-15:self.state=PetState.LOOK_LEFT
            elif mx>my+15:self.state=PetState.LOOK_RIGHT
            else:self.state=PetState.IDLE
            self._schedule_behavior();return
        r=random.random()
        if r<0.20:self.state=PetState.IDLE
        elif r<0.40:self.state=PetState.WALK_LEFT;self.facing_right=False
        elif r<0.60:self.state=PetState.WALK_RIGHT;self.facing_right=True
        elif r<0.75:self.state=PetState.WAVE
        elif r<0.85:self.state=random.choice([PetState.LOOK_LEFT,PetState.LOOK_RIGHT])
        else:self.state=PetState.WALK_LEFT;self.facing_right=False
        self.frame_index=0;self.idle_seconds=0
        self._schedule_behavior()

    def _idle_tick(self):
        if self.state==PetState.IDLE:
            self.idle_seconds+=1
            if self.idle_seconds>=self.SLEEP_THRESHOLD:
                self.state=PetState.SLEEP;self.frame_index=0
                QTimer.singleShot(3000,self._wake)
        elif self.state not in TEMP_EXPRESSIONS and self.state!=PetState.BOUNCE:
            self.idle_seconds=0

    def _wake(self):
        if self.state==PetState.SLEEP:self.state=PetState.IDLE;self.frame_index=0;self.idle_seconds=0

    # ── 绘制 ──

    def paintEvent(self,event):
        qp=QPainter(self)
        qp.setRenderHint(QPainter.RenderHint.Antialiasing,True)
        qp.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,True)

        frames=self._current_frames()
        if frames and self.frame_index<len(frames):
            img=frames[self.frame_index]
            if not self.facing_right and self.state in(PetState.WALK_LEFT,PetState.WALK_RIGHT):
                img=img.mirrored(True,False)
            qp.drawImage(0,0,img)

        # particles
        for p in self.particles:
            a=int(200*p.life/p.max_life)
            s=2+2*p.life/p.max_life
            qp.setBrush(QBrush(QColor(255,200,50,a)))
            qp.setPen(Qt.PenStyle.NoPen)
            qp.drawEllipse(QPointF(p.x-self.x(),p.y-self.y()),s,s)

        qp.end()

    # ── 鼠标 ──

    def _hit_zone(self,pos):
        if HIT_HEAD.contains(pos):return'head'
        for e in HIT_EARS:
            if e.contains(pos):return'ear'
        if HIT_BODY.contains(pos):return'body'
        return None

    def enterEvent(self,e):self._hover=True;self.mouse_pos=QCursor.pos();super().enterEvent(e)
    def leaveEvent(self,e):self._hover=False;super().leaveEvent(e)

    def mouseMoveEvent(self,e):
        self.mouse_pos=e.globalPosition().toPoint()
        if self._drag:
            np=e.globalPosition()-self._drag_offset
            self.x_pos=np.x();self.y_pos=np.y()
            self.move(int(self.x_pos),int(self.y_pos));self._update_bubble()
        super().mouseMoveEvent(e)

    def mousePressEvent(self,e):
        if e.button()==Qt.MouseButton.LeftButton:
            self._drag=True;self._drag_offset=e.position()
            zone=self._hit_zone(e.position())
            if zone=='head':
                Sound.happy_chime();self._set_temp_expr(PetState.HAPPY);self._show_bubble()
            elif zone=='ear':
                Sound.click_();self._set_temp_expr(PetState.SHY)
            elif zone=='body':
                Sound.prayer();self._set_temp_expr(PetState.PRAYER)
            else:
                Sound.click_();self.state=PetState.WAVE;self.frame_index=0
        super().mousePressEvent(e)

    def mouseReleaseEvent(self,e):
        if e.button()==Qt.MouseButton.LeftButton:
            self._drag=False
            if self.state==PetState.WAVE:self.state=PetState.IDLE;self.frame_index=0
        super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self,e):
        self._show_bubble();Sound.happy_chime()
        self.state=PetState.WAVE;self.frame_index=0;self.update()
        super().mouseDoubleClickEvent(e)

    def closeEvent(self,e):
        self._close_bubble();super().closeEvent(e)
