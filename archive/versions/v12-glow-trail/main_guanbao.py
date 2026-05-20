"""
馆宝 (GuanBao) - 大同市档案馆桌面伴侣
佛小伴风 · 云冈大佛Q版 · PyQt6 像素桌面宠

启动：python main_guanbao.py
"""

import sys
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QAction, QPixmap, QPainter, QColor

from pet.desktop_pet import GuanBao


def _draw_px(painter, x, y, color):
    painter.fillRect(x, y, 1, 1, color)


def create_buddha_icon():
    """生成托盘图标 (16x16 像素佛小伴)"""
    pm = QPixmap(16, 16)
    pm.fill(QColor(0, 0, 0, 0))
    p = QPainter(pm)

    hair = QColor(0x6B, 0x5B, 0x4F)
    face = QColor(0xD4, 0xC4, 0xA8)
    ear = QColor(0xC4, 0xA5, 0x74)
    eye = QColor(0x2C, 0x18, 0x10)
    gold = QColor(0x8B, 0x69, 0x14)
    red = QColor(0xC0, 0x39, 0x2B)
    blue = QColor(0x4A, 0x90, 0xD9)

    # 螺发
    for x in range(4, 12): _draw_px(p, x, 0, hair)
    for x in range(3, 13): _draw_px(p, x, 1, hair)

    # 耳朵
    _draw_px(p, 2, 3, ear); _draw_px(p, 13, 3, ear)
    _draw_px(p, 1, 4, ear); _draw_px(p, 14, 4, ear)
    _draw_px(p, 1, 5, ear); _draw_px(p, 14, 5, ear)

    # 圆脸
    for y in range(3, 9):
        for x in range(3, 13):
            _draw_px(p, x, y, face)

    # 眼睛
    _draw_px(p, 5, 5, eye); _draw_px(p, 6, 5, eye)
    _draw_px(p, 9, 5, eye); _draw_px(p, 10, 5, eye)

    # 微笑
    for x in range(6, 10): _draw_px(p, x, 7, eye)

    # 璎珞
    for x in range(5, 11): _draw_px(p, x, 9, gold)
    for x in range(5, 11): _draw_px(p, x, 10, gold)

    # 红色档案印
    for x in range(6, 10): _draw_px(p, x, 9, red)

    # 大同蓝飘带
    _draw_px(p, 12, 8, blue); _draw_px(p, 13, 8, blue)

    p.end()
    return QIcon(pm)


class GuanBaoApp:
    """馆宝主应用"""

    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        self.app.setApplicationName("馆宝")

        self.pet = GuanBao()
        self._setup_tray()
        self._connect_signals()

    def _setup_tray(self):
        icon = create_buddha_icon()
        self.tray = QSystemTrayIcon(icon, self.app)
        self.tray.setToolTip('🪷 馆宝 · 云冈大佛 · 大同市档案馆')

        menu = QMenu()
        show_action = QAction('🪷 显示馆宝', self.app)
        show_action.triggered.connect(self._show_pet)
        menu.addAction(show_action)

        menu.addSeparator()

        about_action = QAction('ℹ️ 关于馆宝', self.app)
        about_action.triggered.connect(self._show_about)
        menu.addAction(about_action)

        menu.addSeparator()

        quit_action = QAction('❌ 退出', self.app)
        quit_action.triggered.connect(self._quit)
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

        self.tray.showMessage(
            '🪷 馆宝',
            '阿弥陀佛~ 贫僧从云冈来，\n陪你看档案、护大同记忆！',
            QSystemTrayIcon.MessageIcon.Information,
            4000
        )

    def _connect_signals(self):
        self.pet.mouseDoubleClickEvent = self._on_pet_double_click

    def _on_pet_double_click(self, event):
        from pet.desktop_pet import PetState
        self.pet.state = PetState.WAVE
        self.pet.frame_index = 0
        self.pet._show_bubble()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_pet()

    def _show_pet(self):
        self.pet.show()
        self.tray.showMessage(
            '🪷 馆宝',
            '贫僧在此~ 双击看看档案知识？',
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

    def _show_about(self):
        self.tray.showMessage(
            '🪷 馆宝 v2.0 · 佛小伴风',
            '大同市档案馆桌面伴侣\n\n'
            '原型：云冈石窟第20窟露天大佛\n'
            '风格：佛小伴Q版像素\n'
            '特色：螺发 · 大耳垂 · 璎珞 · 大同蓝飘带\n\n'
            '右键托盘图标查看菜单',
            QSystemTrayIcon.MessageIcon.Information,
            5000
        )

    def _quit(self):
        self.pet.close()
        self.tray.hide()
        self.app.quit()

    def run(self):
        return self.app.exec()


def main():
    if sys.stdout:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if sys.stderr:
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    app = GuanBaoApp()
    sys.exit(app.run())


if __name__ == '__main__':
    main()
