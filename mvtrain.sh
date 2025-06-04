folder="./train"
mkdir -p "$folder"  # 確保 train 資料夾存在
# 刪除 train 資料夾中以 G 開頭的 jpg 或 txt 檔案
find "$folder" -type f \( -name "G*.jpg" -o -name "G*.txt" \) -exec rm -f {} \;
# 從其他目錄（排除 train）尋找並移動符合條件的檔案到 train
find . -path "$folder" -prune -o -type f \( -name "G*.jpg" -o -name "G*.txt" \) -exec cp -f {} "$folder"/ \;
