@echo off
REM 啟動Anaconda base環境 %WINDIR%\System32\cmd.exe "/K" C:\Users\User\miniconda3\Scripts\activate.bat C:\Users\User\miniconda3
CALL C:\Users\User\miniconda3\Scripts\activate.bat C:\Users\User\miniconda3

REM 切換到python腳本所在目錄（請改成top.py所在路徑）
REM cd /d E:\path\to\your\script

REM pythonw.exe：執行時不會開啟命令視窗，適合背景執行或GUI程式。
pythonw mouse_detect.py

REM 執行完後暫停，方便看結果（可選）
REM pause



