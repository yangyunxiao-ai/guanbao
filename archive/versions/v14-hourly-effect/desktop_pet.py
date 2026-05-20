"""
馆宝桌宠核心 V9 — 巡游宣传版
不停走动 + 档案知识 + 大同文化 + 全交互
"""
import math, random, time
from PyQt6.QtWidgets import QWidget, QApplication
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import QPainter, QCursor, QColor, QBrush, QAction
from PyQt6.QtWidgets import QMenu

from assets.pet_sprites import generate_all_sprites, REAL_W, REAL_H, ROBE_PALETTES, CURRENT_PALETTE
from assets.law_tips import get_random_tip


class PetState:
    IDLE='idle';WALK_LEFT='walk_left';WALK_RIGHT='walk_right'
    LOOK_LEFT='look_left';LOOK_RIGHT='look_right'
    WAVE='wave';SLEEP='sleep';BOUNCE='bounce'
    HAPPY='happy';SURPRISED='surprised';SHY='shy'
    THINK='think';ANGRY='angry';PRAYER='prayer'

TEMP_EXPRESSIONS={PetState.HAPPY,PetState.SURPRISED,PetState.SHY,PetState.THINK,PetState.ANGRY,PetState.PRAYER}

HIT_HEAD=QRectF(18,4,60,52)
HIT_EARS=(QRectF(6,9,16,30),QRectF(74,9,16,30))
HIT_BODY=QRectF(26,58,44,30)


class Sound:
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


class Particle:
    __slots__=('x','y','vx','vy','life','max_life')
    def __init__(self,cx,cy):
        self.x=cx+random.uniform(-15,15);self.y=cy
        self.vx=random.uniform(-0.3,0.3);self.vy=random.uniform(-0.6,-0.2)
        self.max_life=random.randint(40,80);self.life=self.max_life

class GlowTrail:
    """V12 光晕拖尾粒子"""
    __slots__=('x','y','life','max_life','size')
    def __init__(self,x,y):
        self.x=x;self.y=y;self.max_life=random.randint(90,180);self.life=self.max_life
        self.size=random.uniform(1.5,3.5)

class LotusPrint:
    """V13 莲花足迹"""
    __slots__=('x','y','life','max_life')
    def __init__(self,x,y):
        self.x=x;self.y=y;self.max_life=120;self.life=self.max_life


