#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
滑鼠自動控制與 YOLO 物件偵測程式

功能說明：
1. 使用 YOLO 模型偵測螢幕上的特定物件
2. 當同時偵測到目標類別時，自動移動滑鼠並點擊
3. 記錄偵測結果和相關變數到文字檔
4. 支援中斷訊號處理

作者：Train-and-Deploy-YOLO-Models
"""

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
import json
import re


# 全局停止事件，用於安全地終止程式
stop_event = threading.Event()

def signal_handler(sig, frame):
    """處理中斷訊號（如 Ctrl+C）的函數"""
    print("收到中斷訊號，準備結束程式...")
    stop()
    
def stop():
    """設定停止事件，通知主迴圈結束"""
    stop_event.set()

def save_variables_to_txt(debug_folder, variables_dict):
    """
    將變數字典儲存到文字檔案
    
    參數：
        debug_folder: 儲存檔案的目錄路徑
        variables_dict: 要儲存的變數字典
    """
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
    """
    取得當前活動視窗的標題
    
    返回：
        str: 視窗標題文字
    """
    user32 = ctypes.windll.user32
    hwnd = user32.GetForegroundWindow()
    length = user32.GetWindowTextLengthW(hwnd)
    buff = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buff, length + 1)
    return buff.value

def get_chrome_url():
    """
    嘗試取得 Chrome 瀏覽器當前分頁的 URL
    
    返回：
        str: URL 字串，若無法取得則返回 None
    """
    try:
        # 嘗試使用 pywinauto 取得地址欄 URL
        from pywinauto import Application
        import pywinauto.keyboard as keyboard
        
        # 取得當前活動視窗
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        
        # 使用 pywinauto 連接到視窗
        app = Application(backend="uia").connect(handle=hwnd)
        window = app.window(handle=hwnd)
        
        # 查找地址欄（Chrome 的地址欄通常是 Edit 控件）
        try:
            # 嘗試不同的方式找到地址欄
            edit_controls = window.descendants(control_type="Edit")
            for edit in edit_controls:
                # Chrome 的地址欄通常叫 "Address and search bar" 或類似名稱
                if "address" in edit.window_text().lower() or edit.is_visible():
                    url = edit.window_text()
                    if url and ("http://" in url or "https://" in url or "youtube.com" in url):
                        return url
        except:
            pass
            
    except ImportError:
        pass
    except Exception:
        pass
    
    return None

def is_youtube_video_page(title=None, url=None):
    """
    判斷當前是否在 YouTube 影片頁面（排除 Shorts）
    
    參數：
        title: 視窗標題
        url: 瀏覽器 URL（可選）
    
    返回：
        bool: 如果在 YouTube 影片頁面則返回 True，Shorts 返回 False
    """
    # 如果有 URL，優先使用 URL 判斷
    if url:
        # 排除 Shorts
        if "youtube.com/shorts" in url:
            return False
        
        # 檢查是否為 YouTube 一般影片頁面
        if "youtube.com/watch" in url or "youtu.be/" in url:
            return True
        return False
    
    # 使用視窗標題判斷（備用方案）
    if not title:
        title = get_active_window_title()
    
    # YouTube 影片頁面的標題格式通常是 "影片標題 - YouTube"
    # 排除首頁、搜尋頁等（這些通常只是 "YouTube" 或 "Search - YouTube"）
    if "YouTube" not in title:
        return False
    
    # 排除非影片頁面
    excluded_patterns = [
        r"^YouTube$",  # 只有 YouTube（首頁）
        r"^YouTube - ",  # YouTube 開頭但沒有影片標題
        r"- Search - YouTube",  # 搜尋頁面
        r"Subscriptions - YouTube",  # 訂閱頁面
        r"History - YouTube",  # 歷史記錄
        r"Library - YouTube",  # 媒體庫
        r"Trending - YouTube",  # 發燒影片
        r"#shorts",  # Shorts 標籤
        r"Shorts - YouTube",  # Shorts 頁面
    ]
    
    for pattern in excluded_patterns:
        if re.search(pattern, title):
            return False
    
    # 如果標題符合 "標題 - YouTube" 格式且沒有被排除，認為是影片頁面
    if " - YouTube" in title and title != " - YouTube":
        # 確保標題中在 YouTube 之前有內容
        before_youtube = title.split(" - YouTube")[0].strip()
        if before_youtube and len(before_youtube) > 2:
            return True
    
    return False

# 載入 YOLO 模型（請確保模型檔案路徑正確）
model = YOLO('my_model.pt')

def get_hostname():
    """
    取得本機名稱
    
    返回：
        str: 電腦主機名稱
    """
    return socket.gethostname()

def load_config(config_path='config.json'):
    """
    載入配置檔案
    
    參數：
        config_path: 配置檔案路徑
    
    返回：
        dict: 配置字典
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"警告：找不到配置檔案 {config_path}，使用預設配置")
        return get_default_config()
    except json.JSONDecodeError as e:
        print(f"錯誤：配置檔案格式錯誤 - {e}")
        return get_default_config()

