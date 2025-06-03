#!/bin/bash

folder="./WINDOWS-VHV9I1A/chtlogin100/"  # 指定目錄，這裡用當前目錄

# 遍歷該目錄下所有 .txt 檔案
for file in "$folder"/*.txt; do
  e=$(basename "$file")
  echo "${e}"
  # 判斷檔名是否以 G 或 g 開頭，若是則跳過
  if [[ "$e" =~ ^[Gg] ]]; then
    continue
  fi

  filename="G${e}"
  touch "${folder}${filename}"
  echo "=== 讀取檔案: $file ==="
  # 讀取並輸出檔案內容
  for Lfile in "$folder"/*.txt; do
	eLfile=$(basename "$Lfile")
	if [[ "$eLfile" =~ ^[Gg] ]]; then
	  cat "$file" >> "${folder}${eLfile}"
		echo "" >> "${folder}${eLfile}"
	fi
  done
done



