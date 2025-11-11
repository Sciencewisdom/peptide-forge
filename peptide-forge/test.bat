@echo off
REM 快速测试脚本

echo ================================================
echo    PeptideForge 功能测试
echo ================================================
echo.

REM 激活虚拟环境
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo 警告: 虚拟环境不存在，使用系统Python
)

echo 运行测试...
echo.

python run_test.py

echo.
echo ================================================
pause