def get_default_config():
    """
    返回預設配置
    
    返回：
        dict: 預設配置字典
    """
    return {
        "model": {"path": "my_model.pt", "confidence_threshold": 0.7},
        "window_filter": {"enabled": True, "title_contains": "YouTube", "check_video_page": True},
        "target_classes": ["MMs_peanut", "airheads"],
        "actions": {
            "MMs_peanut": {"action_type": "click", "move_mouse": True, "save_screenshot": True}
        },
        "detection": {"require_all_classes": True},
        "timing": {"scan_interval": 1.0, "mouse_move_duration": 0},
        "output": {"debug_folder_name": "debug", "save_yolo_format": True, "save_variables_log": True, "max_folder_size_mb": 50}
    }

def should_process_window(config):
    """
    檢查是否應該處理當前視窗
    
    參數：
        config: 配置字典
    
    返回：
        bool: 如果應該處理則返回 True
    """
    window_filter = config.get('window_filter', {})
    if not window_filter.get('enabled', True):
        return True
    
    title = get_active_window_title()
    title_contains = window_filter.get('title_contains', '')
    
    # 如果設定要求 YouTube 視窗
    if title_contains == "YouTube":
        # 檢查是否為 YouTube 影片頁面
        check_video_page = window_filter.get('check_video_page', True)
        if check_video_page:
            # 嘗試獲取 URL 進行更精確的判斷
            url = get_chrome_url()
            return is_youtube_video_page(title, url)
    
    # 一般的標題包含檢查
    return title_contains in title

def check_all_classes_detected(detected_names, target_classes):
    """
    檢查是否偵測到所有目標類別
    
    參數：
        detected_names: 已偵測到的類別名稱列表
        target_classes: 目標類別列表
    
    返回：
        bool: 如果偵測到所有目標類別則返回 True
    """
    return all(tc in detected_names for tc in target_classes)

def execute_action(config, class_name, x_center, y_center, sct_img, img_path):
    """
    根據配置執行對應的動作
    
    參數：
        config: 配置字典
        class_name: 類別名稱
        x_center: 中心點 x 座標
        y_center: 中心點 y 座標
        sct_img: 螢幕截圖物件
        img_path: 圖片儲存路徑
    
    返回：
        bool: 是否執行了動作
    """
    actions = config.get('actions', {})
    action_config = actions.get(class_name, {})
    
    action_type = action_config.get('action_type', 'none')
    if action_type == 'none':
        return False
    
    # 移動滑鼠
    if action_config.get('move_mouse', False):
        target_pos = (x_center, y_center)
        if not is_mouse_at_position(target_pos):
            move_duration = config.get('timing', {}).get('mouse_move_duration', 0)
            pyautogui.moveTo(x_center, y_center, duration=move_duration)
    
    # 點擊
    if action_type == 'click':
        pyautogui.click()
    
    # 儲存截圖
    if action_config.get('save_screenshot', False):
        mss.tools.to_png(sct_img.rgb, sct_img.size, output=img_path)
    
    return True




