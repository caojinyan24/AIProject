#!/bin/bash

# 检查Python版本
echo "正在检查Python环境..."
PYTHON_VERSION=$(python3 --version 2>&1)
echo "当前Python版本: $PYTHON_VERSION"

# 检查是否使用Homebrew安装的Python
if [[ $(which python3) == *"homebrew"* ]]; then
  echo "您使用的是Homebrew安装的Python"
  echo "\n安装Tkinter的方法："
  echo "1. 使用Homebrew安装Tk："
  echo "   brew install python-tk"
  echo "\n或者："
  echo "2. 重新安装包含Tk支持的Python："
  echo "   brew reinstall python"
  echo "\n或者："
  echo "3. 安装XQuartz（某些情况下可能需要）："
  echo "   brew install --cask xquartz"
else
  echo "您使用的是系统Python或其他来源的Python"
  echo "\n安装Tkinter的方法："
  echo "1. 如果是macOS Monterey或更高版本，尝试安装Command Line Tools："
  echo "   xcode-select --install"
  echo "\n或者："
  echo "2. 安装XQuartz："
  echo "   brew install --cask xquartz"
  echo "\n或者："
  echo "3. 建议使用Homebrew安装完整的Python："
  echo "   brew install python"
fi

# 提供使用指南
cat << EOF

安装完成后，您可以再次尝试运行单词记忆应用：
   python3 vocabulary_app.py

如果仍然遇到问题，建议参考README.md中的说明，或者使用其他图形界面库如PyQt或wxPython。
EOF