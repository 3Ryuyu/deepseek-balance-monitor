' DeepSeek 余额监控 - 后台无黑框启动脚本
' 双击运行：以 pythonw.exe 隐藏启动 balance_monitor.py
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
Set ws = CreateObject("WScript.Shell")
ws.CurrentDirectory = dir
ws.Run "pythonw.exe balance_monitor.py", 0, False
