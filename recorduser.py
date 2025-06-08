import cv2
import numpy as np
import mss
import threading
from pynput import keyboard, mouse
import time

stop_flag = False
start_time = None
log_file_path = 'input_events.log'

# 寫入事件到檔案（即時寫入並 flush）
def log_event(timestamp, event_type, event_data):
    with open(log_file_path, 'a', encoding='utf-8') as f:
        f.write(f'{timestamp:.6f}\t{event_type}\t{event_data}\n')
        f.flush()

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
