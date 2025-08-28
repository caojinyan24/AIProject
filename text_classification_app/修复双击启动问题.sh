#!/bin/bash

# 修复文本分类器应用程序双击启动问题的脚本

# 获取脚本所在目录的绝对路径
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_PATH="$SCRIPT_DIR/dist/textclassifier.app"

# 输出欢迎信息
clear
cat << "EOF"
=====================================================
     文本分类器应用程序 - 双击启动问题修复工具
=====================================================

这个工具将帮助您解决在macOS上无法通过双击打开应用程序的问题。
问题原因是macOS的Gatekeeper安全限制，默认阻止未认证的第三方应用程序。

EOF

# 检查应用程序是否存在
if [ ! -d "$APP_PATH" ]; then
    echo "❌ 错误：未找到应用程序包 $APP_PATH"
    echo "请确保您已成功构建应用程序，然后再运行此脚本。"
    read -p "按回车键退出..." -n 1 -s
    exit 1
fi

# 显示当前状态
echo "当前状态检查："
echo "- 脚本目录: $SCRIPT_DIR"
echo "- 应用程序路径: $APP_PATH"

# 检查应用程序是否有隔离标记
XATTR_RESULT=$(xattr -p com.apple.quarantine "$APP_PATH" 2>/dev/null || echo "无隔离标记")
if [ "$XATTR_RESULT" != "无隔离标记" ]; then
    echo "- 检测到隔离标记: 是"
else
    echo "- 检测到隔离标记: 否"
fi

# 提示用户
cat << "EOF"

修复选项：
1. 移除隔离标记（推荐）
2. 修复文件权限
3. 打开系统偏好设置-安全性与隐私
4. 直接启动应用程序
EOF

# 获取用户选择
read -p "请输入您要执行的操作编号 [1-4]: " CHOICE

# 根据用户选择执行不同的操作
case $CHOICE in
    1)
        echo "\n正在移除应用程序的隔离标记..."
        sudo xattr -r -d com.apple.quarantine "$APP_PATH"
        if [ $? -eq 0 ]; then
            echo "✅ 成功：隔离标记已移除"
            echo "现在您可以尝试双击打开应用程序了。"
        else
            echo "❌ 失败：无法移除隔离标记，请确保您有管理员权限。"
        fi
        ;;
    
    2)
        echo "\n正在修复应用程序文件权限..."
        chmod -R +x "$APP_PATH"
        chmod +x "$APP_PATH/Contents/MacOS/textclassifier"
        if [ $? -eq 0 ]; then
            echo "✅ 成功：文件权限已修复"
        else
            echo "❌ 失败：无法修复文件权限，请确保您有管理员权限。"
        fi
        ;;
    
    3)
        echo "\n正在打开系统偏好设置-安全性与隐私..."
        open -b com.apple.systempreferences /System/Library/PreferencePanes/Security.prefPane
        echo "✅ 已打开系统偏好设置"
        echo "请查看"通用"选项卡，可能会看到有关此应用程序的提示。"
        ;;
    
    4)
        echo "\n正在启动应用程序..."
        echo "请注意：如果弹出安全提示，请点击\"打开\"按钮"
        open "$APP_PATH"
        if [ $? -eq 0 ]; then
            echo "✅ 已请求系统打开应用程序"
        else
            echo "❌ 无法启动应用程序，尝试使用启动脚本。"
            "$SCRIPT_DIR/启动文本分类器.command"
        fi
        ;;
    
    *)
        echo "❌ 无效的选择，请输入1-4之间的数字。"
        ;;
esac

# 提供额外的解决方案提示
cat << "EOF"

额外解决方案提示：
-----------------------------------------------------
1. 最简单的方法：右键点击应用程序，选择"打开"，然后在弹出的窗口中点击"打开"
2. 如果以上方法都不奏效，请使用"启动文本分类器.command"脚本来启动应用程序
3. 长期解决方案：将应用程序移动到"应用程序"文件夹中
-----------------------------------------------------
EOF

# 等待用户按回车键退出
read -p "按回车键退出..." -n 1 -s