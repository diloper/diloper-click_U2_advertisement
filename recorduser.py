import cv2
import numpy as np
import mss
import threading
from pynput import keyboard, mouse
import time

events = []
stop_flag = False
start_time = None

def on_key_press(key):
    global stop_flag
    timestamp = time.perf_counter() - start_time
    try:
        events.append((timestamp, 'key_press', str(key.char)))
    except AttributeError:
        events.append((timestamp, 'key_press', str(key)))

def on_key_release(key):
    global stop_flag
    timestamp = time.perf_counter() - start_time
    events.append((timestamp, 'key_release', str(key)))
    if key == keyboard.Key.esc:
        stop_flag = True
        return False

def on_click(x, y, button, pressed):
    timestamp = time.perf_counter() - start_time
    action = 'mouse_down' if pressed else 'mouse_up'
    events.append((timestamp, action, f'{button} at ({x},{y})'))

def start_listeners():
    with keyboard.Listener(on_press=on_key_press, on_release=on_key_release) as kl, \
         mouse.Listener(on_click=on_click) as ml:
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

    listener_thread = threading.Thread(target=start_listeners, daemon=True)
    listener_thread.start()

    screen_record()

    with open('input_events.log', 'w', encoding='utf-8') as f:
        for ts, etype, edata in events:
            f.write(f'{ts:.6f}\t{etype}\t{edata}\n')

    print('錄影與事件捕捉完成，檔案已儲存。')
