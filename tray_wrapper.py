import threading
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
import mouse_detect  # 你的模組

def create_image():
    image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    dc = ImageDraw.Draw(image)
    dc.rectangle((16, 16, 48, 48), fill='blue')
    return image

def on_quit(icon, item):
    mouse_detect.stop()
    icon.stop()

def run_icon():
    icon = Icon(
        "mouse_detect",
        create_image(),
        "mouse_detect 程式",
        menu=Menu(MenuItem("退出", on_quit))
    )
    icon.run()

def run_main():
    mouse_detect.main()

if __name__ == "__main__":
    threading.Thread(target=run_icon, daemon=True).start()
    run_main()
