# -*- coding: utf-8 -*-
"""PPT倒计时悬浮窗（统信 UOS / 麒麟 ARM）。

常驻置顶的倒计时悬浮窗：自动检测 WPS / LibreOffice Impress / PowerPoint
等全屏放映，进入演示自动启动倒计时，退出放映自动重置；通过 xrandr
监控显示器变化，接投影仪时自动重启。右键菜单可设置时长、开始/重新开始。

源码恢复说明：原源码文件（8.py）已遗失，本文件于 2026-12-13 从
ppt-countdown-uos.deb（包名 ppt-timer，版本 1.0，arm64，PyInstaller
打包，Python 3.7 + PyQt5）中解包并反编译恢复，仅去除了反编译工具
的注释头与两处反编译伪影（多余的 nonlocal 声明、异常处理展开形式），
逻辑与原包一致。手册中描述的超时中央报警、负数计时等功能不在此
1.0 版源码中，应为后续版本功能，其源码未能恢复。

运行依赖：PyQt5，以及系统工具 wmctrl、xdotool、xprop（x11-utils）、
xrandr（x11-xserver-utils）；需要 X11 会话。
"""

import sys, subprocess, hashlib, os, re
from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QMenu, QAction, QInputDialog
from PyQt5.QtCore import Qt, QTimer, QPoint, QThread, pyqtSignal, QMutex, QMutexLocker
from PyQt5.QtGui import QFont, QCursor

class TopThread(QThread):
    finished = pyqtSignal()

    def __init__(self, win_title, win_id):
        super().__init__()
        self.win_title = win_title
        self.win_id = win_id
        self.mutex = QMutex()
        self.is_running = False

    def run(self):
        locker = QMutexLocker(self.mutex)
        if self.is_running:
            locker.unlock()
            return
        self.is_running = True
        locker.unlock()
        try:
            subprocess.run([
             "wmctrl", "-r", self.win_title, "-b", "remove,above"],
              stdout=(subprocess.DEVNULL),
              stderr=(subprocess.DEVNULL),
              timeout=0.05)
            subprocess.run([
             "wmctrl", "-r", self.win_title, "-b", "add,above,sticky,fullscreen_above,skip_taskbar"],
              stdout=(subprocess.DEVNULL),
              stderr=(subprocess.DEVNULL),
              timeout=0.05)
            subprocess.run([
             "xdotool", "windowraise", str(self.win_id)],
              stdout=(subprocess.DEVNULL),
              stderr=(subprocess.DEVNULL),
              timeout=0.05)
        except:
            pass

        locker = QMutexLocker(self.mutex)
        self.is_running = False
        locker.unlock()
        self.finished.emit()

    def __del__(self):
        self.wait()


