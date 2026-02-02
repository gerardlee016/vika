@echo off
echo ============================================
echo    AI 化学实验平台 - 快速启动脚本
echo ============================================
echo.

echo [1] 安装依赖
echo [2] 运行演示
echo [3] 启动API服务
echo [4] 运行测试
echo [5] 退出
echo.
set /p choice=请选择操作 (1-5): 

if %choice%==1 goto install
if %choice%==2 goto demo
if %choice%==3 goto api
if %choice%==4 goto test
if %choice%==5 goto exit

echo 无效选择
goto end

:install
echo 正在安装依赖...
pip install -r requirements.txt
echo 依赖安装完成!
pause
goto end

:demo
echo 正在运行演示...
python demo.py
pause
goto end

:api
echo 正在启动API服务...
echo 访问地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
python -m chemistry_platform.api.main
pause
goto end

:test
echo 正在运行测试...
pytest tests/ -v
pause
goto end

:exit
echo 再见!

:end