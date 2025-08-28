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
import re
from tqdm import tqdm
import chardet
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing
import shutil

# 检测是否在PyInstaller打包环境中运行
def get_project_root():
    """获取项目根目录，兼容开发环境和打包环境"""
    if hasattr(sys, '_MEIPASS'):
        # 打包环境
        base_dir = sys._MEIPASS
        # 尝试多种可能的配置文件路径
        possible_config_paths = [
            os.path.join(sys._MEIPASS, "config"),
            os.path.join(os.path.dirname(os.path.dirname(sys.executable)), "config"),
            os.path.join(os.path.dirname(sys.executable), "..", "config"),
            os.path.join(os.path.expanduser("~"), "Documents", "AIProject", "text_classification_app", "config")
        ]
        
        # 寻找有效的配置目录
        project_root = None
        for path in possible_config_paths:
            if os.path.exists(os.path.join(path, "config.json")):
                project_root = os.path.dirname(path)
                break
        
        # 如果找不到配置文件，使用默认位置
        if project_root is None:
            project_root = os.path.join(os.path.expanduser("~"), "Documents", "AIProject", "text_classification_app")
            # 确保默认目录存在
            os.makedirs(os.path.join(project_root, "config"), exist_ok=True)
    else:
        # 开发环境
        base_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(base_dir)
    
    return project_root

# 获取项目根目录
project_root = get_project_root()

# 配置日志
log_path = os.path.join(project_root, "text_classification.log")
try:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )
except Exception as e:
    # 如果无法写入日志文件，使用仅控制台的日志配置
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler()]
    )
    print(f"无法创建日志文件: {e}，将仅输出到控制台")

logger = logging.getLogger(__name__)
logger.info(f"程序启动在: {os.path.abspath(__file__)}")
logger.info(f"项目根目录: {project_root}")
logger.info(f"配置文件路径: {os.path.join(project_root, 'config')}")

