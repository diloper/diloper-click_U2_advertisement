import pystray
from PIL import Image, ImageDraw
import threading
import mouse_detect  # 匯入你的 mouse_detect.py

def create_image():
    image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    dc = ImageDraw.Draw(image)
    dc.rectangle((16, 16, 48, 48), fill='blue')
    return image

# 儲存背景執行緒物件，方便退出時 join
worker_thread = None

def on_quit(icon, item):
    print("收到退出指令，開始關閉...")
    # 先通知 mouse_detect 停止
    mouse_detect.stop()
    # 等待背景執行緒結束
    if worker_thread is not None:
        worker_thread.join(timeout=5)
    icon.stop()
    print("程式已退出")

def run_main():
    mouse_detect.main()

def setup(icon):
    global worker_thread
    worker_thread = threading.Thread(target=run_main, daemon=True)
    worker_thread.start()

icon = pystray.Icon("A_py_tray", create_image(), "mouse_detect 程式")
icon.menu = pystray.Menu(pystray.MenuItem("退出", on_quit))
icon.run(setup)
