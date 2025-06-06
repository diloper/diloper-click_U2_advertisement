#!/bin/bash

# folder="./WINDOWS-VHV9I1A/CHTVS90/"   # 指定目錄，這裡用當前目錄
folder=$1
find "$folder" -type f \( -name "G*.jpg" -o -name "G*.txt" \) -exec rm -f {} \;
# 遍歷該目錄下所有 .txt 檔案
for file in "$folder"/*.txt; do
  e=$(basename "$file")
  echo "${e}"

  # 判斷檔名是否以 G 或 g 開頭，若是則跳過
  if [[ "$e" =~ ^[Gg] ]]; then
    continue
  fi

  filename="G${e}"
  touch "${folder}/${filename}"
done


# 使用 find 找出子目錄中符合條件的檔案，並用 while 讀取
find "$folder" -type f -name "screenshot_*.txt" | while IFS= read -r file; do
  echo "找到檔案：$file"

  find "$folder" -type f -name "G*.txt" | while IFS= read -r efile; do
    echo "找到檔案G：$efile"
    cat "$file" >> "$efile"
	echo "" >> "$efile"
  done
done



# 遍歷該目錄下所有 .jpg 檔案
for file in "$folder"/*.jpg; do
  e=$(basename "$file")
  echo "${e}"
  # 判斷檔名是否以 G 或 g 開頭，若是則跳過
  if [[ "$e" =~ ^[Gg] ]]; then
    continue
  fi
  
	# 判斷檔名是否以 T 結尾
	if [[ "$e" == *T.jpg ]]; then
	  echo "檔名以 T 結尾，跳過處理"
	continue
	fi
  filename="G${e}"
  cp "${folder}${e}" "${folder}${filename}"
done