class TextClassifier:
    def __init__(self, config_path=None, categories_path=None, dir_structure_path=None):
        """初始化文本分类器"""
        # 如果未提供路径，使用项目根目录下的配置文件
        if config_path is None:
            config_path = os.path.join(project_root, "config", "config.json")
        if categories_path is None:
            categories_path = os.path.join(project_root, "config", "custom_categories.json")
        if dir_structure_path is None:
            dir_structure_path = os.path.join(project_root, "config", "directory_structure.json")
            
        logger.info(f"使用配置文件路径: {config_path}")
        logger.info(f"使用分类配置路径: {categories_path}")
        logger.info(f"使用目录结构配置路径: {dir_structure_path}")
            
        self.config = self.load_config(config_path)
        self.custom_categories = self.load_custom_categories(categories_path)
        self.dir_structure = self.load_directory_structure(dir_structure_path)
        self.classifier = None
        self.tokenizer = None
        self.model = None
        self.initialize_model()
        self.dir_rules_cache = None
        
    def load_custom_categories(self, categories_path):
        """加载用户自定义分类配置"""
        try:
            with open(categories_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载自定义分类配置失败: {e}")
            # 返回默认配置
            return {
                "custom_categories": {
                    "小说": ["第一章", "第二章", "第三章", "主角", "情节", "故事", "小说", "章节"],
                    "诗词": ["诗", "词", "句", "韵", "五言", "七言", "绝句", "律诗", "宋词"],
                    "散文": ["散文", "随笔", "杂谈", "感悟"],
                    "学术论文": ["摘要", "引言", "结论", "参考文献", "研究表明", "实验结果"]
                },
                "keep_unknown_in_original": True,
                "min_keyword_count": 1
            }
            
    def load_directory_structure(self, dir_structure_path):
        """加载目录结构配置"""
        try:
            with open(dir_structure_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载目录结构配置失败: {e}")
            # 返回默认配置
            return {
                "target_directory": "classified_documents",
                "directory_rules": [
                    {
                        "path": "文学/小说",
                        "keywords": ["第一章", "第二章", "第三章", "主角", "情节", "故事", "小说", "章节"],
                        "description": "小说类文档"
                    },
                    {
                        "path": "文学/诗词",
                        "keywords": ["诗", "词", "句", "韵", "五言", "七言", "绝句", "律诗", "宋词"],
                        "description": "诗词类文档"
                    },
                    {
                        "path": "文学/散文",
                        "keywords": ["散文", "随笔", "杂谈", "感悟"],
                        "description": "散文类文档"
                    },
                    {
                        "path": "学术/论文",
                        "keywords": ["摘要", "引言", "结论", "参考文献", "研究表明", "实验结果"],
                        "description": "学术论文类文档"
                    }
                ],
                "match_strategy": "best_match",
                "keep_unknown_in_original": True
            }
        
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
        """初始化分类器（默认使用基于规则的分类器，避免依赖PyTorch）"""
        try:
            # 默认使用基于规则的后备分类器，避免依赖PyTorch
            self.use_fallback_classifier = True
            logger.info("使用基于规则的分类器，避免依赖PyTorch")
        except Exception as e:
            logger.error(f"初始化分类器时出错: {e}")
            # 确保在出现任何错误时都使用后备分类器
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
        
        # 使用用户自定义分类
        custom_categories = self.custom_categories.get("custom_categories", {})
        min_keyword_count = self.custom_categories.get("min_keyword_count", 1)
        
        keyword_counts = {}
        for category, keywords in custom_categories.items():
            count = sum(1 for kw in keywords if kw in text_lower)
            keyword_counts[category] = count
        
        # 找到匹配关键词最多的类别
        max_category = max(keyword_counts, key=keyword_counts.get)
        
        # 检查是否达到最小关键词数量阈值
        if keyword_counts[max_category] < min_keyword_count:
            return {"label": "未知", "score": 0.0}
        
        return {"label": max_category, "score": min(1.0, keyword_counts[max_category] / 10.0)}
        
    def analyze_directory_structure(self, target_dir):
        """分析目标文件夹的目录结构"""
        logger.info(f"分析目标文件夹结构: {target_dir}")
        
        # 如果目录不存在，根据配置创建
        if not os.path.exists(target_dir):
            logger.info(f"目标文件夹不存在，根据配置创建: {target_dir}")
            self._create_directory_structure(target_dir)
        
        # 扫描目录结构并构建规则缓存
        self._build_directory_rules_cache(target_dir)
        
        logger.info(f"目录结构分析完成，共识别 {len(self.dir_rules_cache)} 个分类规则")
        return self.dir_rules_cache
        
    def _create_directory_structure(self, target_dir):
        """根据配置创建目录结构"""
        directory_rules = self.dir_structure.get("directory_rules", [])
        
        # 仅创建不包含变量的静态目录
        for rule in directory_rules:
            if not self._has_variables(rule["path"]):
                dir_path = os.path.join(target_dir, rule["path"])
                os.makedirs(dir_path, exist_ok=True)
                logger.info(f"创建目录: {dir_path}")
                
    def _has_variables(self, path):
        """检查路径是否包含变量占位符"""
        # 直接使用硬编码的正则表达式模式，避免配置文件中的转义问题
        variable_pattern = r"\${(.*?)}"
        has_var = bool(re.search(variable_pattern, path))
        logger.info(f"检查路径 '{path}' 是否包含变量: {has_var}, 使用模式: {variable_pattern}")
        return has_var
        
    def _extract_variables(self, file_content, extract_patterns):
        """从文件内容中提取变量值"""
        variables = {}
        
        for var_name, patterns in extract_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, file_content)
                if match:
                    # 取第一个捕获组的值作为变量值
                    if len(match.groups()) == 1:
                        variables[var_name] = match.group(1).strip()
                    elif len(match.groups()) > 1:
                        # 对于有多个捕获组的模式，例如年月提取
                        variables[var_name] = match.group(1).strip()
                    break  # 找到第一个匹配的模式就退出
        
        return variables
        
    def _replace_variables(self, path, variables):
        """替换路径中的变量占位符"""
        # 直接使用硬编码的正则表达式模式，避免配置文件中的转义问题
        variable_pattern = r"\${(.*?)}"
        
        def replace_var(match):
            var_name = match.group(1)
            # 统一使用"未知"作为默认值，而不是"未知作者"、"未知年份"等
            return variables.get(var_name, "未知")
        
        result = re.sub(variable_pattern, replace_var, path)
        logger.info(f"替换变量前的路径: {path}")
        logger.info(f"替换变量后的路径: {result}")
        return result
            
    def _build_directory_rules_cache(self, target_dir):
        """构建目录规则缓存"""
        self.dir_rules_cache = []
        directory_rules = self.dir_structure.get("directory_rules", [])
        
        for rule in directory_rules:
            # 添加所有规则，不仅限于已存在的目录
            rule_cache = {
                "path": os.path.join(target_dir, rule["path"]),
                "relative_path": rule["path"],
                "keywords": rule["keywords"],
                "description": rule.get("description", "")
            }
            
            # 如果规则包含变量提取模式，也一并添加
            if 'extract_patterns' in rule:
                rule_cache['extract_patterns'] = rule['extract_patterns']
                
            self.dir_rules_cache.append(rule_cache)
            logger.debug(f"添加目录规则: {rule['path']}")
    
    def process_single_file(self, file_path, results_dir=None):
        """处理单个文件"""
        logger.info(f"开始处理文件: {file_path}")
        
        # 读取文件内容
        full_text = ""
        for chunk in self.read_large_file(file_path, self.config['chunk_size']):
            full_text += chunk
        
        # 根据目录规则进行分类
        if self.dir_rules_cache and results_dir:
            target_path = self._match_file_to_directory(file_path, full_text, results_dir)
            if target_path:
                logger.info(f"文件 {os.path.basename(file_path)} 已匹配到目录: {os.path.relpath(target_path, results_dir)}")
                return {
                    "file_name": os.path.basename(file_path),
                    "file_path": file_path,
                    "category": os.path.relpath(target_path, results_dir),
                    "confidence": 1.0
                }
        
        # 如果没有匹配到目录规则，使用传统分类方法
        result = self.classify_text(full_text)
        
        logger.info(f"文件 {os.path.basename(file_path)} 分类结果: {result['label']} (置信度: {result['score']:.2f})")
        
        # 如果设置了保留未知文件在原位置，且结果为未知，则不复制文件
        if results_dir and result['label'] != "未知" or not self.custom_categories.get("keep_unknown_in_original", True):
            # 创建对应类别的目录
            category_dir = os.path.join(results_dir, result['label'])
            os.makedirs(category_dir, exist_ok=True)
            
            # 复制文件到对应类别目录
            try:
                shutil.copy2(file_path, os.path.join(category_dir, os.path.basename(file_path)))
                logger.info(f"文件 {os.path.basename(file_path)} 已复制到 {category_dir}")
            except Exception as e:
                logger.error(f"复制文件 {file_path} 失败: {e}")
        elif result['label'] == "未知" and self.custom_categories.get("keep_unknown_in_original", True):
            logger.info(f"文件 {os.path.basename(file_path)} 分类为'未知'，保留在原位置")
            
    def _match_file_to_directory(self, file_path, file_content, target_dir):
        """根据文件内容匹配到最合适的目录"""
        text_lower = file_content.lower()
        match_results = []
        
        # 添加更多日志信息以调试
        logger.info(f"进入_match_file_to_directory方法，目录规则缓存大小: {len(self.dir_rules_cache)}")
        logger.info(f"目标目录: {target_dir}")
        
        # 打印前100个字符的文件内容以便调试
        logger.info(f"文件内容预览: {file_content[:100]}...")
        
        # 获取全局的变量提取模式
        global_extract_patterns = self.dir_structure.get("extract_patterns", {})
        logger.info(f"全局变量提取模式: {global_extract_patterns}")
        
        # 计算每个目录的匹配分数
        for rule in self.dir_rules_cache:
            logger.info(f"处理规则: {rule['relative_path']}")
            # 记录匹配到的具体关键词
            matched_keywords = [kw for kw in rule["keywords"] if kw.lower() in text_lower]
            match_count = len(matched_keywords)
            logger.info(f"规则 '{rule['relative_path']}' 的关键词匹配数量: {match_count}")
            logger.info(f"匹配到的具体关键词: {matched_keywords}")
            
            # 对于带变量的目录规则，只有当有关键词匹配或者规则本身没有关键词时才处理
            if self._has_variables(rule["path"]):
                # 如果规则有关键词但没有匹配到任何关键词，则跳过
                if rule["keywords"] and match_count == 0:
                    logger.info(f"规则 '{rule['relative_path']}' 包含变量但没有匹配到关键词，跳过")
                    continue
                
                logger.info(f"规则 '{rule['relative_path']}' 包含变量且满足匹配条件，尝试处理")
                # 尝试从文件内容中提取变量
                variables = self._extract_variables(file_content, global_extract_patterns)
                logger.info(f"文件 {os.path.basename(file_path)} 提取的变量: {variables}")
                
                # 替换路径中的变量
                # 注意：rule["path"]已经包含了target_dir前缀，所以不需要再次添加
                dynamic_path = self._replace_variables(rule["path"], variables)
                logger.info(f"替换变量后的动态路径: {dynamic_path}")

                match_results.append({
                    "path": dynamic_path,
                    "relative_path": rule["relative_path"],
                    "match_count": match_count,
                    "score": 1.0 if not rule["keywords"] else match_count / len(rule["keywords"]),
                    "variables": variables
                })
                logger.info(f"已添加到匹配结果列表，当前匹配结果数量: {len(match_results)}")
            # 对于普通规则，只有当有关键词匹配时才处理
            elif match_count > 0:
                logger.info(f"规则 '{rule['relative_path']}' 有关键词匹配，继续处理")
                
                match_results.append({
                    "path": rule["path"],
                    "relative_path": rule["relative_path"],
                    "match_count": match_count,
                    "score": match_count / len(rule["keywords"]) if rule["keywords"] else 0
                })
                logger.info(f"已添加到匹配结果列表，当前匹配结果数量: {len(match_results)}")
            else:
                logger.info(f"规则 '{rule['relative_path']}' 不满足匹配条件，跳过")
        
        logger.info(f"匹配结果数量: {len(match_results)}")
        
        # 检查是否所有匹配结果都没有匹配到任何关键词
        all_matches_have_zero_match_count = all(mr["match_count"] == 0 for mr in match_results)
        logger.info(f"所有匹配结果的关键词匹配数量都为0: {all_matches_have_zero_match_count}")
        logger.info(f"文件内容是否不为空: {bool(text_lower.strip())}")
        logger.info(f"当前匹配结果: {match_results}")
        
        # 获取所有匹配结果中的最大匹配数量
        max_match_count = max(match_results, key=lambda x: x["match_count"], default={"match_count": 0})["match_count"]
        logger.info(f"最大匹配数量: {max_match_count}")
        
        # 根据匹配策略选择目标目录
        if not match_results or (max_match_count < 1 and text_lower.strip()):
            logger.info(f"没有匹配到任何有效的目录规则（最大匹配数量小于1），创建'未匹配'目录")
            # 为未匹配到规则的文件创建专门的未匹配目录
            unmatched_dir_name = self.dir_structure.get("unmatched_directory", "未匹配")
            unmatched_dir = os.path.join(target_dir, unmatched_dir_name)
            os.makedirs(unmatched_dir, exist_ok=True)
            logger.info(f"创建未匹配目录: {unmatched_dir}")
            
            # 复制文件到未匹配目录
            try:
                shutil.copy2(file_path, os.path.join(unmatched_dir, os.path.basename(file_path)))
                logger.info(f"文件 {os.path.basename(file_path)} 已复制到 {unmatched_dir}")
            except Exception as e:
                logger.error(f"复制文件 {file_path} 到 {unmatched_dir} 失败: {e}")
                return None
                
            return unmatched_dir
        else:
            logger.info(f"存在有效的匹配结果，使用正常的分类逻辑")
        
        # 按分数排序
        match_results.sort(key=lambda x: x["score"], reverse=True)
        
        # 选择最佳匹配
        best_match = match_results[0]
        logger.info(f"最佳匹配目录: {best_match['relative_path']} (分数: {best_match['score']})")
        
        # 确保目录存在
        os.makedirs(best_match["path"], exist_ok=True)
        logger.info(f"确保目录存在: {best_match['path']}")
        
        # 记录变量信息
        if 'variables' in best_match:
            logger.info(f"文件 {os.path.basename(file_path)} 提取的变量: {best_match['variables']}")
        
        # 复制文件到目标目录
        try:
            shutil.copy2(file_path, os.path.join(best_match["path"], os.path.basename(file_path)))
            logger.info(f"文件 {os.path.basename(file_path)} 已复制到 {best_match['path']}")
        except Exception as e:
            logger.error(f"复制文件 {file_path} 到 {best_match['path']} 失败: {e}")
            return None
        
        # 返回最佳匹配的目录路径
        return best_match["path"]
        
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
        
        # 获取目标目录
        results_dir = self.dir_structure.get("target_directory", "classification_results")
        os.makedirs(results_dir, exist_ok=True)
        
        # 分析目标目录结构
        self.analyze_directory_structure(results_dir)
        
        # 创建日志文件
        log_file_path = os.path.join(results_dir, "classification_log.json")
        
        # 使用多进程处理文件
        results = []
        with ProcessPoolExecutor(max_workers=self.config['num_workers']) as executor:
            # 提交所有任务
            futures = {executor.submit(self.process_single_file, file, results_dir): file for file in txt_files}
            
            # 处理完成的任务
            for future in tqdm(as_completed(futures), total=len(futures)):
                file = futures[future]
                try:
                    result = future.result()
                    results.append(result)
                    
                    # 记录结果到日志文件
                    with open(log_file_path, "a", encoding="utf-8") as log_file:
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
        parser.add_argument("--categories", default="config/custom_categories.json", help="自定义分类配置文件路径")
        parser.add_argument("--dir-structure", default="config/directory_structure.json", help="目录结构配置文件路径")
        parser.add_argument("--target-dir", help="自定义目标文件夹路径")
        args = parser.parse_args()
        
        # 如果指定了自定义目标目录，更新配置
        if args.target_dir:
            self.dir_structure["target_directory"] = args.target_dir
        
        # 检查路径是否存在
        if not os.path.exists(args.path):
            logger.error(f"路径不存在: {args.path}")
            sys.exit(1)
        
        # 获取目标目录
        target_dir = self.dir_structure.get('target_directory', 'classification_results')
        
        # 初始化目录规则缓存
        self.analyze_directory_structure(target_dir)
        
        # 处理单个文件或目录
        if os.path.isfile(args.path):
            result = self.process_single_file(args.path, target_dir)
            if result:
                print(f"分类结果: {result['category']} (置信度: {result['confidence']:.2f})")
            else:
                print("文件分类失败或文件保留在原位置")
        else:
            self.process_directory(args.path)
            
        # 显示自定义分类配置信息
        print("\n--- 自定义分类配置信息 ---")
        print(f"使用的分类类别: {list(self.custom_categories.get('custom_categories', {}).keys())}")
        print(f"保留未知文件在原位置: {self.custom_categories.get('keep_unknown_in_original', True)}")
        print(f"最小关键词数量阈值: {self.custom_categories.get('min_keyword_count', 1)}")
        print("\n--- 目录结构配置信息 ---")
        print(f"目标文件夹: {self.dir_structure.get('target_directory', 'classification_results')}")
        print(f"目录规则数量: {len(self.dir_structure.get('directory_rules', []))}")
        print(f"匹配策略: {self.dir_structure.get('match_strategy', 'best_match')}")
        
        if self.dir_rules_cache:
            print("\n识别的目录结构:")
            for rule in self.dir_rules_cache:
                print(f"- {rule['relative_path']}: {rule['description']}")
        
        print("\n如需修改分类规则，请编辑配置文件: config/custom_categories.json")
        print("如需修改目录结构配置，请编辑配置文件: config/directory_structure.json")

if __name__ == "__main__":
    import sys
    import logging
    import traceback
    import os
    
    # 配置日志同时输出到文件和控制台
    log_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app_launch_log.txt')
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info("===== 文本分类应用程序启动 ====")
    logger.info(f"Python版本: {sys.version}")
    logger.info(f"运行平台: {sys.platform}")
    logger.info(f"当前工作目录: {os.getcwd()}")
    logger.info(f"脚本路径: {os.path.abspath(__file__)}")
    
    try:
        # 创建解析器处理命令行参数
        logger.info("解析命令行参数")
        import argparse
        parser = argparse.ArgumentParser(description="文本分类AI应用")
        parser.add_argument("path", nargs='?', help="要处理的文件或目录路径")
        parser.add_argument("--config", default="config/config.json", help="配置文件路径")
        parser.add_argument("--categories", default="config/custom_categories.json", help="自定义分类配置文件路径")
        parser.add_argument("--dir-structure", default="config/directory_structure.json", help="目录结构配置文件路径")
        parser.add_argument("--target-dir", help="自定义目标文件夹路径")
        args, unknown = parser.parse_known_args()
        
        logger.info(f"命令行参数: path={args.path}, config={args.config}, categories={args.categories}")
        
        # 创建分类器实例
        logger.info("准备创建TextClassifier实例")
        classifier = TextClassifier(
            config_path=args.config,
            categories_path=args.categories,
            dir_structure_path=args.dir_structure
        )
        logger.info("TextClassifier实例创建成功")
        
        # 如果指定了自定义目标目录，更新配置
        if args.target_dir:
            classifier.dir_structure["target_directory"] = args.target_dir
            logger.info(f"更新目标目录: {args.target_dir}")
        
        # 调用主函数
        logger.info("开始执行main()函数")
        classifier.main()
        logger.info("应用程序正常退出")
    except Exception as e:
        error_msg = f"应用程序启动失败: {str(e)}"
        logger.error(error_msg)
        logger.error(f"堆栈跟踪: {traceback.format_exc()}")
        # 尝试显示错误消息
        try:
            import tkinter.messagebox as messagebox
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()  # 隐藏主窗口
            messagebox.showerror("启动错误", error_msg)
        except:
            print(f"错误: {error_msg}", file=sys.stderr)
        sys.exit(1)
    finally:
        logger.info("===== 应用程序退出 ====")