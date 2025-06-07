import time
import pyautogui
import numpy as np
from ultralytics import YOLO
import mss
from pyHM import mouse
import socket
import os





# 載入模型（請換成你的模型路徑）
model = YOLO('my_model.pt')
def get_hostname():
    """取得本機名稱"""
    return socket.gethostname()
def save_yolo_txt(file_path, class_id, bbox, img_width, img_height):
    """
    將邊界框轉成 YOLO 格式並寫入 txt
    bbox: (xmin, ymin, xmax, ymax)
    YOLO 格式: class x_center y_center width height (皆為比例值，0~1)
    """
    xmin, ymin, xmax, ymax = bbox
    x_center = (xmin + xmax) / 2 / img_width
    y_center = (ymin + ymax) / 2 / img_height
    width = (xmax - xmin) / img_width
    height = (ymax - ymin) / img_height

    with open(file_path, 'w') as f:
        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
            
def is_mouse_at_position(target_pos, threshold=5):
    """判斷滑鼠是否已經在目標座標附近，threshold為容許誤差(像素)"""
    current_pos = pyautogui.position()
    return abs(current_pos[0] - target_pos[0]) <= threshold and abs(current_pos[1] - target_pos[1]) <= threshold


def move_mouse_line(start, end, steps=30, delay=0.0001):
    """滑鼠從 start 移動到 end，分 steps 步驟，delay 秒間隔"""
    x1, y1 = start
    x2, y2 = end
    for i in range(steps + 1):
        x = x1 + (x2 - x1) * i / steps
        y = y1 + (y2 - y1) * i / steps
        pyautogui.moveTo(x, y)
        time.sleep(delay)

def main():
    hostname = get_hostname()
    debug_folder = os.path.join(hostname, 'debug')
    os.makedirs(debug_folder, exist_ok=True)
    
    
    screen_width, screen_height = pyautogui.size()
    print(f"螢幕解析度: {screen_width}x{screen_height}")

    sct = mss.mss()
    monitor = sct.monitors[0]  # 取得全螢幕範圍

    while True:
        # 使用 mss 擷取全螢幕畫面，回傳 BGRA 格式的 raw pixels
        sct_img = sct.grab(monitor)
        # 轉成 numpy array，並將 BGRA 轉成 BGR（去掉 alpha 通道）
        img_np = np.array(sct_img)[:, :, :3]

        # 進行偵測， verbose=False抑制 Ultralytics YOLO 的內部除錯訊息輸出
        results = model(img_np, verbose=False)

        # 遍歷所有預測框
        for result in results:
            boxes = result.boxes
            for box, cls in zip(boxes.xyxy, boxes.cls):
                # 取得類別名稱
                class_id = int(cls.item())
                class_name = model.names[class_id]
                print(class_name)
                if class_name == 'MMs_peanut':

                    xmin, ymin, xmax, ymax = box.cpu().numpy()
                    x_center = (xmin + xmax) / 2
                    y_center = (ymin + ymax) / 2
                    # 以時間為檔名
                    timestamp = time.strftime("%Y%m%d_%H%M%S")
                    img_path = os.path.join(debug_folder, f"{timestamp}.jpg")
                    txt_path = os.path.join(debug_folder, f"{timestamp}.txt")

                    # 儲存截圖 (BGR轉RGB)
                    img_rgb = img_np[:, :, ::-1]
                    pyautogui.screenshot(img_path)  # 也可用 mss 儲存，但 pyautogui 較簡單

                    # 輸出 YOLO 格式座標
                    save_yolo_txt(txt_path, class_id, (xmin, ymin, xmax, ymax), screen_width, screen_height)

                    # 將影像座標轉成螢幕座標（假設擷取全螢幕且解析度一致）
                    target_pos = (x_center, y_center)

                    if not is_mouse_at_position(target_pos):
                        # 移動滑鼠到 (x, y)，模擬人類移動
                        mouse.move(x_center, y_center, multiplier=1)  # multiplier 控制速度，數字越大越慢
                        
                        # 在目前滑鼠位置點擊左鍵
                        pyautogui.click()
                    # 偵測到一個就跳出本次迴圈（可依需求調整）
                    break

        # 每五秒偵測一次
        time.sleep(2)

if __name__ == '__main__':
    main()
