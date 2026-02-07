#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
JSON 檔案批量處理工具

功能說明：
1. 讀取清單檔案 (ag)
2. 根據清單中的每一行，複製並修改 import.json
3. 替換 JSON 檔案中的特定內容
4. 生成新的 JSON 檔案

作者：Train-and-Deploy-YOLO-Models
"""

# 讀取清單檔案
with open('ag', 'r') as f:
    for linea in f:
        print(linea)
        line = linea.replace('\n', '')  # 移除換行符
        
        # 讀取範本檔案並寫入新檔案
        with open('import.json', 'r', encoding='utf-8') as infile, open(line+'.json', 'w', encoding='utf-8') as outfile:
            for lineg in infile:
                # 替換特定字串為清單中的檔名
                new_line = lineg.replace('82ddf823-screenshot_20250420_181246.png', line)
                outfile.write(new_line)
