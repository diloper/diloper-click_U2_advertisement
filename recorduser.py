#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
螢幕錄影與事件記錄工具

功能說明：
1. 錄製螢幕畫面為 MP4 視頻
2. 記錄所有鍵盤事件（按下和釋放）
3. 記錄所有滑鼠事件（點擊、移動、滾輪）
4. 將事件和時間戳即時寫入記錄檔
5. 按 ESC 鍵停止錄影

作者：Train-and-Deploy-YOLO-Models
"""

import cv2
import numpy as np
import mss
import threading
from pynput import keyboard, mouse
import time

# 全局變數
stop_flag = False  # 停止標記
start_time = None  # 錄影開始時間
log_file_path = 'input_events.log'  # 事件記錄檔路徑

def log_event(timestamp, event_type, event_data):
    """
    寫入事件到檔案（即時寫入並 flush）
    
    參數：
        timestamp: 時間戳（相對於開始時間）
        event_type: 事件類型（如 key_press, mouse_down 等）
        event_data: 事件數據（如按鍵名稱、滑鼠座標）
    """
    with open(log_file_path, 'a', encoding='utf-8') as f:
        f.write(f'{timestamp:.6f}\t{event_type}\t{event_data}\n')
        f.flush()  # 即時寫入磁碟

def on_key_press(key):
    timestamp = time.perf_counter() - start_time
    try:
        log_event(timestamp, 'key_press', str(key.char))
    except AttributeError:
        log_event(timestamp, 'key_press', str(key))

def on_key_release(key):
    global stop_flag
    timestamp = time.perf_counter() - start_time
    log_event(timestamp, 'key_release', str(key))
    if key == keyboard.Key.esc:
        stop_flag = True
        return False

def on_click(x, y, button, pressed):
    timestamp = time.perf_counter() - start_time
    action = 'mouse_down' if pressed else 'mouse_up'
    log_event(timestamp, action, f'{button} at ({x},{y})')

def on_move(x, y):
    # 若需記錄滑鼠移動，可取消註解以下兩行
    # timestamp = time.perf_counter() - start_time
    # log_event(timestamp, 'mouse_move', f'({x},{y})')
    pass

def on_scroll(x, y, dx, dy):
    timestamp = time.perf_counter() - start_time
    log_event(timestamp, 'mouse_scroll', f'dx={dx}, dy={dy} at ({x},{y})')

def start_listeners():
    with keyboard.Listener(on_press=on_key_press, on_release=on_key_release) as kl, \
         mouse.Listener(on_click=on_click, on_move=on_move, on_scroll=on_scroll) as ml:
        kl.join()
        ml.join()

def screen_record():
    global stop_flag
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        width = monitor['width']
        height = monitor['height']
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter('screen_capture.mp4', fourcc, 20.0, (width, height))

        next_frame_time = time.perf_counter()
        frame_interval = 1 / 20

        while not stop_flag:
            img = np.array(sct.grab(monitor))
            frame = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            out.write(frame)

            next_frame_time += frame_interval
            sleep_time = next_frame_time - time.perf_counter()
            if sleep_time > 0:
                time.sleep(sleep_time)

        out.release()

if __name__ == '__main__':
    start_time = time.perf_counter()

    # 執行緒啟動鍵鼠監聽
    listener_thread = threading.Thread(target=start_listeners, daemon=True)
    listener_thread.start()

    # 主執行緒執行螢幕錄影
    screen_record()

    print('錄影與事件捕捉完成，檔案已即時寫入。')
