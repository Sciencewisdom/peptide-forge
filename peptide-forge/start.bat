@echo off
REM PeptideForge 快速启动脚本

echo ================================================
echo    PeptideForge - AI多肽设计平台
echo ================================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo [1/3] 创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo 错误: 无法创建虚拟环境
        pause
        exit /b 1
    )
    echo 虚拟环境创建成功!
) else (
    echo [1/3] 虚拟环境已存在
)

echo.
echo [2/3] 激活虚拟环境...
call venv\Scripts\activate.bat

echo.
echo [3/3] 检查依赖...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖包...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 错误: 依赖安装失败
        pause
        exit /b 1
    )
    echo 依赖安装完成!
) else (
    echo 依赖已安装
)

echo.
echo ================================================
echo    启动应用...
echo ================================================
echo.
echo 浏览器将自动打开 http://localhost:8501
echo 按 Ctrl+C 停止应用
echo.

streamlit run app.py

pause
