@echo off
echo 建立小虹秘書排程器開機自動啟動...
schtasks /create /tn "XiaohongScheduler" /tr "pythonw C:\claudeworkspace\xiaohong-win\scheduler.py" /sc onlogon /rl highest /f
echo 完成！小虹秘書排程器將在登入時自動啟動。
pause
