#!/bin/bash

# folder="./WINDOWS-VHV9I1A/CHTVS80/"
folder=$1
# 建立或清空合併檔案
> "$folder"/merged_file.txt
> "$folder"/merged_sorted.txt
> "$folder"/merged_sorted_updated.txt

# 合併所有 screenshot_*.txt 檔案，並在每個檔案後加換行
for file in "$folder"/screenshot_*.txt; do
  cat "$file" >> "$folder"/merged_file.txt
  echo "" >> "$folder"/merged_file.txt
done

# 依照第2欄(X座標)、第3欄(Y座標)數值排序，輸出到 merged_sorted.txt
sort -k2,2n -k3,3n "$folder"/merged_file.txt > "$folder"/merged_sorted.txt

# 讀取用戶輸入的起始編號
read -p "請輸入起始編號（數字）: " start_num

# 使用 awk 將第一欄改為從用戶輸入的起始編號開始遞增的編號
awk -v start="$start_num" '{
    $1 = start + NR - 1;
    print $0
}' "$folder"/merged_sorted.txt > "$folder"/merged_sorted_updated.txt

# 建立 X_Y -> class_id 映射檔案（中間檔）
awk '{ print $2"_"$3, $1 }' "$folder"/merged_sorted_updated.txt > "$folder"/xy_class_map.txt

# 更新所有 screenshot_*.txt 檔案的 class_id
for f in "$folder"/screenshot_*.txt; do
    awk -v mapfile="$folder/xy_class_map.txt" '
    BEGIN {
        while ((getline < mapfile) > 0) {
            xy_class[$1] = $2
        }
        close(mapfile)
    }
    {
        key = $2"_"$3
        if (key in xy_class) {
            $1 = xy_class[key]
        }
        print
    }
    ' "$f" > tmp && mv tmp "$f"
done

# 移除所有雙引號，保留換行
for f in "$folder"/screenshot_*.txt; do
    sed -i 's/"//g' "$f"
done

# 可視需求刪除中間檔案
rm "$folder"/merged_file.txt "$folder"/merged_sorted.txt "$folder"/merged_sorted_updated.txt "$folder"/xy_class_map.txt

./2_merge.sh $folder