#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
視窗監控與操作工具

功能說明：
1. 監控當前活動視窗
2. 取得視窗的程序 ID (PID)、程式名稱和視窗標題
3. 支援視窗操作（如最大化）
4. 使用鍵盤快速鍵觸發（按 'v' 鍵）

作者：Train-and-Deploy-YOLO-Models
"""

import win32gui
import win32process
import psutil
import keyboard
import win32con

def get_active_window_info():
    """
    取得當前活動視窗的資訊並將其最大化
    
    返回：
        tuple: (PID, 程式名稱, 視窗標題)
    """
    # 取得前景視窗控制項
    hwnd = win32gui.GetForegroundWindow()
    if hwnd:
        # 取得視窗所屬程序的 PID
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        # 將視窗最大化
        win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
        try:
            # 取得程序名稱
            proc = psutil.Process(pid)
            exe_name = proc.name()
        except Exception:
            exe_name = "Unknown"
        # 取得視窗標題
        window_title = win32gui.GetWindowText(hwnd)
        return pid, exe_name, window_title
    return None, None, None

# 主程式迴圈：持續監控鍵盤輸入
print("監控中，按下 'v' 時顯示目前 active 視窗 PID 與名稱（Ctrl+C 結束）")
while True:
    # 等待使用者按下 'v' 鍵
    keyboard.wait('v')
    # 取得並顯示當前活動視窗的資訊
    pid, exe_name, window_title = get_active_window_info()
    print(f"PID: {pid}, 程式名稱: {exe_name}, 視窗標題: {window_title}")
