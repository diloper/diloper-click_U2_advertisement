#!/bin/bash
#There is only one file YOLO txt, no need to do merge
# folder="./WINDOWS-VHV9I1A/chtvspopup/"
folder=$1

# 遍歷指定目錄下所有副檔名為 .jpg 的檔案
for file in "$folder"/*.jpg; do
  # 取得檔名（不含路徑）
  e=$(basename "$file")
  # 印出目前處理的檔名
  echo "${e}"
  
  # 判斷檔名是否以 G 或 g 開頭，若是則跳過該檔案不處理
  if [[ "$e" =~ ^[Gg] ]]; then
    continue
  fi
  
  # 判斷檔名是否以 T.jpg 結尾，若是則跳過該檔案不處理
  if [[ "$e" == *T.jpg ]]; then
    echo "檔名以 T 結尾，跳過處理"
    continue
  fi
  
  # 新檔名，在原檔名前加上字母 G
  filename="G${e}"
  
  # 複製檔案，來源為原檔案，目標為加了 G 的新檔名
  cp "${folder}${e}" "${folder}${filename}"
done


# 遍歷指定目錄下所有副檔名為 .txt 的檔案
for file in "$folder"/*.txt; do
  # 取得檔名（不含路徑）
  e=$(basename "$file")
  # 印出目前處理的檔名
  echo "${e}"
  
  # 判斷檔名是否以 G 或 g 開頭，若是則跳過該檔案不處理
  if [[ "$e" =~ ^[Gg] ]]; then
    continue
  fi
  
  # 判斷檔名是否以 T.txt 結尾，若是則跳過該檔案不處理
  if [[ "$e" == *T.txt ]]; then
    echo "檔名以 T 結尾，跳過處理"
    continue
  fi
  
  # 新檔名，在原檔名前加上字母 G
  filename="G${e}"
  
  # 複製檔案，來源為原檔案，目標為加了 G 的新檔名
  cp "${folder}${e}" "${folder}${filename}"
done