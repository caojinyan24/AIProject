# 文本分类AI应用

一个可以分析并分类大型文本文件（如小说、诗词等）的AI应用程序。该应用能够处理10G以上的文本文件，并自动将文件归类到相应的类别中。

## 功能特点

- 📚 **大型文件处理**：支持分块读取和处理超大文本文件
- 🤖 **AI分类**：使用预训练的中文文本分类模型进行智能分类
- ⚡ **多进程加速**：利用多核CPU并行处理多个文件
- 🔍 **自动编码检测**：智能识别文件编码格式
- 📁 **自动归类**：根据分类结果自动整理文件
- 💾 **结果记录**：保存详细的分类日志和结果

## 项目结构

```
text_classification_app/
├── src/                    # 源代码目录
│   └── main.py             # 主程序文件
├── config/                 # 配置文件目录
│   └── config.json         # 应用配置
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
cd text_classification_app
pip install -r requirements.txt
```

## 使用方法

### 处理单个文件

```bash
python src/main.py /path/to/your/file.txt
```

### 处理整个目录

```bash
python src/main.py /path/to/your/directory
```

### 自定义配置

您可以通过修改`config/config.json`文件来自定义应用行为：

- `model_name`：使用的预训练模型名称
- `max_length`：模型处理的最大文本长度
- `batch_size`：批处理大小
- `num_workers`：并行处理的进程数
- `chunk_size`：读取大文件时的块大小

## 分类结果

- 处理完成后，分类结果将保存在`classification_results`目录中
- 每个类别会创建单独的子目录
- 详细的分类日志保存在`classification_results/classification_log.json`文件中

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