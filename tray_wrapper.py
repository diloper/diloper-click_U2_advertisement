#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mouse_detect 系統托盤包裝程式

功能說明：
1. 將 mouse_detect 模組包裝成系統托盤應用
2. 提供系統托盤圖示和右鍵選單
3. 支援從系統托盤退出程式
4. 使用多執行緒同時執行圖示和主程式

作者：Train-and-Deploy-YOLO-Models
"""

import threading
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
import mouse_detect  # 你的模組

def create_image():
    """
    創建系統托盤圖示圖像
    
    返回：
        Image: 64x64 像素的 RGBA 圖像，中間有藍色方塊
    """
    image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    dc = ImageDraw.Draw(image)
    dc.rectangle((16, 16, 48, 48), fill='blue')
    return image

def on_quit(icon, item):
    """
    退出選單項的回調函數
    
    功能：
    - 停止 mouse_detect 模組
    - 停止系統托盤圖示
    """
    mouse_detect.stop()
    icon.stop()

def run_icon():
    """
    啟動系統托盤圖示
    
    功能：創建並執行系統托盤圖示，附帶退出選單
    """
    icon = Icon(
        "mouse_detect",
        create_image(),
        "mouse_detect 程式",
        menu=Menu(MenuItem("退出", on_quit))
    )
    icon.run()

def run_main():
    """執行 mouse_detect 主程式"""
    mouse_detect.main()

if __name__ == "__main__":
    # 在後台執行緒啟動系統托盤圖示
    threading.Thread(target=run_icon, daemon=True).start()
    # 主執行緒執行 mouse_detect 主程式
    run_main()
