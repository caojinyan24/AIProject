#!/bin/bash
# 安装必要的Python依赖库

# 获取当前脚本所在目录
dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 切换到脚本所在目录
cd "$dir"

# 安装requests库
pip3 install requests

# 检查安装是否成功
if python3 -c "import requests" 2>/dev/null; then
    echo "\n依赖安装成功！"
else
    echo "\n安装失败，请尝试使用以下命令手动安装："
    echo "pip3 install requests"
fi

# 保持终端窗口打开
echo "\n按Enter键关闭窗口..."
read -p ""