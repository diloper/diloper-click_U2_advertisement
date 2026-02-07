@echo off
REM Activate Anaconda base environment
CALL C:\Users\User\miniconda3\Scripts\activate.bat C:\Users\User\miniconda3

REM 切換到工作目錄（請改成 tray_wrapper.py 所在的路徑）
cd /d C:\Users\User\Train-and-Deploy-YOLO-Models
REM chrome.exe is running, check if pythonw is already started; if not, start it
tasklist /FI "IMAGENAME eq pythonw.exe" | find /I "pythonw.exe" >nul
if errorlevel 1 (
	start "" pythonw tray_wrapper.py
)
REM Change to the directory where the python script is located (please replace with the path to tray_wrapper.py.py)
REM cd /d E:\path\to\your\script



REM Wait 10 seconds before checking again
REM timeout /t 10 /nobreak >nul

REM goto check_loop
