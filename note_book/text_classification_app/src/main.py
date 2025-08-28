#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文本分类AI应用主程序
功能：分析并分类大型文本文件（小说、诗词等）
"""

import os
import sys
import argparse
import logging
import json
from tqdm import tqdm
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import chardet
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("text_classification.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TextClassifier:
    def __init__(self, config_path="config/config.json"):
        """初始化文本分类器"""
        self.config = self.load_config(config_path)
        self.classifier = None
        self.tokenizer = None
        self.model = None
        self.initialize_model()
        
    def load_config(self, config_path):
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载配置文件失败: {e}")
            # 返回默认配置
            return {
                "model_name": "uer/roberta-base-finetuned-chinanews-chinese",
                "max_length": 512,
                "batch_size": 8,
                "num_workers": multiprocessing.cpu_count() // 2,
                "chunk_size": 1024 * 1024  # 1MB
            }
    
    def initialize_model(self):
        """初始化AI模型"""
        try:
            logger.info(f"加载模型: {self.config['model_name']}")
            self.tokenizer = AutoTokenizer.from_pretrained(self.config['model_name'])
            self.model = AutoModelForSequenceClassification.from_pretrained(self.config['model_name'])
            self.classifier = pipeline(
                "text-classification",
                model=self.model,
                tokenizer=self.tokenizer,
                device=-1,  # 使用CPU
                max_length=self.config['max_length'],
                truncation=True
            )
            logger.info("模型加载成功")
        except Exception as e:
            logger.error(f"模型加载失败: {e}")
            # 如果模型加载失败，使用简单的基于规则的分类作为后备
            self.use_fallback_classifier = True
            logger.warning("使用基于规则的后备分类器")
    
    def detect_encoding(self, file_path):
        """检测文件编码"""
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)  # 读取前10KB进行检测
        result = chardet.detect(raw_data)
        encoding = result['encoding'] or 'utf-8'
        confidence = result['confidence']
        logger.debug(f"文件 {file_path} 编码检测结果: {encoding} (置信度: {confidence:.2f})")
        return encoding
    
    def read_large_file(self, file_path, chunk_size=1024*1024):
        """分块读取大文件"""
        encoding = self.detect_encoding(file_path)
        try:
            with open(file_path, 'r', encoding=encoding, errors='replace') as f:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    yield chunk
        except Exception as e:
            logger.error(f"读取文件 {file_path} 失败: {e}")
            yield ""
    
    def classify_text(self, text):
        """分类文本内容"""
        if not text or text.strip() == "":
            return {"label": "未知", "score": 0.0}
        
        try:
            if hasattr(self, 'use_fallback_classifier') and self.use_fallback_classifier:
                # 基于规则的简单分类
                return self.fallback_classification(text)
            
            # 对长文本进行分段处理
            if len(text) > self.config['max_length']:
                segments = []
                for i in range(0, len(text), self.config['max_length']):
                    segments.append(text[i:i+self.config['max_length']])
                
                # 对每个段落进行分类并汇总结果
                results = self.classifier(segments)
                label_counts = {}
                for result in results:
                    label = result['label']
                    if label in label_counts:
                        label_counts[label] += result['score']
                    else:
                        label_counts[label] = result['score']
                
                # 选择得分最高的标签
                max_label = max(label_counts, key=label_counts.get)
                return {
                    "label": max_label,
                    "score": label_counts[max_label] / len(segments)
                }
            else:
                result = self.classifier(text)[0]
                return result
        except Exception as e:
            logger.error(f"文本分类失败: {e}")
            return {"label": "未知", "score": 0.0}
    
    def fallback_classification(self, text):
        """基于规则的后备分类器"""
        text_lower = text.lower()
        
        # 小说特征词
        novel_keywords = ["第一章", "第二章", "第三章", "主角", "情节", "故事", "小说", "章节"]
        # 诗词特征词
        poem_keywords = ["诗", "词", "句", "韵", "五言", "七言", "绝句", "律诗", "宋词"]
        # 散文特征词
        prose_keywords = ["散文", "随笔", "杂谈", "感悟"]
        # 学术论文特征词
        academic_keywords = ["摘要", "引言", "结论", "参考文献", "研究表明", "实验结果"]
        
        keyword_counts = {
            "小说": sum(1 for kw in novel_keywords if kw in text_lower),
            "诗词": sum(1 for kw in poem_keywords if kw in text_lower),
            "散文": sum(1 for kw in prose_keywords if kw in text_lower),
            "学术论文": sum(1 for kw in academic_keywords if kw in text_lower)
        }
        
        max_category = max(keyword_counts, key=keyword_counts.get)
        if keyword_counts[max_category] == 0:
            return {"label": "未知", "score": 0.0}
        
        return {"label": max_category, "score": min(1.0, keyword_counts[max_category] / 10.0)}
    
    def process_single_file(self, file_path):
        """处理单个文件"""
        logger.info(f"开始处理文件: {file_path}")
        
        # 读取文件内容
        full_text = ""
        for chunk in self.read_large_file(file_path, self.config['chunk_size']):
            full_text += chunk
        
        # 分类文件内容
        result = self.classify_text(full_text)
        
        logger.info(f"文件 {os.path.basename(file_path)} 分类结果: {result['label']} (置信度: {result['score']:.2f})")
        
        return {
            "file_name": os.path.basename(file_path),
            "file_path": file_path,
            "category": result['label'],
            "confidence": result['score']
        }
    
    def process_directory(self, directory_path):
        """处理目录中的所有文件"""
        logger.info(f"开始处理目录: {directory_path}")
        
        # 获取目录中的所有txt文件
        txt_files = []
        for root, _, files in os.walk(directory_path):
            for file in files:
                if file.lower().endswith('.txt'):
                    txt_files.append(os.path.join(root, file))
        
        logger.info(f"找到 {len(txt_files)} 个txt文件")
        
        # 创建分类结果目录
        results_dir = "classification_results"
        os.makedirs(results_dir, exist_ok=True)
        
        # 使用多进程处理文件
        results = []
        with ProcessPoolExecutor(max_workers=self.config['num_workers']) as executor:
            # 提交所有任务
            futures = {executor.submit(self.process_single_file, file): file for file in txt_files}
            
            # 处理完成的任务
            for future in tqdm(as_completed(futures), total=len(futures)):
                file = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                    
                    # 创建对应类别的目录并复制文件
                    category_dir = os.path.join(results_dir, result['category'])
                    os.makedirs(category_dir, exist_ok=True)
                    
                    # 记录结果到日志文件
                    with open(os.path.join(results_dir, "classification_log.json"), "a", encoding="utf-8") as log_file:
                        log_file.write(json.dumps(result, ensure_ascii=False) + "\n")
                    
                except Exception as e:
                    logger.error(f"处理文件 {file} 时出错: {e}")
        
        logger.info("所有文件处理完成")
        return results
    
    def main(self):
        """主函数"""
        parser = argparse.ArgumentParser(description="文本分类AI应用")
        parser.add_argument("path", help="要处理的文件或目录路径")
        parser.add_argument("--config", default="config/config.json", help="配置文件路径")
        args = parser.parse_args()
        
        # 检查路径是否存在
        if not os.path.exists(args.path):
            logger.error(f"路径不存在: {args.path}")
            sys.exit(1)
        
        # 处理单个文件或目录
        if os.path.isfile(args.path):
            result = self.process_single_file(args.path)
            print(f"分类结果: {result['category']} (置信度: {result['confidence']:.2f})")
        else:
            self.process_directory(args.path)

if __name__ == "__main__":
    classifier = TextClassifier()
    classifier.main()