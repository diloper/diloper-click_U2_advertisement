#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Caps Lock 觸發全螢幕截圖工具

功能說明：
1. 監控 Caps Lock 鍵狀態
2. 當 Caps Lock 開啟時顯示半透明全螢幕覆蓋
3. 按住空格鍵並拖曳滑鼠可截取指定區域
4. 自動轉換為 YOLO 格式標註檔案
5. 支援 DPI 感知以獲得正確的螢幕解析度

作者：Train-and-Deploy-YOLO-Models
"""

import tkinter as tk
import threading
import time
import platform
import ctypes
from PIL import ImageGrab
import os
import socket

# 全域變數
start_x, start_y = None, None  # 滑鼠起始和結束位置
is_space_pressed = False  # 空格鍵按下狀態

class CapsLockFullscreenApp:
    """
    Caps Lock 觸發的全螢幕截圖應用程式
    
    功能：
    - 監控 Caps Lock 狀態
    - 提供全螢幕半透明覆蓋
    - 支援拖曳截圖
    - 自動轉換為 YOLO 格式
    """
    
    def __init__(self):
        """
        初始化應用程式
        
        設定：
        - DPI 感知以獲得正確的螢幕解析度
        - 創建全螢幕透明視窗
        - 綁定鍵盤和滑鼠事件
        """
        # 在 Tkinter 主程式初始化前，呼叫 Windows API 讓程式成為 DPI-aware
        # 這樣 winfo_screenwidth() 和 winfo_screenheight() 就會回傳真實解析度
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Windows 8.1 以上
        except AttributeError:
            ctypes.windll.user32.SetProcessDPIAware()       # Windows 7/8
            
        self.root = tk.Tk()
        self.hostname = socket.gethostname()
        print(f"主機名稱: {self.hostname}")
        self.root.overrideredirect(True)  # 移除視窗邊框
        self.window_width = self.root.winfo_screenwidth()
        self.window_height = self.root.winfo_screenheight()


        self.root.geometry(f"{self.window_width}x{self.window_height}+0+0")
        print(f" ({self.window_width}, {self.window_height})")
        self.root.configure(bg="#FFFF00")  # 黃色
        self.root.attributes("-alpha", 0.1)  # 80% 透明度

        self.is_capslock_on = False
        self.running = True

        self.root.bind_all('<Control-c>', self.exit_app)
        self.root.bind_all('<Control-C>', self.exit_app)

        # 綁定空白鍵按下與釋放
        self.root.bind_all('<KeyPress-space>', self.space_pressed)
        self.root.bind_all('<KeyRelease-space>', self.space_released)

        # 綁定滑鼠事件
        self.root.bind("<ButtonPress-1>", self.on_mouse_press)
        self.root.bind("<ButtonRelease-1>", self.on_mouse_release)

        self.monitor_capslock()

    def exit_app(self, event=None):
        self.running = False
        self.root.destroy()

    def space_pressed(self, event=None):
        global is_space_pressed
        is_space_pressed = True

    def space_released(self, event=None):
        global is_space_pressed
        is_space_pressed = False

    def get_capslock_state(self):
        if platform.system() == "Windows":
            hllDll = ctypes.WinDLL("User32.dll")
            VK_CAPITAL = 0x14
            state = hllDll.GetKeyState(VK_CAPITAL)
            return state & 0x0001 != 0
        else:
            return False

    def update_window_state(self):
        if self.is_capslock_on:
            self.space_pressed()
            self.root.attributes("-topmost", True)
            self.root.geometry(f"{self.window_width}x{self.window_height}+0+0")
            self.root.focus_force()
            
        else:
            self.root.attributes("-topmost", False)
            if platform.system() == "Windows":
                hwnd = ctypes.windll.user32.GetForegroundWindow()
                HWND_BOTTOM = 1
                SWP_NOSIZE = 0x0001
                SWP_NOMOVE = 0x0002
                SWP_NOACTIVATE = 0x0010
                # 取得本視窗句柄，改用 FindWindow 或其他方法較準確
                hwnd = ctypes.windll.user32.GetForegroundWindow()
                ctypes.windll.user32.SetWindowPos(hwnd, HWND_BOTTOM, 0, 0, 1, 1, SWP_NOACTIVATE)
                self.space_released()

    def monitor_capslock(self):
        def loop():
            while self.running:
                state = self.get_capslock_state()
                if state != self.is_capslock_on:
                    self.is_capslock_on = state
                    self.update_window_state()
                time.sleep(0.2)

        t = threading.Thread(target=loop, daemon=True)
        t.start()

    def on_mouse_press(self, event):
        global start_x, start_y, is_space_pressed
        if is_space_pressed:
            start_x, start_y = event.x_root, event.y_root
            print(f"滑鼠按下起點: ({start_x}, {start_y})")

    def on_mouse_release(self, event):
        global start_x, start_y, is_space_pressed
        if is_space_pressed and start_x is not None and start_y is not None:
            end_x, end_y = event.x_root, event.y_root
            print(f"滑鼠釋放終點: ({end_x}, {end_y})")
            self.screenshot(start_x, start_y, end_x, end_y)
            start_x, start_y = None, None

    def convert_to_yolo(self, x1, y1, x2, y2, image_width, image_height, window_width, window_height, filename):
        e_x_center = ((x1 + x2) / 2) / window_width
        e_y_center = ((y1 + y2) / 2) / window_height
        e_width = image_width / window_width
        e_height = image_height / window_height

        yolo_line = f"0 {e_x_center:.6f} {e_y_center:.6f} {e_width:.6f} {e_height:.6f}"
        e_filenametxt = filename.replace(".jpg", ".txt")

        with open(e_filenametxt, "w") as f:
            f.write(yolo_line)

        return yolo_line

    def screenshot(self, x1, y1, x2, y2):

        x1, x2 = sorted([x1, x2])
        y1, y2 = sorted([y1, y2])
        width = x2 - x1
        height = y2 - y1

        self.root.attributes('-alpha', 0)  # 完全透明，避免截圖時視窗遮擋
        self.root.update()


        img = ImageGrab.grab(bbox=(x1, y1, x2, y2))
        # img = ImageGrab.grab()
        if not os.path.exists(self.hostname):
            os.makedirs(self.hostname)


        filename = f"screenshot_{x1}_{y1}_{width}x{height}T.jpg"
        filepath = os.path.join(self.hostname, filename)
        img.save(filepath)
        screenshot = ImageGrab.grab()
        e_filenametxt = filepath.replace("T.jpg", ".jpg")
        screenshot.save(e_filenametxt)
        # 轉換成 YOLO 格式座標
        self.convert_to_yolo(x1, y1, x2, y2, width, height, self.window_width, self.window_height, e_filenametxt)

        print(f"已截圖並儲存為 {filepath}")

        self.root.attributes('-alpha', 0.1)  # 恢復透明度
        self.root.update()
    def run(self):
        self.root.mainloop()
if __name__ == "__main__":
    # hostname = os.getcwd()  # 或指定資料夾路徑
    app = CapsLockFullscreenApp()
    app.run()