class CountdownTimer(QWidget):

    def __init__(self):
        super().__init__()
        self.window_title = "PPT_Timer_Overlay"
        self.setWindowTitle(self.window_title)
        self.DEFAULT_MINUTES = 10
        self.initial_seconds = self.DEFAULT_MINUTES * 60
        self.current_seconds = self.initial_seconds
        self.is_running = False
        self.ppt_running = False
        self.in_show = False
        self.last_hash = None
        self.top_thread = None
        self.initUI()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)
        self.timer.start(1000)
        self.top_timer = QTimer(self)
        self.top_timer.timeout.connect(self.force_on_top)
        self.top_timer.start(200)
        self.check_timer = QTimer(self)
        self.check_timer.timeout.connect(self.check_ppt_fullscreen)
        self.check_timer.start(500)
        self.display_monitor_timer = QTimer(self)
        self.display_monitor_timer.timeout.connect(self.monitor_display_state)
        self.display_monitor_timer.start(500)
        self.drag_pos = QPoint()

    def initUI(self):
        self.setObjectName("TimerMainWidget")
        flags = Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus | Qt.Tool | Qt.BypassWindowManagerHint
        self.setWindowFlags(flags)
        self.setFocusPolicy(Qt.NoFocus)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_X11DoNotAcceptFocus, True)
        screen = QApplication.primaryScreen().geometry()
        WINDOW_WIDTH = 220
        WINDOW_HEIGHT = 70
        MARGIN = 20
        self.setGeometry(screen.width() - WINDOW_WIDTH - MARGIN, MARGIN, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setStyleSheet('\n            /* 主窗口样式 */\n            QWidget#TimerMainWidget {\n                background-color: #000000;  /* 纯黑背景 */\n                border: 3px solid #FFFFFF;  /* 3px白色实线边框 */\n                border-radius: 8px;\n            }\n            \n            /* 字体通用设置 */\n            QWidget {\n                font-family: "Source Han Sans SC", Arial, sans-serif;\n            }\n\n            /* 右键菜单样式 - 增强兼容性 */\n            QMenu {\n                background-color: #2D2D2D; /* 深灰色背景，避免纯黑看不清 */\n                border: 1px solid #666666; /* 细灰边框 */\n                color: #FFFFFF;            /* 白色文字 */\n                padding: 4px;\n                border-radius: 4px;\n            }\n            \n            /* 菜单项样式 */\n            QMenu::item {\n                padding: 6px 24px;         /* 增加点击区域 */\n                background-color: transparent;\n                border-radius: 3px;\n            }\n            \n            /* 菜单项选中/悬停样式 */\n            QMenu::item:selected {\n                background-color: #0078D7; /* 标准高亮蓝 */\n                color: #FFFFFF;\n            }\n            \n            /* 分割线样式 */\n            QMenu::separator {\n                height: 1px;\n                background: #666666;\n                margin: 4px 0px;\n            }\n        ')
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setFont(QFont("Source Han Sans SC", 44, QFont.Bold))
        self.label.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.label.setFocusPolicy(Qt.NoFocus)
        self.label.setStyleSheet("color: #00FFFF; background-color: transparent;")
        self.create_context_menu()
        self.setMouseTracking(True)
        self.label.mousePressEvent = self.start_move
        self.label.mouseMoveEvent = self.on_move
        self.update_display()
        self.show()
        self.raise_()
        QTimer.singleShot(100, self.force_on_top)

    def create_context_menu(self):
        self.context_menu = QMenu(self)
        self.start_action = QAction("开始倒计时", self)
        self.start_action.triggered.connect(self.start)
        self.context_menu.addAction(self.start_action)
        self.restart_action = QAction("重新开始倒计时", self)
        self.restart_action.triggered.connect(self.restart)
        self.context_menu.addAction(self.restart_action)
        self.set_minutes_action = QAction("设置倒计时时长", self)
        self.set_minutes_action.triggered.connect(self.set_minutes)
        self.context_menu.addAction(self.set_minutes_action)
        self.context_menu.addSeparator()
        self.exit_action = QAction("退出", self)
        self.exit_action.triggered.connect(self.exit_app)
        self.context_menu.addAction(self.exit_action)

    def contextMenuEvent(self, event):
        self.context_menu.exec_(QCursor.pos())

    def start_move(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def on_move(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_pos)
            event.accept()

    def get_display_hash(self):
        try:
            out = subprocess.check_output([
             "xrandr", "--current"],
              stderr=(subprocess.DEVNULL))
            return hashlib.md5(out).hexdigest()
        except Exception:
            return

    def monitor_display_state(self):
        current_hash = self.get_display_hash()
        if self.last_hash is None:
            self.last_hash = current_hash
            return
        if current_hash != self.last_hash and not self.in_show:
            self.in_show = True
            self.restart()
        else:
            if current_hash == self.last_hash:
                if self.in_show:
                    self.in_show = False
                    self.reset()
            self.last_hash = current_hash

    def force_on_top(self):
        """修复置顶逻辑：移除activateWindow，正确管理线程"""
        try:
            self.raise_()
            current_flags = self.windowFlags()
            if not current_flags & Qt.WindowStaysOnTopHint:
                self.setWindowFlags(current_flags | Qt.WindowStaysOnTopHint)
                self.show()
            win_id = self.winId().__int__()
            if self.top_thread:
                if self.top_thread.isRunning():
                    self.top_thread.wait(100)
            self.top_thread = TopThread(self.window_title, win_id)
            self.top_thread.finished.connect(self.on_top_thread_finished)
            self.top_thread.start()
        except Exception:
            pass

    def on_top_thread_finished(self):
        """置顶线程结束后清理"""
        if self.top_thread:
            self.top_thread.wait()
            self.top_thread.deleteLater()
            self.top_thread = None

    def update_display(self):
        (m, s) = divmod(self.current_seconds, 60)
        self.label.setText(f"{m:02d}:{s:02d}")
        if self.current_seconds < 60:
            self.label.setStyleSheet("QLabel { color: #FF3333; font-weight: bold; background-color: transparent; }")
        else:
            self.label.setStyleSheet("QLabel { color: #00FFFF; font-weight: bold; background-color: transparent; }")

    def start(self):
        """手动开始倒计时"""
        if not self.is_running:
            self.is_running = True
            print(f"手动启动倒计时，剩余时间：{self.current_seconds}秒")

    def restart(self):
        """重新开始倒计时"""
        self.current_seconds = self.initial_seconds
        self.is_running = True
        self.label.setStyleSheet("QLabel { color: #00FFFF; font-weight: bold; background-color: transparent; }")
        self.update_display()
        print(f"重启倒计时，初始时间：{self.initial_seconds}秒")

    def reset(self):
        """重置倒计时"""
        self.is_running = False
        self.current_seconds = self.initial_seconds
        self.update_display()
        print("重置倒计时")

    def set_minutes(self):
        (minutes, ok) = QInputDialog.getInt(self,
          "设置倒计时",
          "请输入倒计时分钟数：",
          min=1,
          value=(self.DEFAULT_MINUTES))
        if ok:
            self.DEFAULT_MINUTES = minutes
            self.initial_seconds = minutes * 60
            self.reset()
            print(f"设置倒计时时长为：{minutes}分钟")

    def update_timer(self):
        """倒计时核心逻辑"""
        if self.is_running and self.current_seconds > 0:
            self.current_seconds -= 1
            self.update_display()
        elif self.current_seconds <= 0:
            self.is_running = False
            self.label.setStyleSheet("QLabel { color: #FF3333; font-weight: bold; background-color: transparent; }")
            print("倒计时结束")

    def check_ppt_fullscreen(self):
        """PPT全屏检测逻辑"""
        try:
            win_id = subprocess.check_output([
             "xprop", "-root", "_NET_ACTIVE_WINDOW"]).decode().split()[-1].strip()
            if win_id == "0x0":
                return
            state_output = subprocess.check_output([
             "xprop", "-id", win_id, "_NET_WM_STATE"],
              stderr=(subprocess.DEVNULL)).decode().lower()
            is_fullscreen = "fullscreen" in state_output
            wm_class_output = subprocess.check_output([
             "xprop", "-id", win_id, "WM_CLASS"],
              stderr=(subprocess.DEVNULL)).decode().lower()
            ppt_keywords = [
             "impress","wps","wpp","powerpnt","libreoffice",
             "ppt","pptx","microsoft powerpoint","office"]
            is_ppt_window = any((keyword in wm_class_output for keyword in ppt_keywords))
            if not (is_fullscreen and is_ppt_window):
                all_windows = subprocess.check_output([
                 "wmctrl", "-lG"],
                  stderr=(subprocess.DEVNULL)).decode().splitlines()
                screen = QApplication.primaryScreen().geometry()
                for win in all_windows:
                    parts = re.split("\\s+", (win.strip()), maxsplit=9)
                    if len(parts) >= 9:
                        win_id_full = parts[0]
                        x = int(parts[2])
                        y = int(parts[3])
                        width = int(parts[4])
                        height = int(parts[5])
                        if x == 0:
                            if y == 0:
                                if width == screen.width():
                                    if height == screen.height():
                                        try:
                                            win_class = subprocess.check_output([
                                             "xprop", "-id", win_id_full, "WM_CLASS"],
                                              stderr=(subprocess.DEVNULL)).decode().lower()
                                            if any((keyword in win_class for keyword in ppt_keywords)):
                                                is_ppt_window = True
                                                is_fullscreen = True
                                                win_id = win_id_full
                                                break
                                        except:
                                            continue

            if is_fullscreen and is_ppt_window:
                self.force_on_top()
                if not self.ppt_running:
                    self.ppt_running = True
                    self.is_running = True
                    print(f"检测到PPT全屏（窗口ID：{win_id}），自动启动倒计时")
            elif self.ppt_running:
                self.ppt_running = False
                self.is_running = False
                self.current_seconds = self.initial_seconds
                self.update_display()
                print("PPT退出全屏，停止并重置倒计时")
        except Exception as e:
            print(f"PPT检测异常：{str(e)}")

    def exit_app(self):
        """退出时确保所有线程正常结束"""
        self.timer.stop()
        self.top_timer.stop()
        self.check_timer.stop()
        self.display_monitor_timer.stop()
        if self.top_thread:
            if self.top_thread.isRunning():
                self.top_thread.wait(500)
        self.close()
        QApplication.quit()

    def closeEvent(self, event):
        self.exit_app()
        event.accept()


if __name__ == "__main__":
    os.environ["QT_QPA_PLATFORM"] = "xcb"
    os.environ["QT_X11_NO_MITSHM"] = "1"
    os.environ["QT_STYLE_OVERRIDE"] = "fusion"
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    app.setAttribute(Qt.AA_X11InitThreads)
    timer = CountdownTimer()
    sys.exit(app.exec_())
