#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Caps Lock 觸發的全螢幕截圖與 YOLO 標註工具

功能說明：
1. 監控 Caps Lock 鍵狀態來切換截圖模式
2. 使用 tkinter 創建全螢幕透明覆蓋視窗
3. 拖曳滑鼠截取指定區域並自動產生 YOLO 格式標註
4. 自動將視窗最小化以避免干擾截圖
5. 支援切換輸入法為英文以確保快捷鍵正常運作

作者：Train-and-Deploy-YOLO-Models
"""

import tkinter as tk
from PIL import Image, ImageTk, ImageDraw ,ImageGrab
import win32api
import win32con
import win32gui
import win32process
import psutil
import keyboard
import threading
import time
import pyautogui

# 獲取螢幕解析度
width, height = pyautogui.size()
print(width, height)



# def caps_lock_is_on():
    # return win32api.GetKeyState(win32con.VK_CAPITAL) & 1

# def check_caps_lock():
    # prev_state = caps_lock_is_on()
    # while True:
        # current_state = caps_lock_is_on()
        # if current_state and not prev_state:
            # print("Caps Lock 已開啟！")  # 或用其他方式觸發 callback
        # prev_state = current_state
        # time.sleep(0.1)

# thread = threading.Thread(target=check_caps_lock, daemon=True)
# thread.start()





def get_active_window_info(): 
    hwnd = win32gui.GetForegroundWindow()
    if hwnd:
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
        try:
            proc = psutil.Process(pid)
            exe_name = proc.name()
        except Exception:
            exe_name = "Unknown"
        window_title = win32gui.GetWindowText(hwnd)
        return pid, exe_name, window_title
    return None, None, None


def set_input_language(language_code):
    hwnd = win32gui.GetForegroundWindow()
    hkl = win32api.LoadKeyboardLayout(language_code, win32con.KLF_ACTIVATE)
    win32api.SendMessage(hwnd, win32con.WM_INPUTLANGCHANGEREQUEST, 0, hkl)

# 切換到英文輸入法,避免空白鍵space無法正常使用 
set_input_language('00000409')
# pid, exe_name, window_title = get_active_window_info()
# print(f"PID: {pid}, 程式名稱: {exe_name}, 視窗標題: {window_title}")
root = tk.Tk()
window_width = root.winfo_screenwidth()
window_height = root.winfo_screenheight()
print(f"螢幕寬度: {window_width}, 螢幕高度: {window_height}")
# window_width = 800
# window_height = 600

screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
TRANSPARENT_COLOR = 'gray'

root.overrideredirect(True)  # 去除視窗邊框
# root.wm_attributes('-transparentcolor', TRANSPARENT_COLOR)
root.wm_attributes('-topmost', True)  # 視窗永遠在最上層
root.attributes('-alpha', 0.2)  # 50% 透明度
canvas = tk.Canvas(root, width=window_width, height=window_height, bg=TRANSPARENT_COLOR, highlightthickness=0)


canvas.pack()

pressed = False


start_x, start_y = None, None
is_space_pressed = False
press_show=False
release_show=False
def on_space_press(event):
    global is_space_pressed, press_show, release_show
    if event.keysym == 'Caps_Lock':
        is_space_pressed = True
        if not press_show:
            print("空格鍵按下，準備截圖 (拖曳滑鼠並釋放)")
            press_show = True
            release_show = False

def on_space_release(event):
    global is_space_pressed, press_show, release_show
    if event.keysym == 'Caps_Lock':
        is_space_pressed = False
        if not release_show:
            print("空格鍵放開 (截圖模式已退出)")
            press_show = False
            release_show = True

def on_mouse_press(event):
    global start_x, start_y
    if is_space_pressed:
        start_x, start_y = event.x_root, event.y_root
        print(f"滑鼠按下起點: ({start_x}, {start_y})")
def convert_to_yolo(x1, y1, x2, y2,image_width,image_height, window_width, window_height, filename):
    # 計算 YOLO 格式的座標
    e_x_center = ((x1 + x2) / 2) / window_width
    e_y_center = ((y1 + y2) / 2) / window_height
    e_width = image_width / window_width
    e_height = image_height / window_height

    # YOLO 格式：class_id x_center y_center width height
    # 這裡 class_id 假設為 0
    yolo_line = f"0 {e_x_center:.6f} {e_y_center:.6f} {e_width:.6f} {e_height:.6f}"

    # 產生對應的 .txt 檔名
    e_filenametxt = filename.replace(".jpg", ".txt")

    # 寫入檔案
    with open(e_filenametxt, "w") as f:
        f.write(yolo_line)

    return yolo_line


def on_mouse_release(event):
    global start_x, start_y
    if is_space_pressed and start_x is not None and start_y is not None:
        end_x, end_y = event.x_root, event.y_root
        print(f"滑鼠釋放終點: ({end_x}, {end_y})")
        screenshot(start_x, start_y, end_x, end_y)
        start_x, start_y = None, None

def screenshot(x1, y1, x2, y2):
    global hostname
    x1, x2 = sorted([x1, x2])
    y1, y2 = sorted([y1, y2])
    # if abs(x2 - x1) < 10 or abs(y2 - y1) < 10:
        # print("截圖區域太小，忽略")
        # return
    width = abs(x1- x2)
    height = abs(y1 - y2)
    root.attributes('-alpha', 0)  # 0% 透明度
    root.update()  # 強制立即更新視窗狀態
    img = ImageGrab.grab(bbox=(x1, y1, x2, y2))
    #img = ImageGrab.grab(bbox=(444, 1028, 501, 1067))
    # 全螢幕截圖

    filename = f"screenshot_{x1}_{y1}_{width}x{height}T.jpg"
    filepath = os.path.join(hostname, filename)
    img.save(filepath)
    screenshot = ImageGrab.grab()
    e_filenametxt = filepath.replace("T.jpg", ".jpg")
    screenshot.save(e_filenametxt)
# 邊界框中心點 x 座標（相對於圖片寬度的比例）
# 邊界框中心點 y 座標（相對於圖片高度的比例）
# 邊界框寬度（相對於圖片寬度的比例）
# 邊界框高度（相對於圖片高度的比例）window_width  window_height 
    # e_x_center=((x1 + x2)/2)/window_width    
    # e_y_center=((y1 + y2)/2)/window_height
    # e_width=width/window_width   
    # e_height=height/window_height
    # e_filenametxt = filename.replace(".jpg", ".txt")
    convert_to_yolo(x1, y1, x2,y2,width,height, window_width, window_height, filepath)
    print(f"已截圖並儲存為 {filename}")
    root.attributes('-alpha', 0.2)  # 0% 透明度
    root.update()  # 強制立即更新視窗狀態
def quit_app(event):
    print("Ctrl+C detected, quitting...")
    root.quit()  # 或 root.destroy()


# root = tk.Tk()
# canvas = tk.Canvas(root, width=800, height=600)
# canvas.pack()
root.bind('<Control-c>', quit_app)
root.bind('<Control-C>', quit_app)
# root.bind('<KeyPress-space>', on_space_press)
# root.bind('<KeyRelease-space>', on_space_release)
# root.bind('<Lock-KeyPress>', on_space_press)
# root.bind('<Lock-KeyRelease>', on_space_release)


canvas.bind('<ButtonPress-1>', on_mouse_press)
canvas.bind('<ButtonRelease-1>', on_mouse_release)
import socket
import os
hostname = socket.gethostname()
print(f"主機名稱: {hostname}")
if not os.path.exists(hostname):
    os.mkdir(hostname)  # 建立單層目錄[2][7]
def caps_lock_changed(state):
    print("Caps Lock 狀態已變更:", "啟用" if state else "停用")
    global is_space_pressed
    if state:
        is_space_pressed = True
    else:
        is_space_pressed = False
class CapsLockMonitor:
    def __init__(self, callback):
        self.callback = callback
        self.last_state = None

    def update(self):
        current_state = (win32api.GetKeyState(win32con.VK_CAPITAL) & 0x01) == 1
        if current_state != self.last_state:
            self.callback(current_state)
            self.last_state = current_state
        root.after(100, self.update)  # 每 100ms 檢查一次
canvas.focus_set()
monitor = CapsLockMonitor(caps_lock_changed)
monitor.update()
root.mainloop()





    
    
# canvas.bind("<ButtonPress-1>", on_mouse_press)
# canvas.bind("<ButtonRelease-1>", on_mouse_release)
# root.bind('<Control-c>', quit_app)
# # root.bind("<KeyPress>", on_key_press)
# canvas.focus_set()  # 讓畫布可接收鍵盤事件

# root.mainloop()
