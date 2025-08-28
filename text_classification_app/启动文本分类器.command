#!/bin/bash

# 获取脚本所在目录的绝对路径
APP_DIR="$(cd "$(dirname "$0")" && pwd)"

# 输出当前状态信息
echo "文本分类应用程序启动器"
echo "==================="
echo "应用程序目录: $APP_DIR"
echo "当前用户: $(whoami)"
echo "正在尝试启动应用程序，请稍候..."
echo ""

# 检查并设置文件权限
echo "正在检查并设置文件权限..."
chmod +x "$APP_DIR/dist/textclassifier.app/Contents/MacOS/textclassifier" 2>/dev/null
chmod +x "$APP_DIR/src/desktop_app.py" 2>/dev/null

# 方法1：尝试使用绝对路径运行打包的应用程序
echo "方法1: 尝试使用绝对路径运行打包的应用程序..."
"$APP_DIR/dist/textclassifier.app/Contents/MacOS/textclassifier"
if [ $? -eq 0 ]; then
    echo "应用程序已成功启动！"
    echo ""
    echo "按回车键退出..."
    read -r
    exit 0
else
    echo "❌ 打包的应用程序运行失败（可能是Gatekeeper安全限制）"
fi

echo ""

echo "正在尝试其他启动方法..."

echo "\n方法2: 尝试使用open命令打开应用程序包..."
open "$APP_DIR/dist/textclassifier.app"
if [ $? -eq 0 ]; then
    echo "✅ 已成功请求系统打开应用程序包"
    echo "请注意：系统可能会弹出安全提示，请点击'打开'按钮"
    echo ""
    echo "按回车键退出..."
    read -r
    exit 0
else
    echo "❌ 使用open命令打开应用程序包失败"
fi

echo ""

echo "方法3: 尝试使用Python直接运行源代码..."
# 使用完整的Python路径并设置PYTHONPATH
echo "正在查找Python解释器..."
PYTHON_CMD=$(which python3)
echo "找到Python解释器: $PYTHON_CMD"

# 尝试运行Python脚本，但添加额外的安全设置
cd "$APP_DIR"
export PYTHONPATH="$APP_DIR/src:$PYTHONPATH"
echo "正在运行: $PYTHON_CMD src/desktop_app.py"
echo "当前工作目录: $(pwd)"
echo "Python路径: $PYTHON_CMD"
echo "PYTHONPATH: $PYTHONPATH"
$PYTHON_CMD src/desktop_app.py
if [ $? -eq 0 ]; then
    echo "✅ 应用程序已成功启动！"
    echo ""
    echo "按回车键退出..."
    read -r
    exit 0
else
    echo "❌ Python脚本运行失败，错误信息可能已显示在上方"
fi

echo ""
echo "❌ 所有启动方法均失败！"
echo ""
echo "🔧 解决方案建议："
echo "1. 右键点击 dist/textclassifier.app 文件，选择'打开'"
echo "2. 在弹出的安全提示中，点击'打开'按钮"
echo "3. 如果仍然无法打开，请在系统偏好设置 → 安全性与隐私 → 通用中查看并允许此应用程序"
echo ""
echo "📋 详细错误信息："
echo "- 应用程序目录: $APP_DIR"
echo "- Python解释器: $PYTHON_CMD"
echo "- 错误可能是由于macOS的Gatekeeper安全限制导致的"
echo ""
echo "按回车键退出..."
read -r