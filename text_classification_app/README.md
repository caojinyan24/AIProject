# 文本分类AI应用

一个可以分析并分类大型文本文件（如小说、诗词等）的AI应用程序。该应用能够处理10G以上的文本文件，并自动将文件归类到相应的类别中。

## 功能特点

- 📚 **大型文件处理**：支持分块读取和处理超大文本文件
- 🤖 **AI分类**：使用预训练的中文文本分类模型进行智能分类
- ⚡ **多进程加速**：利用多核CPU并行处理多个文件
- 🔍 **自动编码检测**：智能识别文件编码格式
- 📁 **自动归类**：根据分类结果自动整理文件
- 📂 **自定义目录结构**：支持用户自定义目标文件夹的层级结构和分类规则
- 💾 **结果记录**：保存详细的分类日志和结果

## 项目结构

```
text_classification_app/
├── src/                    # 源代码目录
│   └── main.py             # 主程序文件
├── config/                 # 配置文件目录
│   ├── config.json         # 应用配置
│   ├── custom_categories.json  # 自定义分类配置
│   └── directory_structure.json  # 自定义目录结构配置
├── data/                   # 数据存储目录
├── models/                 # 模型存储目录
├── requirements.txt        # 依赖包列表
└── README.md               # 项目说明文档
```

## 安装指南

### 1. 安装Python

确保您的系统安装了Python 3.8或更高版本。

### 2. 安装依赖包

```bash
# 进入项目目录
cd text_classification_app

# 先检查依赖是否已安装，未安装的再进行安装
# 方法1：使用shell脚本方式（推荐）
bash -c "grep -v '^#' requirements.txt | while read p; do \
    # 处理不同的版本格式（>=或==）
    pkg_name=$(echo $p | sed 's/[>=][^=]*$//'); \
    pip show $pkg_name >/dev/null 2>&1 || pip install $p; \
done"

# 方法2：简化版（如果方法1有问题，可以尝试这个）
pip install -r requirements.txt
```

**说明**：项目的requirements.txt文件中，Python使用版本范围（>=3.8），其他依赖包使用明确的版本号（==）。这样设计是因为Python本身不能通过pip安装固定版本，但其他依赖包使用固定版本可以确保环境一致性。方法1会智能识别不同的版本格式，逐行检查依赖包是否已安装，只安装未安装的包；方法2是传统的安装方式。

## 使用方法

### 处理单个文件

```bash
python src/main.py /path/to/your/file.txt
```

### 处理整个目录

```bash
python src/main.py /path/to/your/directory
```

### 自定义配置文件路径

```bash
python src/main.py /path/to/your/directory --config /path/to/your/config.json --categories /path/to/your/custom_categories.json --dir-structure /path/to/your/directory_structure.json
```

### 指定自定义目标文件夹

```bash
python src/main.py /path/to/your/directory --target-dir /path/to/your/target_directory
```

### 自定义配置

您可以通过修改`config/config.json`文件来自定义应用行为：

- `model_name`：使用的预训练模型名称
- `max_length`：模型处理的最大文本长度
- `batch_size`：批处理大小
- `num_workers`：并行处理的进程数
- `chunk_size`：读取大文件时的块大小

### 自定义分类规则

通过修改`config/custom_categories.json`文件，您可以自定义文本分类的类别和关键词：

- `custom_categories`：定义分类类别及其对应的关键词
- `keep_unknown_in_original`：是否保留未分类的文件在原位置
- `min_keyword_count`：触发分类所需的最小关键词数量

### 自定义目录结构

通过修改`config/directory_structure.json`文件，您可以自定义目标文件夹的层级结构和分类规则：

- `target_directory`：目标文件夹路径
- `directory_rules`：定义各级目录结构和对应的关键词
- `match_strategy`：匹配策略（目前支持"best_match"）
- `keep_unknown_in_original`：是否保留未匹配的文件在原位置
- `variable_pattern`：变量占位符格式（默认为"${变量名}"）
- `default_variable_values`：变量的默认值

#### 动态变量目录

您可以在目录路径中使用变量占位符，系统会从文件内容中提取相应的值并动态创建目录：

1. **定义带变量的目录规则**：
```json
{
    "path": "按作者分类/${author}",
    "keywords": ["作者", "著者", "编写"],
    "description": "按作者名称分类",
    "extract_patterns": {
        "author": ["作者：(.*?)", "著者：(.*?)"]
    }
}
```

2. **支持的变量提取方式**：
   - 使用正则表达式从文件内容中提取变量值
   - 一个变量可以定义多个提取模式
   - 系统会按顺序尝试每个模式，直到找到匹配

3. **多级别变量示例**：
```json
{
    "path": "按年月分类/${year}/${month}",
    "keywords": ["日期", "发表于"],
    "description": "按年月分类",
    "extract_patterns": {
        "year": ["(20\d{2})年", "(19\d{2})年"],
        "month": ["(\d{1,2})月"]
    }
}
```

4. **默认值设置**：
如果无法从文件中提取变量值，可以在`default_variable_values`中设置默认值：
```json
"default_variable_values": {
    "author": "未知作者",
    "year": "未知年份",
    "month": "未知月份"
}
```

## 分类结果

- 默认情况下，分类结果将保存在`classified_documents`目录中（可在`directory_structure.json`中修改）
- 根据配置的目录规则，文件会被自动分类到相应的子目录中
- 详细的分类日志保存在`target_directory/classification_log.json`文件中

## 支持的文件类型

- 主要支持.txt格式的文本文件
- 支持自动检测常见编码格式（UTF-8, GBK, GB2312等）

## 性能优化建议

- 对于特别大的文件（>10G），建议适当增加`chunk_size`值
- 对于多核CPU，可增加`num_workers`值以提高并行处理效率
- 如果系统内存不足，可减小`batch_size`值

## 注意事项

- 首次运行时会下载预训练模型，可能需要一定时间和网络流量
- 处理超大文件时，建议确保系统有足够的磁盘空间和内存
- 对于特殊编码的文件，可能需要手动指定编码格式

## 开发说明

如需扩展功能或修改代码，可以参考以下模块：
- `TextClassifier`类：核心分类逻辑
- `classify_text`方法：文本分类的主要实现
- `process_directory`方法：目录处理和多进程管理