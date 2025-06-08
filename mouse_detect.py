import time
import os
import socket
import numpy as np
import pyautogui
import mss
import mss.tools
from ultralytics import YOLO
from pyHM import mouse
import ctypes
from collections import OrderedDict
import sys
import traceback
import signal
import threading


stop_event = threading.Event()
def signal_handler(sig, frame):
    print("收到中斷訊號，準備結束程式...")
    stop()
    
def stop():
    stop_event.set()

def save_variables_to_txt(debug_folder, variables_dict):
    # 取得當天日期，格式 YYYYMMDD
    date_str = time.strftime("%Y%m%d")
    txt_path = os.path.join(debug_folder, f"{date_str}.txt")
    
    # 在函式內部將 timestamp 插入第一項
    new_vars = OrderedDict()
    new_vars["timestamp"] = time.strftime("%Y-%m-%d %H:%M:%S")
    new_vars.update(variables_dict)
    
    # 以 append 模式開啟檔案，若檔案不存在會自動建立
    with open(txt_path, 'a', encoding='utf-8') as f:
        for key, value in new_vars.items():
            f.write(f"{key}: {value}\n")
        f.write("\n")  # 每次寫入後空一行方便閱讀

def get_active_window_title():
    user32 = ctypes.windll.user32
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
    """將邊界框轉成 YOLO 格式並寫入 txt，檔案存在則追加，不存在則新建"""
    xmin, ymin, xmax, ymax = bbox
    x_center = ((xmin + xmax) / 2) / img_width
    y_center = ((ymin + ymax) / 2) / img_height
    width = (xmax - xmin) / img_width
    height = (ymax - ymin) / img_height

    # 直接用 'a' 模式即可，因為不存在時會自動建立檔案
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")


def is_mouse_at_position(target_pos, threshold=5):
    """判斷滑鼠是否已經在目標座標附近"""
    current_pos = pyautogui.position()
    return abs(current_pos[0] - target_pos[0]) <= threshold and abs(current_pos[1] - target_pos[1]) <= threshold

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)
def main():

    no_youtube_filter = "D" in sys.argv  # 判斷啟動參數是否包含 "D"
    hostname = get_hostname()
    debug_folder = os.path.join(hostname, 'debug')
    os.makedirs(debug_folder, exist_ok=True)

    screen_width, screen_height = pyautogui.size()
    print(f"螢幕解析度: {screen_width}x{screen_height}")
    print(f"檔案將存放於: {debug_folder}")

    target_classes = ['MMs_peanut', 'airheads']
    variables_to_log = {
        "no_youtube_filter": no_youtube_filter,
        "hostname": hostname,
        "debug_folder": debug_folder,
        "screen_width": screen_width,
        "screen_height": screen_height,
        "target_classes": target_classes
    }
    save_variables_to_txt(debug_folder, variables_to_log)

    with mss.mss() as sct:
        monitor = sct.monitors[0]  # 全螢幕
        try:
            while not stop_event.is_set():
                
                    if not no_youtube_filter:
                        title = get_active_window_title()
                        if "YouTube" not in title:
                            time.sleep(1)
                            continue

                    sct_img = sct.grab(monitor)
                    img_np = np.array(sct_img)[:, :, :3]  # 去除 alpha 通道，BGR 格式

                    results = model(img_np, verbose=False)

                    for result in results:
                        boxes = result.boxes
                        xyxy = boxes.xyxy.cpu().numpy()
                        cls_ids = boxes.cls.cpu().numpy()
                        confs = boxes.conf.cpu().numpy()

                        detected_class_names = [model.names[int(cid)] for cid in cls_ids]

                        if all(tc in detected_class_names for tc in target_classes):
                            print(f"同時偵測到 {target_classes}，開始執行後續動作")
                            timestamp = time.strftime("%Y%m%d_%H%M%S")
                            img_path = os.path.join(debug_folder, f"{timestamp}.jpg")
                            txt_path = os.path.join(debug_folder, f"{timestamp}.txt")
                            mss.tools.to_png(sct_img.rgb, sct_img.size, output=img_path)

                            save_variables_to_txt(debug_folder, {
                                "xyxy": xyxy.tolist(),
                                "target_classes": target_classes,
                                "img_path": img_path,
                                "txt_path": txt_path
                            })

                            for i in range(len(xyxy)):
                                class_id = int(cls_ids[i])
                                class_name = model.names[class_id]
                                confidence = confs[i]
                                if confidence > 0.7:
                                    xmin, ymin, xmax, ymax = xyxy[i]
                                    x_center = (xmin + xmax) / 2
                                    y_center = (ymin + ymax) / 2

                                    save_yolo_txt(txt_path, class_id, (xmin, ymin, xmax, ymax), screen_width, screen_height)

                                    # print(f"class_name___{class_name}, confidence____ {confidence}")
                                    save_variables_to_txt(debug_folder, {
                                        "class_name": class_name,
                                        "confidence": confidence,
                                        "xmin": xmin,
                                        "ymin": ymin,
                                        "xmax": xmax,
                                        "ymax": ymax,
                                        "x_center": x_center,
                                        "y_center": y_center,
                                        "screen_width": screen_width,
                                        "screen_height": screen_height
                                    })

                                    if class_name == 'MMs_peanut':
                                        target_pos = (x_center, y_center)
                                        if not is_mouse_at_position(target_pos):
                                            mouse.move(x_center, y_center, multiplier=1)
                                        pyautogui.click()

                    time.sleep(1)

        except Exception as e:
            # 取得完整錯誤堆疊訊息
            error_msg = traceback.format_exc()
            print("發生錯誤，已記錄至 log：", error_msg)
            save_variables_to_txt(debug_folder, {"error": error_msg})

        finally:
            stop()
            print("程式結束")

if __name__ == '__main__':
    main()
