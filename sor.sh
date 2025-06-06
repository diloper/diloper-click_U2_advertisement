#多筆txt 合併且分行，再將合併後的檔案進行 依照yolo 座標 X,Y 數值 由小到大進行排列
# 清空或建立目標合併檔案
> merged_file.txt

# 迴圈讀取所有符合條件的檔案
for file in screenshot_*.txt; do
  cat "$file" >> merged_file.txt
  echo "" >> merged_file.txt  # 加入換行分隔
done
sort -k2,2n -k3,3n merged_file.txt
# 依照 X（第2欄）、Y（第3欄）排序
sort -k2,2n -k3,3n merged_file.txt > merged_sorted.txt

# 使用 awk 重新編號第一欄為排序序號（從0開始）
awk '{
    $1=NR-1;    # 將第一欄改為行號-1，從0開始編號
    print $0
}' merged_sorted.txt > merged_sorted_updated.txt

