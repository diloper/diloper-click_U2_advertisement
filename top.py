import tkinter as tk
import ctypes
import threading
import time
import platform

class CapsLockFullscreenApp:
    def __init__(self):
        self.root = tk.Tk()

        # 1. 無標題列
        self.root.overrideredirect(True)
        # 取得螢幕寬高
        width = self.root.winfo_screenwidth()
        height = self.root.winfo_screenheight()
        # 2. 全螢幕
        # 設定視窗大小與位置，覆蓋整個螢幕
        self.root.geometry(f"{width}x{height}+0+0")

        # 3. 背景黃色，透明度80%
        self.root.configure(bg="#FFFF00")  # 黃色
        self.root.attributes("-alpha", 0.2)

        # 4. 初始狀態
        self.is_capslock_on = False
        # 綁定 Ctrl+C 結束程式
        self.root.bind_all('<Control-c>', self.exit_app)
        self.root.bind_all('<Control-C>', self.exit_app)
        # 5. 持續監控 Caps Lock 狀態
        self.monitor_capslock()
    def exit_app(self, event=None):
        self.running = False
        self.root.destroy()
        
    def get_capslock_state(self):
        # Windows 下用 GetKeyState 0x14 判斷 Caps Lock
        if platform.system() == "Windows":
            hllDll = ctypes.WinDLL ("User32.dll")
            VK_CAPITAL = 0x14
            state = hllDll.GetKeyState(VK_CAPITAL)
            return state & 0x0001 != 0
        else:
            # Linux/macOS 無內建簡單方法，回傳 False (可自行擴充)
            return False

    def update_window_state(self):
        if self.is_capslock_on:
            # Caps Lock 開啟：視窗置頂，阻擋其他視窗操作
            self.root.attributes("-topmost", True)
            width = self.root.winfo_screenwidth()
            height = self.root.winfo_screenheight()
            self.root.geometry(f"{width}x{height}+0+0")
            # 禁用其他視窗操作的模擬：將視窗設為全螢幕且置頂，且覆蓋整個螢幕
            # Tkinter無法真正阻擋其他應用，這裡盡量做到置頂效果
            self.root.focus_force()
        else:
            # Caps Lock 關閉：視窗置底，允許操作其他視窗
            self.root.attributes("-topmost", False)
            # 將視窗放到最底層（Windows專用）
            if platform.system() == "Windows":
                hwnd = ctypes.windll.user32.GetForegroundWindow()
                HWND_BOTTOM = 1
                SWP_NOSIZE = 0x0001
                SWP_NOMOVE = 0x0002
                SWP_NOACTIVATE = 0x0010
                # ctypes.windll.user32.SetWindowPos(hwnd, HWND_BOTTOM, 0, 0, 0, 0,
                                                  # SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
                # 將視窗移動到 (0,0)，大小改為 1x1，且不激活視窗
                ctypes.windll.user32.SetWindowPos(hwnd,HWND_BOTTOM,0, 0, 1, 1,SWP_NOACTIVATE)

    def monitor_capslock(self):
        def loop():
            while True:
                state = self.get_capslock_state()
                if state != self.is_capslock_on:
                    self.is_capslock_on = state
                    self.update_window_state()
                time.sleep(0.2)  # 每200毫秒檢查一次

        t = threading.Thread(target=loop, daemon=True)
        t.start()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = CapsLockFullscreenApp()
    app.run()
