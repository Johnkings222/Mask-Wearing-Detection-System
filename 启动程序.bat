@echo off
chcp 65001 >nul
echo ========================================
echo    人脸口罩检测系统
echo    Face Mask Detection System
echo ========================================
echo.
echo 正在启动程序...
echo Starting application...
echo.

cd /d %~dp0
python mask_wearing_detection_gui.py

if errorlevel 1 (
    echo.
    echo ========================================
    echo 程序运行出错！
    echo Application error occurred!
    echo ========================================
    echo.
    echo 可能的原因：
    echo 1. Python 未安装或未添加到 PATH
    echo 2. 缺少依赖包，请运行: pip install -r requirements.txt
    echo 3. 摄像头被占用或权限不足
    echo.
)

pause
