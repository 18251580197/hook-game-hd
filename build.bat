@echo off
chcp 65001 >nul
echo ========================================
echo  铁钩船长 HD - 打包工具
echo ========================================
echo.
echo 第一步：安装依赖...
pip install -r requirements.txt
echo.
echo 第二步：打包成 exe ...
pip install pyinstaller
pyinstaller --onefile --windowed --name "铁钩船长HD" --icon icon.ico main.py 2>nul
pyinstaller --onefile --windowed --name "HookHD" main.py
echo.
echo ========================================
echo 打包完成！exe 文件在 dist\HookHD.exe
echo ========================================
pause