def save_yolo_txt(file_path, class_id, bbox, img_width, img_height):
    """
    將邊界框轉換成 YOLO 格式並寫入 txt 檔案
    
    參數：
        file_path: 輸出檔案路徑
        class_id: 類別 ID
        bbox: 邊界框座標 (xmin, ymin, xmax, ymax)
        img_width: 圖片寬度
        img_height: 圖片高度
    
    YOLO 格式：class_id x_center y_center width height（相對座標 0-1）
    """
    xmin, ymin, xmax, ymax = bbox
    # 計算相對於圖片尺寸的中心點和寬高
    x_center = ((xmin + xmax) / 2) / img_width
    y_center = ((ymin + ymax) / 2) / img_height
    width = (xmax - xmin) / img_width
    height = (ymax - ymin) / img_height

    # 直接用 'a' 模式即可，因為不存在時會自動建立檔案
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")


def is_mouse_at_position(target_pos, threshold=5):
    """
    判斷滑鼠是否已經在目標座標附近
    
    參數：
        target_pos: 目標位置座標 (x, y)
        threshold: 允許的誤差範圍（像素）
    
    返回：
        bool: 如果滑鼠在目標位置附近則返回 True
    """
    current_pos = pyautogui.position()
    return abs(current_pos[0] - target_pos[0]) <= threshold and abs(current_pos[1] - target_pos[1]) <= threshold

