# 单词记忆助手

这是一个基于Python的简单背单词应用程序，专为Mac系统设计。该应用使用间隔重复算法帮助用户更有效地记忆单词。

## 功能特点

- **学习模式**：使用间隔重复算法，根据用户对单词的掌握程度智能安排复习时间
- **单词管理**：可以添加、编辑、删除单词及其释义、词性和例句
- **学习记录**：记录每次学习的时间、学习单词数量和学习时长
- **用户友好界面**：使用Tkinter构建的简洁直观界面
- **单词查询功能**：图形界面版和命令行版均支持输入英文单词查询中文翻译，并可一键添加到单词本，查询完成后会自动记录查询内容和结果

## 安装与使用

### 前提条件

- 您的Mac系统需要已安装Python 3
- 命令行版的单词查询功能需要安装requests库
- 图形界面版需要安装Tkinter库（图形界面支持）

### 安装Tkinter库

如果运行时出现 `ModuleNotFoundError: No module named '_tkinter'` 错误，说明您的Python环境中缺少Tkinter库。请按以下步骤安装：

1. 打开终端（Terminal）
2. 运行安装指南脚本获取具体安装方法：
   ```
   cd /Users/caojinyan/Documents/github/note_book
   ./install_tkinter_guide.sh
   ```
3. 根据脚本提供的指南安装Tkinter

### 安装依赖库

命令行版的单词查询功能需要使用requests库，请按以下步骤安装：

1. 打开终端（Terminal）
2. 运行安装脚本：
   ```
   cd /Users/caojinyan/Documents/github/note_book
   ./install_dependencies.sh
   ```
3. 或者手动安装：
   ```
   pip3 install requests
   ```

### 运行方法

程序提供两种版本：图形界面版和命令行版

#### 图形界面版 (需要安装Tkinter)
1. 打开终端（Terminal）
2. 进入应用程序所在目录：
   ```
   cd /Users/caojinyan/Documents/github/note_book
   ```
3. 运行应用程序：
   ```
   python3 vocabulary_app.py
   ```

4. 或者直接双击 `start_vocabulary_app.command` 文件运行

#### 命令行版 (无需图形界面支持)
1. 打开终端（Terminal）
2. 进入应用程序所在目录：
   ```
   cd /Users/caojinyan/Documents/github/note_book
   ```

3. 运行程序
   ```
   python3 vocabulary_cli.py
   ```

4. 或者直接双击 `start_vocabulary_cli.command` 文件运行

## 使用指南

### 单词翻译选项卡
1. 点击"单词翻译"选项卡进入翻译界面
2. 在输入框中输入要查询的英文单词，点击"查询"按钮
3. 系统会自动获取并显示中文翻译结果
4. 点击"添加到单词本"按钮，从多个翻译结果中选择一个添加到您的单词本
5. 查询完成后，系统会自动将查询内容和结果记录下来，方便后续学习

### 学习选项卡
1. 点击"开始学习"自动进入学习模式
2. 首先会显示单词，点击"显示释义"查看单词的释义和例句
3. 根据您对单词的熟悉程度，点击"认识"或"不认识"
4. 系统会根据您的选择调整单词的复习间隔

### 单词管理选项卡
1. 在输入框中输入单词、词性、释义和例句
2. 点击"添加单词"将单词添加到词库
3. 从列表中选择单词可以进行编辑或删除

### 学习记录选项卡
- 查看您的学习历史记录，包括每次学习的时间、学习单词数量和学习时长

## 数据存储

- 所有单词数据和学习记录保存在`vocabulary_data.json`文件中
- 您可以备份此文件以保存您的学习进度

## 自定义

- 您可以直接编辑`vocabulary_data.json`文件批量添加或修改单词
- 应用程序使用中文界面，确保在Mac系统上正常显示中文

## 注意事项

- 请确保您的Python版本为3.x
- 不要删除`vocabulary_data.json`文件，否则会丢失所有单词和学习记录

祝您学习愉快！