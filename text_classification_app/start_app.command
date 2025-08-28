#!/bin/bash
# 文本分类器启动脚本

# 获取当前脚本所在目录
APP_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# 启动应用程序
open "$APP_DIR/dist/文本分类器.app"

# 如果直接运行.app文件失败，可以尝试直接运行可执行文件
# 如果需要调试，可以取消下面这行的注释
# "./$APP_DIR/dist/文本分类器.app/Contents/MacOS/文本分类器"

# 等待命令执行完成
exit 0