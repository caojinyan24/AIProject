#!/bin/bash

# 文本分类器应用程序 - 项目清理脚本

# 获取脚本所在目录的绝对路径
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# 输出欢迎信息
clear
cat << "EOF"
=====================================================
     文本分类器应用程序 - 项目清理工具
=====================================================

这个工具将帮助您清理项目中不必要的测试文件和临时文件，
只保留核心功能逻辑和重要文档。

EOF

# 定义要删除的测试文件和目录
TEST_FILES=("app_direct_output.log" "app_launch_log.txt" "app_open_output.log" "app_python_output.log" "direct_test.py" "direct_test_app.sh" "simple_test.sh" "test_app.sh" "test_app_final.sh" "test_app_fix.sh" "test_app_launch.sh" "test_classification.py" "test_config_fix.sh" "test_config_fix_v2.log" "test_config_fix_v2.sh" "test_debug.sh" "test_new_app.sh" "test_with_logs.sh")
TEST_DIRS=("test_app/" "test_direct_app/" "test_direct_files/" "test_direct_results/" "test_output_dir/" "test_results/" "test_temp_dir/")

# 显示将要删除的文件列表
cat << "EOF"
将要删除的测试文件：
-----------------------------------------------------
EOF
for FILE in "${TEST_FILES[@]}"; do
    echo "- $FILE"
done

cat << "EOF"

将要删除的测试目录：
-----------------------------------------------------
EOF
for DIR in "${TEST_DIRS[@]}"; do
    echo "- $DIR"
done

# 提示用户确认
read -p "
确定要删除以上文件和目录吗？(y/n): " CONFIRM

if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo "
操作已取消。"
    read -p "按回车键退出..." -n 1 -s
    exit 0
fi

# 开始删除文件
echo -e "\n正在清理测试文件...\n"

# 删除测试文件
for FILE in "${TEST_FILES[@]}"; do
    FILE_PATH="$SCRIPT_DIR/$FILE"
    if [ -f "$FILE_PATH" ]; then
        rm -f "$FILE_PATH"
        echo "✅ 删除文件: $FILE"
    fi
done

# 删除测试目录
for DIR in "${TEST_DIRS[@]}"; do
    DIR_PATH="$SCRIPT_DIR/$DIR"
    if [ -d "$DIR_PATH" ]; then
        rm -rf "$DIR_PATH"
        echo "✅ 删除目录: $DIR"
    fi
done

# 显示清理结果
cat << "EOF"

清理完成！
-----------------------------------------------------
已保留的核心文件和目录：
- src/ (源代码目录)
- config/ (配置文件目录)
- data/ (数据文件目录)
- dist/ (打包后的应用程序)
- build/ (构建临时目录)
- text_classifier_new.spec (打包配置文件)
- 启动文本分类器.command (启动脚本)
- 修复双击启动问题.sh (修复脚本)
- 解决macOS双击启动问题指南.md (指南文档)
- 应用程序安装指南.md (安装指南)
- README.md (项目说明)
- requirements.txt (依赖列表)
-----------------------------------------------------
EOF

# 提示用户是否删除构建目录（可选）
read -p "
是否要清理构建临时目录 build/？(y/n，默认n): " CLEAN_BUILD

if [ "$CLEAN_BUILD" = "y" ] || [ "$CLEAN_BUILD" = "Y" ]; then
    BUILD_DIR="$SCRIPT_DIR/build/"
    if [ -d "$BUILD_DIR" ]; then
        rm -rf "$BUILD_DIR"
        echo "✅ 已删除构建临时目录: build/"
    fi
fi

# 完成提示
read -p "
清理操作已完成。按回车键退出..." -n 1 -s