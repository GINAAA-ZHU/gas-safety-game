@echo off
REM 一键推送隐藏小游戏到魔搭创空间
REM 使用方法：双击运行即可

set TOKEN=ms-a6da45b8-2c8c-4f4b-b830-7fd75c1b606c
set REPO=IAMGINAA/gas-safety-game
set LOCAL_DIR=G:\菜鸟的编程\隐患小游戏\deploy\modelscope

echo ================================================
echo  推送隐藏小游戏到魔搭创空间
echo  仓库: %REPO%
echo  本地目录: %LOCAL_DIR%
echo ================================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 python，请确保 python 已安装并加入 PATH
    pause
    exit /b 1
)

python -c "import modelscope" 2>nul
if errorlevel 1 (
    echo [信息] modelscope SDK 未安装，正在安装...
    python -m pip install modelscope -q -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo [步骤1] 同步代码到本地部署目录...
xcopy /Y /E "G:\菜鸟的编程\隐患小游戏\app.py" "%LOCAL_DIR%\app.py" >nul
xcopy /Y /E "G:\菜鸟的编程\隐患小游戏\components\game_component\index.html" "%LOCAL_DIR%\components\game_component\index.html" >nul
echo   完成：代码已同步

echo.
echo [步骤2] 上传文件到魔搭创空间...
python - << "EOF"
import os
import sys

TOKEN = "ms-a6da45b8-2c8c-4f4b-b830-7fd75c1b606c"
REPO = "IAMGINAA/gas-safety-game"
LOCAL_DIR = r"G:\菜鸟的编程\隐患小游戏\deploy\modelscope"

os.environ["MODELSCOPE_API_TOKEN"] = TOKEN

from modelscope.hub.api import HubApi

api = HubApi()
api.login(token=TOKEN)

print(f"正在推送 {LOCAL_DIR} -> {REPO} ...")

api.push_model(
    model_name=REPO,
    model_dir=LOCAL_DIR,
    revision="master",
    commit_message="自动更新 via deploy.bat"
)

print("✅ 推送成功！")
print(f"🌐 访问地址: https://www.modelscope.cn/studios/{REPO}")
EOF

if errorlevel 1 (
    echo [错误] 推送失败，请检查 Token 和网络连接
    pause
    exit /b 1
)

echo.
echo ================================================
echo  推送完成！
echo  游戏地址: https://www.modelscope.cn/studios/%REPO%
echo ================================================
pause
