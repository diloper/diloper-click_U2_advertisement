import time
import pyautogui
import numpy as np
from ultralytics import YOLO
from PIL import ImageGrab

# 載入模型（請換成你的模型路徑）
model = YOLO('best.pt')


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
    screen_width, screen_height = pyautogui.size()
    print(f"螢幕解析度: {screen_width}x{screen_height}")

    while True:
        # 擷取全螢幕畫面（PIL Image）
        img = ImageGrab.grab()
        img_np = np.array(img)[:, :, ::-1]  # PIL RGB轉BGR給YOLO

        # 進行偵測
        results = model(img_np)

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

                    # 將影像座標轉成螢幕座標（假設擷取全螢幕且解析度一致）
                    target_pos = (x_center, y_center)
                    # current_pos = pyautogui.position()

                    # print(f"偵測到 A，從 {current_pos} 移動到 {target_pos}")

                    if not is_mouse_at_position(target_pos):
                        current_pos = pyautogui.position()
                        # print(f"偵測到 A，從 {current_pos} 移動到 {target_pos}")
                        move_mouse_line(current_pos, target_pos)
                    # else:
                        # print(f"滑鼠已在目標位置附近，跳過移動")

                    # 偵測到一個就跳出本次迴圈（可依需求調整）
                    break

        # 每三秒偵測一次
        time.sleep(5)

if __name__ == '__main__':
    main()