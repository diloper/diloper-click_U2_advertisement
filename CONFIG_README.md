# 配置檔案說明 (config.json)

## 重構說明

已將 `mouse_detect.py` 中的硬編碼 if 條件改為使用 JSON 配置檔案驅動，主要改進：

### 1. **減少 if 巢狀層級**
   - **原本**：5-6 層 if 巢狀
   - **現在**：最多 2-3 層，使用提前返回 (early return) 模式

### 2. **配置驅動架構**
   - 所有判斷條件都從 `config.json` 讀取
   - 支援運行時修改配置而無需修改程式碼
   - 添加預設配置備援機制

### 3. **新增功能函數**
   - `load_config()`: 載入配置檔案，帶錯誤處理
   - `should_process_window()`: 集中視窗過濾邏輯
   - `check_all_classes_detected()`: 檢查類別偵測
   - `execute_action()`: 統一動作執行邏輯

---

## 配置檔案結構

```json
{
  "model": {
    "path": "my_model.pt",              // YOLO 模型路徑
    "confidence_threshold": 0.7          // 信心度閾值 (0-1)
  },
  
  "window_filter": {
    "enabled": true,                     // 是否啟用視窗過濾
    "title_contains": "YouTube"          // 視窗標題必須包含的文字
  },
  
  "target_classes": [                    // 要偵測的目標類別列表
    "MMs_peanut",
    "airheads"
  ],
  
  "actions": {                           // 各類別對應的動作配置
    "MMs_peanut": {
      "action_type": "click",            // 動作類型: "click", "none"
      "move_mouse": true,                // 是否移動滑鼠
      "save_screenshot": true            // 是否保存截圖
    },
    "airheads": {
      "action_type": "none",
      "move_mouse": false,
      "save_screenshot": false
    }
  },
  
  "detection": {
    "require_all_classes": true          // 是否要求同時偵測所有類別
  },
  
  "timing": {
    "scan_interval": 1.0,                // 掃描間隔（秒）
    "mouse_move_duration": 0             // 滑鼠移動持續時間（秒）
  },
  
  "output": {
    "debug_folder_name": "debug",        // 除錯資料夾名稱
    "save_yolo_format": true,            // 是否保存 YOLO 格式標註
    "save_variables_log": true,          // 是否保存變數記錄
    "max_folder_size_mb": 50             // 資料夾大小限制（MB），超過會自動刪除舊檔案
  }
}
```

---

## 使用方式

### 基本使用
```bash
python mouse_detect.py
```

### 停用視窗過濾
```bash
python mouse_detect.py D
```

### 修改配置
直接編輯 `config.json` 檔案即可，程式會自動讀取最新配置。

---

## 程式碼改進對比

### 原本的巢狀結構（簡化版）
```python
if not no_youtube_filter:
    if "YouTube" not in title:
        continue
        
if all(tc in detected_class_names for tc in target_classes):
    for i in range(len(xyxy)):
        if confidence > 0.7:
            # 處理邏輯
            if class_name == 'MMs_peanut':
                # 執行動作
```

### 重構後的平面結構
```python
# 提前檢查並返回
if not should_process_window(config):
    continue

# 提前檢查並返回
if require_all_classes:
    if not check_all_classes_detected(...):
        continue

# 提前檢查並返回        
if confidence <= confidence_threshold:
    continue

# 統一處理
execute_action(config, class_name, ...)
```

---

## 優勢

1. **可維護性提升**：配置與程式碼分離
2. **可讀性改善**：減少巢狀，邏輯更清晰
3. **靈活性增強**：無需修改程式碼即可調整行為
4. **擴展性更好**：輕鬆添加新類別和動作
5. **錯誤處理**：配置檔案讀取失敗時使用預設值

---

## 注意事項

- 確保 `config.json` 與 `mouse_detect.py` 在同一目錄
- 修改配置後需重新啟動程式
- 配置檔案格式錯誤時會使用預設配置並顯示警告
- 支援 UTF-8 編碼的中文註解
