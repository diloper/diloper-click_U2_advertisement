#多筆txt 合併且分行，再將合併後的檔案進行 依照yolo 座標 X,Y 數值 由小到大進行排列
# 清空或建立目標合併檔案

folder="./WINDOWS-VHV9I1A/CHTVS90/"  # 指定目錄，這裡用當前目錄

touch "$folder"/merged_file.txt
touch "$folder"/merged_sorted.txt
touch "$folder"/merged_sorted_updated.txt
> "$folder"/merged_file.txt
> "$folder"/merged_sorted.txt
> "$folder"/merged_sorted_updated.txt
# 迴圈讀取所有符合條件的檔案
for file in "$folder"/screenshot_*.txt; do
  cat "$file" >> "$folder"merged_file.txt
  echo "" >> "$folder"merged_file.txt  # 加入換行分隔
done
sort -k2,2n -k3,3n "$folder"/merged_file.txt
# 依照 X（第2欄）、Y（第3欄）排序
sort -k2,2n -k3,3n "$folder"/merged_file.txt > "$folder"/merged_sorted.txt

# 讀取用戶輸入的起始編號
read -p "請輸入起始編號（數字）: " start_num

# 使用 awk 將第一欄改為從用戶輸入的起始編號開始遞增的編號
awk -v start="$start_num" '{
    $1 = start + NR - 1;    # 第一欄編號從 start 開始，依行數遞增
    print $0
}' "$folder"/merged_sorted.txt > "$folder"/merged_sorted_updated.txt


# 讀取 merged_sorted.txt 建立 X,Y -> class_id 映射
declare -A xy_to_class
while read -r class x y w h; do
    key="${x}_${y}"
    xy_to_class[$key]=$class

done < "$folder"/merged_sorted_updated.txt

# 更新所有 screenshot_*.txt 檔案的 class_id
for f in "$folder"/screenshot_*.txt; do
    awk -v OFS=" " -v xy_map="$(declare -p xy_to_class)" '
    BEGIN {
        # 將 bash 傳入的 xy_to_class 陣列轉成 awk 陣列
        split(xy_map, parts, " ")
        for (i=1; i<=length(parts); i++) {
            if (parts[i] ~ /^\[.*\]=/) {
                split(parts[i], kv, "=")
                key = kv[1]
                gsub(/[\[\]]/, "", key)
                val = kv[2]
                xy_arr[key] = val
            }
        }
    }
    {
        key = $2"_"$3
        if (key in xy_arr) {
            $1 = xy_arr[key]
        }
        print
    }
    ' "$f" > tmp && mv tmp "$f"
done



# for f in screenshot_*.txt; do
    # sed -i 's/"//g' "$f"
# done
for f in "$folder"/screenshot_*.txt; do

    # 1. 移除所有雙引號
    sed -i 's/"//g' "$f"
    #不會保留任何換行。
    tr -d '\n' < "$f" > tmp && mv tmp "$f"
done


rm "$folder"/merged_file.txt
rm "$folder"/merged_sorted.txt
rm "$folder"/merged_sorted_updated.txt