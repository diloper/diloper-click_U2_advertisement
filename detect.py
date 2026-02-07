#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
即時螢幕 YOLO 物件偵測程式

功能說明：
1. 使用 mss 庫擷取螢幕畫面
2. 使用 YOLO 模型進行物件偵測
3. 使用 OpenCV 顯示偵測結果
4. 每 3 秒更新一次畫面
5. 按 ESC 鍵退出

作者：Train-and-Deploy-YOLO-Models
"""

import time
from ultralytics import YOLO
import numpy as np
import cv2
import mss

# 載入 YOLO 模型（可更換為你的權重檔）
model = YOLO('best.pt')

# 使用 mss 擷取螢幕
with mss.mss() as sct:
    # 擷取整個主螢幕
    monitor = sct.monitors[1]

    while True:
        # 擷取螢幕畫面
        img = np.array(sct.grab(monitor))

        # mss 擷取的是 BGRA，轉成 BGR
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        # 用 YOLO 偵測
        results = model.predict(img)

        # 繪製標註結果
        annotated_img = results[0].plot()

        # 顯示結果視窗
        cv2.imshow('YOLO Detection', annotated_img)

        # 每三秒截圖一次，按 ESC 鍵退出
        if cv2.waitKey(3000) & 0xFF == 27:
            break

# 關閉所有 OpenCV 視窗
cv2.destroyAllWindows()
