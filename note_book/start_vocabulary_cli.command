#!/bin/bash
# 获取当前脚本所在目录
dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 切换到脚本所在目录
cd "$dir"
# 运行命令行版本的背单词程序
python3 vocabulary_cli.py
# 保持终端窗口打开
echo "
程序已结束。按Enter键关闭窗口..."
read -p ""