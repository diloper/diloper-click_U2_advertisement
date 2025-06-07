import time
import os
import socket
import numpy as np
import pyautogui
import mss
from ultralytics import YOLO
from pyHM import mouse
import ctypes
import ctypes.wintypes

def get_active_window_title():
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    hwnd = user32.GetForegroundWindow()
    length = user32.GetWindowTextLengthW(hwnd)
    buff = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buff, length + 1)
    return buff.value
# 載入模型（請換成你的模型路徑）
model = YOLO('my_model.pt')

def get_hostname():
    """取得本機名稱"""
    return socket.gethostname()

def save_yolo_txt(file_path, class_id, bbox, img_width, img_height):
    """將邊界框轉成 YOLO 格式並寫入 txt"""
    xmin, ymin, xmax, ymax = bbox
    x_center = (xmin + xmax) / 2 / img_width
    y_center = (ymin + ymax) / 2 / img_height
    width = (xmax - xmin) / img_width
    height = (ymax - ymin) / img_height

    with open(file_path, 'w') as f:
        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")

def is_mouse_at_position(target_pos, threshold=5):
    """判斷滑鼠是否已經在目標座標附近"""
    current_pos = pyautogui.position()
    return abs(current_pos[0] - target_pos[0]) <= threshold and abs(current_pos[1] - target_pos[1]) <= threshold

def main():
    hostname = get_hostname()
    debug_folder = os.path.join(hostname, 'debug')
    os.makedirs(debug_folder, exist_ok=True)

    screen_width, screen_height = pyautogui.size()
    print(f"螢幕解析度: {screen_width}x{screen_height}")
    print(f"檔案將存放於: {debug_folder}")

    with mss.mss() as sct:
        monitor = sct.monitors[0]  # 全螢幕

        while True :
            title = get_active_window_title()
            # print(f"當前視窗為 {title}")
            if "YouTube" not in title:
                time.sleep(1)  # 不符合時也休息，避免空轉
                continue
            sct_img = sct.grab(monitor)
            img_np = np.array(sct_img)[:, :, :3]  # 去除 alpha 通道，BGR 格式

            # 進行偵測
            results = model(img_np, verbose=False)

            for result in results:
                boxes = result.boxes
                xyxy = boxes.xyxy.cpu().numpy()
                cls_ids = boxes.cls.cpu().numpy()
                confs = boxes.conf.cpu().numpy()

                for i in range(len(xyxy)):
                    class_id = int(cls_ids[i])
                    class_name = model.names[class_id]
                    confidence = confs[i]
                    print(f"偵測到 {class_name}，置信度: {confidence:.4f}")
                    if class_name == 'MMs_peanut' and confidence > 0.6 :
                        # 只有置信度大於0.8的偵測結果才會進入此區塊

                        xmin, ymin, xmax, ymax = xyxy[i]
                        x_center = (xmin + xmax) / 2
                        y_center = (ymin + ymax) / 2
                        timestamp = time.strftime("%Y%m%d_%H%M%S")
                        img_path = os.path.join(debug_folder, f"{timestamp}.jpg")
                        txt_path = os.path.join(debug_folder, f"{timestamp}.txt")

                        # 儲存截圖（使用 mss 直接儲存避免多次截圖）
                        mss.tools.to_png(sct_img.rgb, sct_img.size, output=img_path)

                        # 輸出 YOLO 格式座標
                        save_yolo_txt(txt_path, class_id, (xmin, ymin, xmax, ymax), screen_width, screen_height)

                        print(f"已儲存截圖與座標：{img_path}, {txt_path}")

                        target_pos = (x_center, y_center)
                        if not is_mouse_at_position(target_pos):
                            mouse.move(x_center, y_center, multiplier=1)  # 模擬滑鼠移動
                            pyautogui.click()

                        break  # 偵測到一個目標後跳出

            time.sleep(1)  # 每x秒偵測一次

if __name__ == '__main__':
    main()
