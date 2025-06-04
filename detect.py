import time
from ultralytics import YOLO
import numpy as np
import cv2
import mss

# 載入模型（可換成你的權重檔）
model = YOLO('best.pt')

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

        # 每三秒截圖一次
        if cv2.waitKey(3000) & 0xFF == 27:  # 按 ESC 鍵退出
            break

cv2.destroyAllWindows()
