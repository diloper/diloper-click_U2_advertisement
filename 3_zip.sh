#!/bin/bash
folder1="./images"
mkdir -p "$folder1"  # 確保 train 資料夾存在
# 刪除 train 資料夾中以 G 開頭的 jpg 或 txt 檔案
find "$folder1" -type f \( -name "G*.jpg" -o -name "G*.txt" \) -exec rm -f {} \;
# 從其他目錄（排除 train）尋找並移動符合條件的檔案到 train
find . -path "$folder1" -prune -o -type f -name "G*.jpg"  -exec cp -f {} "$folder1"/ \;


folder2="./labels"
mkdir -p "$folder2"  # 確保 train 資料夾存在
# 刪除 train 資料夾中以 G 開頭的 jpg 或 txt 檔案
find "$folder2" -type f \( -name "G*.jpg" -o -name "G*.txt" \) -exec rm -f {} \;
# 從其他目錄（排除 train）尋找並移動符合條件的檔案到 train
find . -path "$folder2" -prune -o -type f  -name "G*.txt"  -exec cp -f {} "$folder2"/ \;



folder="./images/"  # 
for file in "$folder"/G*; do
  # 確保是檔案且存在（避免無匹配時 G* 被當作字面量）
  [[ -f "$file" ]] || continue
  
  # 替換 G 為 A 到 F 並複製
  for char in {A..F}; do
    new_file="${file/G/$char}"
    cp -f -v "$file" "$new_file"
  done
done

folder="./labels/"  # 
for file in "$folder"/G*; do
  # 確保是檔案且存在（避免無匹配時 G* 被當作字面量）
  [[ -f "$file" ]] || continue
  
  # 替換 G 為 A 到 F 並複製
  for char in {A..F}; do
    new_file="${file/G/$char}"
    cp -f -v "$file" "$new_file"
  done
done

#壓縮
zip -r data.zip ${folder1} ${folder2} classes.txt