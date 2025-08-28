#!/bin/bash

# 获取当前脚本所在目录
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# 切换到应用程序目录
cd "$DIR"

# 运行Python应用
python3 vocabulary_app.py

# 保持终端窗口打开，直到用户按下任意键
read -n 1 -s -r -p "按任意键退出..."