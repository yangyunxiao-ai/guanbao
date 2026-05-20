"""
馆宝桌宠核心 — 全功能交互版
佛小伴风 · 表情系统 · 点击区域 · 随机动作 · 粒子佛光
"""
import math, random, time
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import QPainter, QCursor, QColor, QBrush

from assets.pet_sprites import generate_all_sprites, REAL_W, REAL_H
from assets.law_tips import get_random_tip


class PetState:
    IDLE='idle'; WALK_LEFT='walk_left'; WALK_RIGHT='walk_right'
    LOOK_LEFT='look_left'; LOOK_RIGHT='look_right'
    WAVE='wave'; SLEEP='sleep'
    HAPPY='happy'; SURPRISED='surprised'; SHY='shy'
    THINK='think'; ANGRY='angry'; PRAYER='prayer'

# 临时表情（持续 2-3 秒后回到 idle）
TEMP_EXPRESSIONS = {PetState.HAPPY, PetState.SURPRISED, PetState.SHY, PetState.THINK, PetState.ANGRY, PetState.PRAYER}

# 点击区域（相对于窗口左上角的像素坐标）
HIT_HEAD   = QRectF(18,10,60,52)
HIT_EARS   = (QRectF(6,15,16,30), QRectF(74,15,16,30))
HIT_BODY   = QRectF(26,64,44,30)


class Particle:
    __slots__=('x','y','vx','vy','life','max_life')
    def __init__(self,cx,cy):
        self.x=cx+random.uniform(-15,15)
        self.y=cy
        self.vx=random.uniform(-0.3,0.3)
        self.vy=random.uniform(-0.6,-0.2)
        self.max_life=random.randint(40,80)
        self.life=self.max_life


class GuanBao(QWidget):
    WALK_SPEED=55
    SLEEP_THRESHOLD=180
    TEMP_EXPR_DURATION=2800
    BUBBLE_DURATION=6000
    RANDOM_EXPR_INTERVAL=(8,16)

    def __init__(self):
        super().__init__()
        self.sprites=generate_all_sprites()
        self.state=PetState.IDLE
        self.frame_index=0
        self.facing_right=True
        self.prev_state=None  # for returning from temp expressions
        self._init_position()

        self.walk_steps=0
        self.next_bubble_at=random.randint(3,8)
        self.current_bubble=None
        self.idle_seconds=0

        self.particles=[]
        self._drag=False
        self._drag_offset=QPointF()
        self.mouse_pos=QCursor.pos()
        self._hover=False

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

    def _init_position(self):
        s=QApplication.primaryScreen()
        if s:g=s.availableGeometry();self.x_pos=g.width()//2-REAL_W//2;self.y_pos=g.height()-REAL_H-60
        else:self.x_pos,self.y_pos=500,600
        self.move(int(self.x_pos),int(self.y_pos))

    # ── 表情控制 ──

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
        from pet.bubble import BubbleWidget
        tip=get_random_tip()
        bubble=BubbleWidget(tip,(int(self.x_pos),int(self.y_pos)))
        bubble.show_bubble(self.BUBBLE_DURATION)
        self.current_bubble=bubble
        self.walk_steps=0
        self.next_bubble_at=random.randint(3,8)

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
        if len(frames)>1:self.frame_index=(self.frame_index+1)%len(frames)

        if self.state==PetState.WALK_LEFT:
            self.x_pos-=self.WALK_SPEED*0.033;self._clamp();self.move(int(self.x_pos),int(self.y_pos))
            self.walk_steps+=1;self._check_bubble();self._update_bubble()
        elif self.state==PetState.WALK_RIGHT:
            self.x_pos+=self.WALK_SPEED*0.033;self._clamp();self.move(int(self.x_pos),int(self.y_pos))
            self.walk_steps+=1;self._check_bubble();self._update_bubble()

        # particles
        if self.state==PetState.IDLE and random.random()<0.15:self._emit_particles(2)
        self._update_particles()

        self.update()

    def _check_bubble(self):
        if self.walk_steps>=self.next_bubble_at:
            self._show_bubble();self.state=PetState.IDLE;self.frame_index=0

    def _clamp(self):
        s=QApplication.primaryScreen()
        if s:g=s.availableGeometry();self.x_pos=max(0,min(self.x_pos,g.width()-REAL_W))

    # ── 行为决策 ──

    def _schedule_behavior(self):
        self.behavior_timer.start(random.randint(1000,3000))

    def _decide(self):
        self.behavior_timer.stop()
        # 随机表情
        if self.state==PetState.IDLE and random.random()<0.25:
            expr=random.choice([PetState.HAPPY,PetState.SHY,PetState.THINK,PetState.PRAYER])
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
        elif self.state not in TEMP_EXPRESSIONS:
            self.idle_seconds=0
        else:
            pass

    def _wake(self):
        if self.state==PetState.SLEEP:self.state=PetState.IDLE;self.frame_index=0;self.idle_seconds=0

    # ── 绘制 ──

    def paintEvent(self,event):
        qp=QPainter(self)
        qp.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,True)
        qp.setRenderHint(QPainter.RenderHint.Antialiasing,True)

        frames=self._current_frames()
        if frames and self.frame_index<len(frames):
            img=frames[self.frame_index]
            if not self.facing_right and self.state in(PetState.WALK_LEFT,PetState.WALK_RIGHT):
                img=img.mirrored(True,False)
            qp.drawImage(0,0,img)

        # 佛光粒子
        for p in self.particles:
            a=int(200*p.life/p.max_life)
            s=2+2*p.life/p.max_life
            qp.setBrush(QBrush(QColor(255,200,50,a)))
            qp.setPen(Qt.PenStyle.NoPen)
            qp.drawEllipse(QPointF(p.x-self.x(),p.y-self.y()),s,s)

        qp.end()

    # ── 鼠标 ──

    def _hit_zone(self,pos):
        """返回 pos 所在的点击区域"""
        if HIT_HEAD.contains(pos):return'head'
        for e in HIT_EARS:
            if e.contains(pos):return'ear'
        if HIT_BODY.contains(pos):return'body'
        return None

    def enterEvent(self,e):
        self._hover=True;self.mouse_pos=QCursor.pos();super().enterEvent(e)

    def leaveEvent(self,e):
        self._hover=False;super().leaveEvent(e)

    def mouseMoveEvent(self,e):
        self.mouse_pos=e.globalPosition().toPoint()
        if self._drag:
            np=e.globalPosition()-self._drag_offset
            self.x_pos=np.x();self.y_pos=np.y()
            self.move(int(self.x_pos),int(self.y_pos))
            self._update_bubble()
        super().mouseMoveEvent(e)

    def mousePressEvent(self,e):
        if e.button()==Qt.MouseButton.LeftButton:
            self._drag=True;self._drag_offset=e.position()
            zone=self._hit_zone(e.position())
            if zone=='head':
                self._set_temp_expr(PetState.HAPPY);self._show_bubble()
            elif zone=='ear':
                self._set_temp_expr(PetState.SHY)
            elif zone=='body':
                self._set_temp_expr(PetState.PRAYER)
            else:
                self.state=PetState.WAVE;self.frame_index=0
        super().mousePressEvent(e)

    def mouseReleaseEvent(self,e):
        if e.button()==Qt.MouseButton.LeftButton:
            self._drag=False
            if self.state==PetState.WAVE:self.state=PetState.IDLE;self.frame_index=0
        super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self,e):
        self._show_bubble()
        self.state=PetState.WAVE;self.frame_index=0;self.update()
        super().mouseDoubleClickEvent(e)

    def closeEvent(self,e):
        self._close_bubble();super().closeEvent(e)