def cleanup_old_files(folder_path, max_size_mb=50):
    """
    清理資料夾中的舊檔案，確保資料夾大小不超過指定限制
    
    參數：
        folder_path: 要清理的資料夾路徑
        max_size_mb: 資料夾最大容量（MB），預設 50MB
    
    功能：
        當資料夾大小超過限制時，按檔案修改時間從舊到新依序刪除，
        直到資料夾大小小於設定值
    """
    if not os.path.exists(folder_path):
        return
    
    max_size_bytes = max_size_mb * 1024 * 1024
    
    # 計算資料夾總大小
    def get_folder_size(path):
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(path):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                except (OSError, FileNotFoundError):
                    pass
        return total_size
    
    current_size = get_folder_size(folder_path)
    
    # 如果未超過限制，直接返回
    if current_size <= max_size_bytes:
        return
    
    print(f"Debug 資料夾大小 {current_size / 1024 / 1024:.2f} MB 超過限制 {max_size_mb} MB，開始清理舊檔案...")
    
    # 收集所有檔案及其修改時間
    files_with_mtime = []
    for dirpath, dirnames, filenames in os.walk(folder_path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            try:
                mtime = os.path.getmtime(filepath)
                size = os.path.getsize(filepath)
                files_with_mtime.append((filepath, mtime, size))
            except (OSError, FileNotFoundError):
                pass
    
    # 按修改時間排序（從舊到新）
    files_with_mtime.sort(key=lambda x: x[1])
    
    # 刪除舊檔案直到大小符合限制
    deleted_count = 0
    for filepath, mtime, size in files_with_mtime:
        if current_size <= max_size_bytes:
            break
        try:
            os.remove(filepath)
            current_size -= size
            deleted_count += 1
        except (OSError, FileNotFoundError):
            pass
    
    print(f"已刪除 {deleted_count} 個舊檔案，當前資料夾大小 {current_size / 1024 / 1024:.2f} MB")

# 註冊訊號處理器，處理 Ctrl+C 和終止訊號
signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

def main():
    """
    主程式函數
    
    功能：
    1. 載入配置檔案
    2. 初始化環境和參數
    3. 使用 YOLO 模型持續偵測螢幕
    4. 根據配置執行對應動作
    5. 記錄所有偵測結果和相關資訊
    """
    # 載入配置
    config = load_config()
    
    # 命令列參數可覆寫視窗過濾設定
    if "D" in sys.argv:
        config['window_filter']['enabled'] = False
    
    # 取得主機名稱並建立除錯資料夾
    hostname = get_hostname()
    debug_folder_name = config.get('output', {}).get('debug_folder_name', 'debug')
    debug_folder = os.path.join(hostname, debug_folder_name)
    os.makedirs(debug_folder, exist_ok=True)
    
    # 清理舊檔案，確保資料夾大小不超過 50MB
    max_folder_size = config.get('output', {}).get('max_folder_size_mb', 50)
    cleanup_old_files(debug_folder, max_folder_size)

    # 取得螢幕解析度
    screen_width, screen_height = pyautogui.size()
    print(f"螢幕解析度: {screen_width}x{screen_height}")
    print(f"檔案將存放於: {debug_folder}")
    
    # 從配置獲取目標類別
    target_classes = config.get('target_classes', [])
    confidence_threshold = config.get('model', {}).get('confidence_threshold', 0.7)
    scan_interval = config.get('timing', {}).get('scan_interval', 1.0)
    require_all_classes = config.get('detection', {}).get('require_all_classes', True)
    
    print(f"目標類別: {target_classes}")
    print(f"信心度閾值: {confidence_threshold}")
    print(f"視窗過濾: {config.get('window_filter', {}).get('enabled', True)}")

    variables_to_log = {
        "hostname": hostname,
        "debug_folder": debug_folder,
        "screen_width": screen_width,
        "screen_height": screen_height,
        "target_classes": target_classes,
        "config": config
    }
    save_variables_to_txt(debug_folder, variables_to_log)

    with mss.mss() as sct:
        monitor = sct.monitors[0]  # 全螢幕
        try:
            while not stop_event.is_set():
                # 檢查視窗過濾條件
                if not should_process_window(config):
                    time.sleep(scan_interval)
                    continue

                # 擷取螢幕
                sct_img = sct.grab(monitor)
                img_np = np.array(sct_img)[:, :, :3]  # 去除 alpha 通道，BGR 格式

                # 執行 YOLO 偵測
                results = model(img_np, verbose=False)

                for result in results:
                    boxes = result.boxes
                    xyxy = boxes.xyxy.cpu().numpy()
                    cls_ids = boxes.cls.cpu().numpy()
                    confs = boxes.conf.cpu().numpy()

                    detected_class_names = [model.names[int(cid)] for cid in cls_ids]

                    # 檢查是否需要偵測所有類別
                    if require_all_classes:
                        if not check_all_classes_detected(detected_class_names, target_classes):
                            continue
                        print(f"同時偵測到所有目標類別 {target_classes}，開始執行後續動作")

                    # 處理每個偵測結果
                    for i in range(len(xyxy)):
                        class_id = int(cls_ids[i])
                        class_name = model.names[class_id]
                        confidence = confs[i]
                        
                        # 檢查信心度閾值
                        if confidence <= confidence_threshold:
                            continue
                        
                        # 計算邊界框資訊
                        xmin, ymin, xmax, ymax = xyxy[i]
                        x_center = (xmin + xmax) / 2
                        y_center = (ymin + ymax) / 2
                        timestamp = time.strftime("%Y%m%d_%H%M%S")
                        img_path = os.path.join(debug_folder, f"{timestamp}.jpg")
                        txt_path = os.path.join(debug_folder, f"{timestamp}.txt")
                        
                        # 儲存 YOLO 格式標註
                        if config.get('output', {}).get('save_yolo_format', True):
                            save_yolo_txt(txt_path, class_id, (xmin, ymin, xmax, ymax), screen_width, screen_height)
                        
                        # 記錄偵測變數
                        if config.get('output', {}).get('save_variables_log', True):
                            save_variables_to_txt(debug_folder, {
                                "class_name": class_name,
                                "confidence": float(confidence),
                                "xmin": float(xmin),
                                "ymin": float(ymin),
                                "xmax": float(xmax),
                                "ymax": float(ymax),
                                "x_center": float(x_center),
                                "y_center": float(y_center),
                                "screen_width": screen_width,
                                "screen_height": screen_height
                            })
                        
                        # 執行對應動作
                        action_executed = execute_action(config, class_name, x_center, y_center, sct_img, img_path)
                        
                        # 記錄動作結果
                        if action_executed:
                            save_variables_to_txt(debug_folder, {
                                "action_executed": True,
                                "class_name": class_name,
                                "xyxy": xyxy.tolist(),
                                "target_classes": target_classes,
                                "img_path": img_path,
                                "txt_path": txt_path
                            })

                time.sleep(scan_interval)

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
