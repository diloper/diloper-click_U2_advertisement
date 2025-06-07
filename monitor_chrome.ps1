# 設定 Python 腳本路徑
$pythonScript = "C:\Users\User\Train-and-Deploy-YOLO-Models\mouse_detect.py"

# 設定 Anaconda Python 執行路徑（請依你本機安裝路徑調整）
$condaPython = "C:\Users\User\miniconda3\python.exe"

# 用來存放 Python 程序物件
$pythonProcess = $null

while ($true) {
    # 檢查是否有 chrome.exe 執行中
    $chromeRunning = Get-Process -Name chrome -ErrorAction SilentlyContinue

    if ($chromeRunning -and -not $pythonProcess) {
        # Chrome 有執行且 Python 尚未啟動，啟動 Python 腳本
        Write-Host "Chrome opened ，start U-tool"
        $pythonProcess = Start-Process -FilePath $condaPython -ArgumentList $pythonScript -PassThru
    }
    elseif (-not $chromeRunning -and $pythonProcess) {
        # Chrome 已關閉且 Python 腳本仍在執行，終止 Python 腳本
        Write-Host "Chrome closed，stop  U-tool"
        Stop-Process -Id $pythonProcess.Id -Force
        $pythonProcess = $null
    }

    Start-Sleep -Seconds 2
}
