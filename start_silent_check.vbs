Set WshShell = CreateObject("WScript.Shell")
Set objWMIService = GetObject("winmgmts:\\.\root\cimv2")

' 檢查 pythonw.exe 是否已在運行 tray_wrapper.py
Dim isRunning
isRunning = False

Set colProcesses = objWMIService.ExecQuery("Select * from Win32_Process Where Name = 'pythonw.exe'")
For Each objProcess in colProcesses
    If InStr(LCase(objProcess.CommandLine), "tray_wrapper.py") > 0 Then
        isRunning = True
        Exit For
    End If
Next

' 如果沒有運行，則啟動程式
If Not isRunning Then
    command = "cmd /c """ & "C:\Users\User\miniconda3\Scripts\activate.bat C:\Users\User\miniconda3 && cd /d C:\Users\User\Train-and-Deploy-YOLO-Models && pythonw tray_wrapper.py" & """"
    ' 0 = 隱藏窗口, False = 不等待執行完成
    WshShell.Run command, 0, False
End If

Set colProcesses = Nothing
Set objWMIService = Nothing
Set WshShell = Nothing
