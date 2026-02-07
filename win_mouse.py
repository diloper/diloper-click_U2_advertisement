#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
滑鼠事件監聽與截圖工具

功能說明：
1. 監聽鍵盤事件（空格鍵或 'v' 鍵）
2. 監聽滑鼠事件（點擊與拖曳）
3. 在按下快速鍵時，拖曳滑鼠可截取指定區域
4. 支援 Ctrl+C 退出功能

作者：Train-and-Deploy-YOLO-Models
"""

from pynput import mouse, keyboard
import pyautogui
import sys

# 全局變數
active_keys = set()  # 儲存當前按下的鍵
start_pos = None  # 滑鼠起始位置
end_pos = None  # 滑鼠結束位置
exit_flag = False  # 退出標誌

# 用於追蹤目前按下的修飾鍵
current_modifiers = set()

def on_press(key):
    """
    鍵盤按下事件處理函數
    
    功能：
    - 記錄 'v' 鍵和空格鍵的按下
    - 處理 Ctrl+C 組合鍵退出
    """
    global exit_flag
    try:
        if key.char and key.char.lower() == 'v':
            active_keys.add('v')
    except AttributeError:
        if key == keyboard.Key.space:
            active_keys.add('space')
        elif key == keyboard.Key.ctrl_l or key == keyboard.Key.ctrl_r:
            current_modifiers.add('ctrl')

    # 判斷是否按下 Ctrl+C
    if 'ctrl' in current_modifiers:
        try:
            if key.char and key.char.lower() == 'c':
                print("Ctrl+C detected. Exiting...")
                exit_flag = True
                return False  # 停止鍵盤監聽
        except AttributeError:
            pass

def on_release(key):
    """
    鍵盤釋放事件處理函數
    
    功能：移除已釋放的按鍵記錄
    """
    try:
        if key.char and key.char.lower() == 'v':
            active_keys.discard('v')
    except AttributeError:
        if key == keyboard.Key.space:
            active_keys.discard('space')
        elif key == keyboard.Key.ctrl_l or key == keyboard.Key.ctrl_r:
            current_modifiers.discard('ctrl')

def on_click(x, y, button, pressed):
    """
    滑鼠點擊事件處理函數
    
    功能：
    - 當按下空格鍵或 'v' 鍵時，記錄滑鼠位置
    - 釋放滑鼠時截取指定區域
    """
    global start_pos, end_pos
    if 'space' in active_keys or 'v' in active_keys:
        if pressed:
            start_pos = (x, y)
            print(f"Mouse pressed at {start_pos}")
        else:
            end_pos = (x, y)
            print(f"Mouse released at {end_pos}")
            if start_pos and end_pos:
                # 計算截圖區域
                x1 = min(start_pos[0], end_pos[0])
                y1 = min(start_pos[1], end_pos[1])
                width = abs(end_pos[0] - start_pos[0])
                height = abs(end_pos[1] - start_pos[1])
                if width > 0 and height > 0:
                    # 截取指定區域
                    screenshot = pyautogui.screenshot(region=(x1, y1, width, height))
                    filename = f'screenshot_{x1}_{y1}_{width}x{height}.png'
                    screenshot.save(filename)
                    print(f"Screenshot saved as {filename}")

# 啟動鍵盤監聽
keyboard_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
keyboard_listener.start()

# 啟動滑鼠監聽，並在 exit_flag 變成 True 時結束
with mouse.Listener(on_click=on_click) as mouse_listener:
    while not exit_flag:
        pass
    mouse_listener.stop()

print("Program exited.")
sys.exit()
