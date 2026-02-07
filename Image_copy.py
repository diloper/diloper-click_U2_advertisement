#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
圖片裁切與複製工具

功能說明：
1. 使用 PIL 庫裁切指定區域的圖片
2. 批量處理多個圖片檔案
3. 用於從螢幕截圖中提取特定區域（如工作列圖示）

作者：Train-and-Deploy-YOLO-Models
"""

from PIL import Image
import os

# 查看当前工作目录
print("当前工作目录:", os.getcwd())

""" # 更改工作目录
new_directory = "/path/to/new/directory"  # 替换为你的目标路径
os.chdir(new_directory)

# 再次查看当前工作目录
print("新的工作目录:", os.getcwd())
 """

def crop_and_copy_pillow(image_path, x, y, width, height, output_path):
    """
    使用 PIL 裁切並複製圖片的指定區域
    
    參數：
        image_path: 輸入圖片路徑
        x: 裁切區域左上角 x 座標
        y: 裁切區域左上角 y 座標
        width: 裁切區域寬度
        height: 裁切區域高度
        output_path: 輸出圖片路徑
    """
    img = Image.open(image_path)
    # 截取指定区域（left, upper, right, lower）
    cropped = img.crop((x, y, x + width, y + height))
    cropped.save(output_path)

# 示例：复制左上角(50,50)到(150,150)的区域
"""
55*(A4-1)+72
55*(A4-1)+121 
"""
def win1600x900(n):
    return 55*(n-1)+72
e_items = ["putty.png"]
e_items.append("google_messager.png")
e_items.append("powershell.png")
e_items.append("file_explorer.png")
e_items.append("chrome_herka.png")
e_items.append("web_outlook.png")
e_items.append("chrome_hank.png")
e_items.append("notepad++.png")
e_items.append("TortoiseGit.png")
e_items.append("CMD.png")
e_items.append("Task_Scheduler.png")
e_items.append("Task_Manager.png")
e_items.append("Microsoft_Paint.png")

for index, value  in enumerate(e_items):
    n=index+1
    crop_and_copy_pillow("input.png", win1600x900(n), 841, 49, 58, value)
    #crop_and_copy_pillow("input.png", win1600x900(2), 841, 49, 58, "google_messager.png")