class GuanBao(QWidget):
    WALK_SPEED=50
    TEMP_EXPR_DURATION=2800
    BUBBLE_DURATION=6000
    MAX_IDLE=5  # 最多空闲5秒就开始走动
    WALK_PAUSE=(8,15)  # 走8-15步停一下
    BUBBLE_STEPS=(5,10)  # 每5-10步冒泡

    def __init__(self):
        super().__init__()
        self.sprites=generate_all_sprites()
        self.state=PetState.IDLE;self.frame_index=0;self.facing_right=True
        self.prev_state=None;self._init_position()
        self.robe_color='大红'  # 当前袈裟颜色

        self.walk_steps=0;self.pause_goal=random.randint(*self.WALK_PAUSE)
        self.next_bubble_at=random.randint(*self.BUBBLE_STEPS)
        self.current_bubble=None;self.idle_seconds=0
        self._total_walked=0
        self.avoiding=False;self.restore_pos=None  # 智能避让
        self._last_hour=-1  # V14 整点记录
        self._hourly_restore=None  # 整点特效前的位置

        self.particles=[];self.glow_trails=[];self.lotus_prints=[]  # V12/V13
        self._drag=False;self._drag_offset=QPointF()
        self.mouse_pos=QCursor.pos();self._hover=False

        # timers
        self.anim_timer=QTimer(self);self.anim_timer.timeout.connect(self._anim);self.anim_timer.start(33)
        self.idle_timer=QTimer(self);self.idle_timer.timeout.connect(self._idle_tick);self.idle_timer.start(1000)
        self.avoid_timer=QTimer(self);self.avoid_timer.timeout.connect(self._smart_avoid);self.avoid_timer.start(3000)
        self.hourly_timer=QTimer(self);self.hourly_timer.timeout.connect(self._check_hourly);self.hourly_timer.start(15000)  # V14 整点检测
        self.expr_timer=QTimer(self);self.expr_timer.setSingleShot(True);self.expr_timer.timeout.connect(self._end_expr)

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint|Qt.WindowType.WindowStaysOnTopHint|Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(REAL_W,REAL_H)
        self.setMouseTracking(True)
        self.show()

        self._start_roam()

    def _init_position(self):
        s=QApplication.primaryScreen()
        if s:g=s.availableGeometry();self.x_pos=g.width()-REAL_W-50;self.y_pos=g.height()-REAL_H-60
        else:self.x_pos,self.y_pos=500,600
        self.move(int(self.x_pos),int(self.y_pos))

    def _start_roam(self):
        """V9: 启动后立即开始巡游"""
        QTimer.singleShot(500,lambda:Sound.startup())
        self._start_walking()

    def _get_mood(self):
        """V15 心情：早/午/晚不同"""
        import datetime
        h=datetime.datetime.now().hour
        if 6<=h<9:return'morning'
        if 13<=h<15:return'afternoon'
        if 20<=h<23:return'evening'
        return'normal'

    def _mood_speed(self):
        mood=self._get_mood()
        if mood=='morning':return self.WALK_SPEED*1.3  # 轻快
        if mood=='afternoon':return self.WALK_SPEED*0.6  # 慵懒
        return self.WALK_SPEED

    def _mood_pause(self):
        mood=self._get_mood()
        if mood=='morning':return(5,10)  # 少停
        if mood=='afternoon':return(12,20)  # 多停
        return self.WALK_PAUSE

    def _mood_exprs(self):
        mood=self._get_mood()
        if mood=='morning':return[PetState.HAPPY,PetState.BOUNCE,PetState.HAPPY]
        if mood=='afternoon':return[PetState.SLEEP,PetState.THINK,PetState.IDLE]
        if mood=='evening':return[PetState.PRAYER,PetState.SHY,PetState.THINK]
        return[PetState.HAPPY,PetState.SHY,PetState.THINK,PetState.PRAYER,PetState.BOUNCE]

    def _start_walking(self):
        """开始走动"""
        self.pause_goal=random.randint(*self._mood_pause())
        self.walk_steps=0
        self.next_bubble_at=random.randint(*self.BUBBLE_STEPS)
        # 决定方向
        s=QApplication.primaryScreen()
        if s:
            g=s.availableGeometry()
            if self.x_pos<g.width()*0.3:
                self.state=PetState.WALK_RIGHT;self.facing_right=True
            elif self.x_pos>g.width()*0.7:
                self.state=PetState.WALK_LEFT;self.facing_right=False
            else:
                if random.random()<0.5:
                    self.state=PetState.WALK_RIGHT;self.facing_right=True
                else:
                    self.state=PetState.WALK_LEFT;self.facing_right=False
        self.frame_index=0;self.idle_seconds=0
        """开始走动"""
        self.pause_goal=random.randint(*self.WALK_PAUSE)
        self.walk_steps=0
        self.next_bubble_at=random.randint(*self.BUBBLE_STEPS)
        # 决定方向
        s=QApplication.primaryScreen()
        if s:
            g=s.availableGeometry()
            if self.x_pos<g.width()*0.3:
                self.state=PetState.WALK_RIGHT;self.facing_right=True
            elif self.x_pos>g.width()*0.7:
                self.state=PetState.WALK_LEFT;self.facing_right=False
            else:
                if random.random()<0.5:
                    self.state=PetState.WALK_RIGHT;self.facing_right=True
                else:
                    self.state=PetState.WALK_LEFT;self.facing_right=False
        self.frame_index=0;self.idle_seconds=0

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
        self.next_bubble_at=self.walk_steps+random.randint(*self.BUBBLE_STEPS)

    def _close_bubble(self):
        if self.current_bubble:
            try:self.current_bubble.close()
            except:pass;self.current_bubble=None

    def _update_bubble(self):
        if self.current_bubble:
            try:self.current_bubble.update_pet_pos((int(self.x_pos),int(self.y_pos)))
            except:pass

    # ── 粒子 ──

    def _check_hourly(self):
        """V14 整点报时特效"""
        import datetime
        now=datetime.datetime.now()
        if self.avoiding:return
        if now.minute==0 and now.second<30 and now.hour!=self._last_hour:
            self._last_hour=now.hour
            self._hourly_restore=(self.x_pos,self.y_pos,self.state)
            # 飞向屏幕中央
            s=QApplication.primaryScreen()
            if s:
                g=s.availableGeometry()
                self.x_pos,self.y_pos=g.width()//2-REAL_W//2,g.height()//2-REAL_H//2-30
                self.move(int(self.x_pos),int(self.y_pos))
            self.state=PetState.BOUNCE;self.frame_index=0
            self._show_hourly_bubble(now.hour)
            Sound.startup()
            QTimer.singleShot(5000,self._end_hourly)

    def _show_hourly_bubble(self,hour):
        self._close_bubble()
        try:
            from pet.bubble import BubbleWidget
            tip=f'🪷 阿弥陀佛\n现在时间：{hour}点整\n阿弥陀佛，善哉善哉 🙏'
            bubble=BubbleWidget(tip,(int(self.x_pos),int(self.y_pos)))
            bubble.show_bubble(5000)
            self.current_bubble=bubble
        except:pass

    def _end_hourly(self):
        if self._hourly_restore:
            self.x_pos,self.y_pos,self.state=self._hourly_restore
            self._hourly_restore=None
            self.move(int(self.x_pos),int(self.y_pos))
            self._update_bubble()
            self._close_bubble()
            self._start_walking()

    def _smart_avoid(self):
        """V10: 检测前台全屏窗口，自动避让"""
        try:
            import win32gui,win32con
            hwnd=win32gui.GetForegroundWindow()
            if not hwnd:return
            # 窗口矩形
            r=win32gui.GetWindowRect(hwnd)
            ww,wh=r[2]-r[0],r[3]-r[1]
            s=QApplication.primaryScreen()
            if not s:return
            g=s.availableGeometry();sw,sh=g.width(),g.height()
            # 判断全屏/最大化（占屏幕>85%）
            is_full=ww>=sw*0.85 and wh>=sh*0.85 and hwnd!=int(self.winId())
            if is_full and not self.avoiding:
                # 开始避让
                self.restore_pos=(self.x_pos,self.y_pos)
                self.avoiding=True
                # 躲到右上角
                if self.state in(PetState.WALK_LEFT,PetState.WALK_RIGHT):
                    self.state=PetState.IDLE;self.frame_index=0
                self.x_pos,self.y_pos=g.width()-REAL_W-5,5
                self.move(int(self.x_pos),int(self.y_pos))
                self._update_bubble()
            elif not is_full and self.avoiding:
                # 恢复
                self.avoiding=False
                if self.restore_pos:
                    self.x_pos,self.y_pos=self.restore_pos
                    self.restore_pos=None
                else:
                    self._init_position()
                self.move(int(self.x_pos),int(self.y_pos))
                self._update_bubble()
                self._start_walking()
        except:pass

    def _emit_particles(self,count=2):
        cx=self.x()+REAL_W//2;cy=self.y()+20
        for _ in range(count):self.particles.append(Particle(cx,cy))

    def _update_trails(self):
        """V12 光晕拖尾衰减"""
        n=[]
        for t in self.glow_trails:
            t.life-=1
            if t.life>0:n.append(t)
        self.glow_trails=n

    def _update_lotus_prints(self):
        """V13 莲花足迹衰减"""
        n=[]
        for p in self.lotus_prints:
            p.life-=1
            if p.life>0:n.append(p)
        self.lotus_prints=n

    # ── 动画 ──

    def _current_frames(self):
        return self.sprites.get(self.state,self.sprites['idle'])

    def _anim(self):
        frames=self._current_frames()
        if len(frames)>1:
            self.frame_index=(self.frame_index+1)%len(frames)

        # 走动
        if self.state==PetState.WALK_LEFT:
            self.x_pos-=self._mood_speed()*0.033
            self.move(int(self.x_pos),int(self.y_pos))
            self.walk_steps+=1;self._total_walked+=1
            self._update_bubble()
            if random.random()<0.5:self.glow_trails.append(GlowTrail(self.x_pos+REAL_W//2,self.y_pos+REAL_H-30))
            # V13 莲花足迹
            if self.walk_steps%4==0:self.lotus_prints.append(LotusPrint(self.x_pos+REAL_W//2,self.y_pos+REAL_H-10))
        elif self.state==PetState.WALK_RIGHT:
            self.x_pos+=self._mood_speed()*0.033
            self.move(int(self.x_pos),int(self.y_pos))
            self.walk_steps+=1;self._total_walked+=1
            self._update_bubble()
            if random.random()<0.5:self.glow_trails.append(GlowTrail(self.x_pos+REAL_W//2,self.y_pos+REAL_H-30))
            if self.walk_steps%4==0:self.lotus_prints.append(LotusPrint(self.x_pos+REAL_W//2,self.y_pos+REAL_H-10))

        # 气泡触发
        if self.state in(PetState.WALK_LEFT,PetState.WALK_RIGHT) and self.walk_steps>=self.next_bubble_at:
            self._show_bubble()

        # 走到暂停点→idle
        if self.state in(PetState.WALK_LEFT,PetState.WALK_RIGHT) and self.walk_steps>=self.pause_goal:
            self.state=PetState.IDLE;self.frame_index=0;self.idle_seconds=0

        # idle呼吸莲花
        if self.state==PetState.IDLE:
            self.lotus_phase=getattr(self,'lotus_phase',0)+0.05
            self.lotus_breath=(math.sin(self.lotus_phase)+1)/2

        # 粒子
        if self.state==PetState.IDLE and random.random()<0.12:self._emit_particles(1)

        self._update_particles()
        self._update_trails()
        self._update_lotus_prints()

        # 边界碰撞转向
        self._clamp()

        self.update()

    def _clamp(self):
        s=QApplication.primaryScreen()
        if s:
            g=s.availableGeometry()
            # 到边界自动转向
            if self.x_pos<=5 and self.state==PetState.WALK_LEFT:
                self.state=PetState.WALK_RIGHT;self.facing_right=True
                self.walk_steps=0;self.pause_goal=random.randint(*self.WALK_PAUSE)
            elif self.x_pos>=g.width()-REAL_W-5 and self.state==PetState.WALK_RIGHT:
                self.state=PetState.WALK_LEFT;self.facing_right=False
                self.walk_steps=0;self.pause_goal=random.randint(*self.WALK_PAUSE)
            self.x_pos=max(0,min(self.x_pos,g.width()-REAL_W))

    # ── 空闲定时 ──

    def _idle_tick(self):
        if self.avoiding:return  # 避让期间不做动作
        if self.state==PetState.IDLE:
            self.idle_seconds+=1
            # V9核心：idle超过MAX_IDLE秒就开始走动
            if self.idle_seconds>=self.MAX_IDLE:
                self._start_walking()
        elif self.state not in TEMP_EXPRESSIONS:
            self.idle_seconds=0
        # 随机表情（走路时也可能触发）
        if self.state==PetState.IDLE and random.random()<0.35 and self.idle_seconds>2:
            expr=random.choice(self._mood_exprs())
            if expr==PetState.BOUNCE:
                self.state=expr;self.frame_index=0
                QTimer.singleShot(1200,lambda:[setattr(self,'state',PetState.IDLE),setattr(self,'frame_index',0)])
            elif expr==PetState.SLEEP:
                self.state=expr;self.frame_index=0
                QTimer.singleShot(1500,lambda:[setattr(self,'state',PetState.IDLE),setattr(self,'frame_index',0)])
            else:
                self._set_temp_expr(expr)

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

        # V12 光晕拖尾
        for t in self.glow_trails:
            a=int(120*t.life/t.max_life)
            qp.setBrush(QBrush(QColor(255,200,80,a)))
            qp.setPen(Qt.PenStyle.NoPen)
            qp.drawEllipse(QPointF(t.x-self.x(),t.y-self.y()),t.size,t.size)

        # V13 莲花足迹
        for lp in self.lotus_prints:
            a=int(160*lp.life/lp.max_life)
            progress=1-lp.life/lp.max_life  # 0→1
            px,py=lp.x-self.x(),lp.y-self.y()
            # 绽放大小：从2到8像素
            rs=2+6*min(progress*2,1)
            # 外圈花瓣（浅粉）
            qp.setBrush(QBrush(QColor(0xFF,0xCC,0xDD,a)))
            qp.setPen(Qt.PenStyle.NoPen)
            for i in range(5):
                angle=math.radians(i*72)
                qp.drawEllipse(QPointF(px+math.cos(angle)*rs*0.7,py+math.sin(angle)*rs*0.7),rs*0.6,rs*0.6)
            # 花心
            qp.setBrush(QBrush(QColor(0xFF,0xFF,0x80,a)))
            qp.drawEllipse(QPointF(px,py),rs*0.35,rs*0.35)

        # V16 念珠
        if self.state==PetState.PRAYER:
            self._draw_beads(qp)

        qp.end()

    def _draw_beads(self,qp):
        """V16 念珠"""
        cx,cy=REAL_W//2,REAL_H//2+44
        bead_r=2.5;count=12;radius_=9
        for i in range(count):
            angle=math.radians(-120+i*240/(count-1))
            bx=cx+math.cos(angle)*radius_
            by=cy+math.sin(angle)*radius_
            a=180+int(75*math.sin(time.time()*4+i*0.5))
            qp.setBrush(QBrush(QColor(0x8B,0x45,0x13,a)))
            qp.setPen(Qt.PenStyle.NoPen)
            qp.drawEllipse(QPointF(bx,by),bead_r,bead_r)
        # 拇指拨珠的微动光环
        t2=time.time()*3
        glow_i=int(t2)%count
        angle_g=math.radians(-120+glow_i*240/(count-1))
        gx=cx+math.cos(angle_g)*radius_;gy=cy+math.sin(angle_g)*radius_
        qp.setBrush(QBrush(QColor(0xFF,0xCC,0x00,150)))
        qp.drawEllipse(QPointF(gx,gy),4,4)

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
        elif e.button()==Qt.MouseButton.RightButton:
            self._show_context_menu(e.globalPosition().toPoint())
        super().mousePressEvent(e)

    def mouseReleaseEvent(self,e):
        if e.button()==Qt.MouseButton.LeftButton:
            self._drag=False
            if self.state==PetState.WAVE:
                self.state=PetState.IDLE;self.frame_index=0;self.idle_seconds=0
        super().mouseReleaseEvent(e)

    def mouseDoubleClickEvent(self,e):
        self._show_bubble();Sound.happy_chime()
        self.state=PetState.WAVE;self.frame_index=0;self.update()
        super().mouseDoubleClickEvent(e)

    def _show_context_menu(self,pos):
        menu=QMenu(self)
        menu.setStyleSheet("QMenu{background:#FFF8F0;border:2px solid #F0BB22;border-radius:8px;padding:4px;}QMenu::item{padding:6px 20px;font-size:13px;}QMenu::item:selected{background:#FFE0B0;}")
        robe_menu=menu.addMenu('🎭 换袈裟')
        for name in ROBE_PALETTES:
            action=QAction(f'  {name}',self)
            if name==self.robe_color:
                action.setText(f'✅ {name}')
            action.triggered.connect(lambda _,n=name:self._switch_robe(n))
            robe_menu.addAction(action)
        try:menu.exec(pos)
        except:pass

    def _switch_robe(self,name):
        if name==self.robe_color:return
        self.robe_color=name
        import assets.pet_sprites as sp
        sp.CURRENT_PALETTE=name
        self.sprites=generate_all_sprites()
        self._set_temp_expr(PetState.HAPPY)
        Sound.happy_chime()

    def closeEvent(self,e):
        self._close_bubble();super().closeEvent(e)
