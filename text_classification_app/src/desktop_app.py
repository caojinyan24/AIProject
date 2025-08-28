#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文本分类AI应用桌面版
功能：提供图形界面，方便用户操作文本分类应用
"""

import os
import sys
import json
import tkinter as tk
from tkinter import filedialog, ttk, messagebox, scrolledtext
import logging
import threading
from main import TextClassifier

# 检测是否在PyInstaller打包环境中运行
# 在打包环境中，sys._MEIPASS指向临时解压目录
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
logger.info(f"应用程序启动在: {base_dir}")
logger.info(f"项目根目录: {project_root}")
logger.info(f"配置文件路径: {os.path.join(project_root, 'config')}")

class TextClassificationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("文本分类AI应用")
        self.root.geometry("900x700")
        
        # 设置应用图标（如果有）
        # self.root.iconbitmap("app_icon.ico")
        
        # 应用配置 - 使用绝对路径
        self.config_paths = {
            "config": os.path.join(project_root, "config", "config.json"),
            "categories": os.path.join(project_root, "config", "custom_categories.json"),
            "dir_structure": os.path.join(project_root, "config", "directory_structure.json")
        }
        
        # 分类器实例
        self.classifier = None
        
        # 创建界面
        self.create_widgets()
        
        # 加载配置
        self.load_configs()
        
    def create_widgets(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 顶部框架 - 目录选择
        top_frame = ttk.LabelFrame(main_frame, text="目录设置", padding="10")
        top_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 待处理目录选择
        ttk.Label(top_frame, text="待处理目录:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.source_dir_var = tk.StringVar()
        ttk.Entry(top_frame, textvariable=self.source_dir_var, width=70).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(top_frame, text="浏览...", command=self.select_source_dir).grid(row=0, column=2, padx=5, pady=5)
        
        # 目标目录选择
        ttk.Label(top_frame, text="目标目录:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.target_dir_var = tk.StringVar()
        ttk.Entry(top_frame, textvariable=self.target_dir_var, width=70).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(top_frame, text="浏览...", command=self.select_target_dir).grid(row=1, column=2, padx=5, pady=5)
        
        # 未匹配文件目录选择
        ttk.Label(top_frame, text="未匹配文件目录:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.unmatched_dir_var = tk.StringVar(value="未匹配")
        ttk.Entry(top_frame, textvariable=self.unmatched_dir_var, width=70).grid(row=2, column=1, padx=5, pady=5)
        
        # 中间框架 - 配置选项卡
        config_notebook = ttk.Notebook(main_frame)
        config_notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 分类类别配置选项卡
        self.categories_frame = ttk.Frame(config_notebook, padding="10")
        config_notebook.add(self.categories_frame, text="分类类别")
        self.create_categories_tab()
        
        # 目录结构配置选项卡
        self.dir_structure_frame = ttk.Frame(config_notebook, padding="10")
        config_notebook.add(self.dir_structure_frame, text="目录结构")
        self.create_dir_structure_tab()
        
        # 模型配置选项卡
        self.model_frame = ttk.Frame(config_notebook, padding="10")
        config_notebook.add(self.model_frame, text="模型配置")
        self.create_model_tab()
        
        # 底部框架 - 操作按钮和日志
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.BOTH, expand=True)
        
        # 操作按钮
        button_frame = ttk.Frame(bottom_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(button_frame, text="保存配置", command=self.save_configs).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="加载配置", command=self.load_configs).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="执行分类", command=self.run_classification).pack(side=tk.LEFT, padx=5)
        
        # 日志显示
        ttk.Label(bottom_frame, text="分类日志:").pack(anchor=tk.W)
        self.log_text = scrolledtext.ScrolledText(bottom_frame, wrap=tk.WORD, height=10)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
    def create_categories_tab(self):
        # 分类类别配置界面
        control_frame = ttk.Frame(self.categories_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(control_frame, text="添加分类", command=self.add_category).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="删除选中分类", command=self.delete_category).pack(side=tk.LEFT, padx=5)
        
        # 分类列表
        ttk.Label(self.categories_frame, text="分类类别列表:").pack(anchor=tk.W)
        self.categories_listbox = tk.Listbox(self.categories_frame, width=30, height=10)
        self.categories_listbox.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        self.categories_listbox.bind('<<ListboxSelect>>', self.on_category_select)
        
        # 关键词列表
        ttk.Label(self.categories_frame, text="关键词列表:").pack(anchor=tk.W, padx=(5, 0))
        self.keywords_text = scrolledtext.ScrolledText(self.categories_frame, wrap=tk.WORD, height=10, width=40)
        self.keywords_text.pack(fill=tk.BOTH, expand=True, padx=(5, 0), pady=5)
        
        # 其他选项
        options_frame = ttk.LabelFrame(self.categories_frame, text="其他选项", padding="10")
        options_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(options_frame, text="保留未知文件在原位置:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.keep_unknown_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, variable=self.keep_unknown_var).grid(row=0, column=1, sticky=tk.W, pady=5)
        
        ttk.Label(options_frame, text="最小关键词数量阈值:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.min_keyword_count_var = tk.StringVar(value="1")
        ttk.Entry(options_frame, textvariable=self.min_keyword_count_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=5)
        
    def create_dir_structure_tab(self):
        # 目录结构配置界面
        control_frame = ttk.Frame(self.dir_structure_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(control_frame, text="添加目录规则", command=self.add_dir_rule).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="删除选中规则", command=self.delete_dir_rule).pack(side=tk.LEFT, padx=5)
        
        # 目录规则列表
        ttk.Label(self.dir_structure_frame, text="目录规则列表:").pack(anchor=tk.W)
        self.dir_rules_listbox = tk.Listbox(self.dir_structure_frame, width=50, height=15)
        self.dir_rules_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.dir_rules_listbox.bind('<<ListboxSelect>>', self.on_dir_rule_select)
        
    def create_model_tab(self):
        # 模型配置界面
        config_frame = ttk.LabelFrame(self.model_frame, text="模型参数", padding="10")
        config_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(config_frame, text="模型名称:").grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        self.model_name_var = tk.StringVar(value="uer/roberta-base-finetuned-chinanews-chinese")
        ttk.Entry(config_frame, textvariable=self.model_name_var, width=50).grid(row=0, column=1, sticky=tk.W, pady=5, padx=5)
        
        ttk.Label(config_frame, text="最大长度:").grid(row=1, column=0, sticky=tk.W, pady=5, padx=5)
        self.max_length_var = tk.StringVar(value="512")
        ttk.Entry(config_frame, textvariable=self.max_length_var, width=10).grid(row=1, column=1, sticky=tk.W, pady=5, padx=5)
        
        ttk.Label(config_frame, text="批次大小:").grid(row=2, column=0, sticky=tk.W, pady=5, padx=5)
        self.batch_size_var = tk.StringVar(value="8")
        ttk.Entry(config_frame, textvariable=self.batch_size_var, width=10).grid(row=2, column=1, sticky=tk.W, pady=5, padx=5)
        
        ttk.Label(config_frame, text="工作线程数:").grid(row=3, column=0, sticky=tk.W, pady=5, padx=5)
        self.num_workers_var = tk.StringVar(value="4")
        ttk.Entry(config_frame, textvariable=self.num_workers_var, width=10).grid(row=3, column=1, sticky=tk.W, pady=5, padx=5)
        
        ttk.Label(config_frame, text="分块大小(MB):").grid(row=4, column=0, sticky=tk.W, pady=5, padx=5)
        self.chunk_size_var = tk.StringVar(value="1")
        ttk.Entry(config_frame, textvariable=self.chunk_size_var, width=10).grid(row=4, column=1, sticky=tk.W, pady=5, padx=5)
        
    def select_source_dir(self):
        directory = filedialog.askdirectory(title="选择待处理目录")
        if directory:
            self.source_dir_var.set(directory)
    
    def select_target_dir(self):
        directory = filedialog.askdirectory(title="选择目标目录")
        if directory:
            self.target_dir_var.set(directory)
    
    def load_configs(self):
        try:
            # 加载分类类别配置
            with open(self.config_paths["categories"], 'r', encoding='utf-8') as f:
                categories_config = json.load(f)
                
            # 更新分类类别列表
            self.categories_listbox.delete(0, tk.END)
            for category in categories_config.get("custom_categories", {}).keys():
                self.categories_listbox.insert(tk.END, category)
            
            # 更新其他选项
            self.keep_unknown_var.set(categories_config.get("keep_unknown_in_original", True))
            self.min_keyword_count_var.set(str(categories_config.get("min_keyword_count", 1)))
            
            # 加载目录结构配置
            with open(self.config_paths["dir_structure"], 'r', encoding='utf-8') as f:
                dir_structure_config = json.load(f)
                
            # 更新目录规则列表
            self.dir_rules_listbox.delete(0, tk.END)
            for rule in dir_structure_config.get("directory_rules", []):
                self.dir_rules_listbox.insert(tk.END, f"{rule['path']} - {rule.get('description', '')}")
            
            # 设置目标目录和未匹配目录
            if dir_structure_config.get("target_directory") and not self.target_dir_var.get():
                self.target_dir_var.set(dir_structure_config.get("target_directory", "classified_documents"))
            
            if dir_structure_config.get("unmatched_directory"):
                self.unmatched_dir_var.set(dir_structure_config.get("unmatched_directory", "未匹配"))
            
            # 加载模型配置
            with open(self.config_paths["config"], 'r', encoding='utf-8') as f:
                model_config = json.load(f)
                
            # 更新模型配置
            self.model_name_var.set(model_config.get("model_name", "uer/roberta-base-finetuned-chinanews-chinese"))
            self.max_length_var.set(str(model_config.get("max_length", 512)))
            self.batch_size_var.set(str(model_config.get("batch_size", 8)))
            self.num_workers_var.set(str(model_config.get("num_workers", 4)))
            
            # 转换分块大小(从字节到MB)
            chunk_size = model_config.get("chunk_size", 1024*1024)
            self.chunk_size_var.set(str(chunk_size // (1024*1024)))
            
            self.log("配置加载成功")
        except Exception as e:
            self.log(f"配置加载失败: {e}")
            messagebox.showerror("错误", f"配置加载失败: {e}")
    
    def save_configs(self):
        try:
            # 保存分类类别配置
            categories_config = {
                "custom_categories": {},
                "keep_unknown_in_original": self.keep_unknown_var.get(),
                "min_keyword_count": int(self.min_keyword_count_var.get())
            }
            
            # 加载现有的分类配置，以保留未编辑的分类的关键词
            try:
                with open(self.config_paths["categories"], 'r', encoding='utf-8') as f:
                    existing_categories = json.load(f).get("custom_categories", {})
            except:
                existing_categories = {}
            
            # 获取所有分类类别及其关键词
            for i in range(self.categories_listbox.size()):
                category = self.categories_listbox.get(i)
                
                # 如果当前选中的是这个分类，从文本框中获取关键词
                if self.categories_listbox.curselection() and self.categories_listbox.curselection()[0] == i:
                    keywords_text = self.keywords_text.get(1.0, tk.END).strip()
                    keywords = [kw.strip() for kw in keywords_text.split('\n') if kw.strip()]
                else:
                    # 否则使用现有的关键词
                    keywords = existing_categories.get(category, [])
                
                categories_config["custom_categories"][category] = keywords
            
            with open(self.config_paths["categories"], 'w', encoding='utf-8') as f:
                json.dump(categories_config, f, ensure_ascii=False, indent=4)
            
            # 保存目录结构配置
            try:
                with open(self.config_paths["dir_structure"], 'r', encoding='utf-8') as f:
                    dir_structure_config = json.load(f)
            except:
                dir_structure_config = {
                    "target_directory": self.target_dir_var.get(),
                    "directory_rules": [],
                    "match_strategy": "best_match",
                    "keep_unknown_in_original": self.keep_unknown_var.get()
                }
            
            # 更新目标目录和未匹配目录
            dir_structure_config["target_directory"] = self.target_dir_var.get()
            dir_structure_config["unmatched_directory"] = self.unmatched_dir_var.get()
            dir_structure_config["keep_unknown_in_original"] = self.keep_unknown_var.get()
            
            # 保存目录结构配置
            with open(self.config_paths["dir_structure"], 'w', encoding='utf-8') as f:
                json.dump(dir_structure_config, f, ensure_ascii=False, indent=4)
            
            # 保存模型配置
            model_config = {
                "model_name": self.model_name_var.get(),
                "max_length": int(self.max_length_var.get()),
                "batch_size": int(self.batch_size_var.get()),
                "num_workers": int(self.num_workers_var.get()),
                "chunk_size": int(self.chunk_size_var.get()) * 1024 * 1024  # 转换为字节
            }
            
            with open(self.config_paths["config"], 'w', encoding='utf-8') as f:
                json.dump(model_config, f, ensure_ascii=False, indent=4)
            
            self.log("配置保存成功")
            messagebox.showinfo("成功", "配置保存成功")
        except Exception as e:
            self.log(f"配置保存失败: {e}")
            messagebox.showerror("错误", f"配置保存失败: {e}")
    
    def add_category(self):
        category_name = self.prompt_input("添加分类", "请输入分类名称:")
        if category_name and category_name not in [self.categories_listbox.get(i) for i in range(self.categories_listbox.size())]:
            self.categories_listbox.insert(tk.END, category_name)
            self.log(f"添加分类: {category_name}")
    
    def delete_category(self):
        try:
            selected_index = self.categories_listbox.curselection()[0]
            category_name = self.categories_listbox.get(selected_index)
            self.categories_listbox.delete(selected_index)
            self.log(f"删除分类: {category_name}")
        except IndexError:
            messagebox.showwarning("警告", "请先选择一个分类")
    
    def add_dir_rule(self):
        # 创建添加目录规则的对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("添加目录规则")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 路径输入
        ttk.Label(dialog, text="目录路径:").grid(row=0, column=0, sticky=tk.W, pady=10, padx=10)
        path_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=path_var, width=30).grid(row=0, column=1, sticky=tk.W, pady=10, padx=10)
        
        # 关键词输入
        ttk.Label(dialog, text="关键词(每行一个):").grid(row=1, column=0, sticky=tk.NW, pady=10, padx=10)
        keywords_text = scrolledtext.ScrolledText(dialog, wrap=tk.WORD, height=6, width=25)
        keywords_text.grid(row=1, column=1, sticky=tk.W, pady=10, padx=10)
        
        # 描述输入
        ttk.Label(dialog, text="描述:").grid(row=2, column=0, sticky=tk.W, pady=10, padx=10)
        description_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=description_var, width=30).grid(row=2, column=1, sticky=tk.W, pady=10, padx=10)
        
        # 按钮
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        def on_ok():
            path = path_var.get().strip()
            if not path:
                messagebox.showwarning("警告", "请输入目录路径")
                return
            
            # 获取关键词
            keywords = [kw.strip() for kw in keywords_text.get(1.0, tk.END).strip().split('\n') if kw.strip()]
            description = description_var.get().strip()
            
            # 保存目录规则
            try:
                with open(self.config_paths["dir_structure"], 'r', encoding='utf-8') as f:
                    dir_structure_config = json.load(f)
            except:
                dir_structure_config = {
                    "target_directory": self.target_dir_var.get(),
                    "directory_rules": [],
                    "match_strategy": "best_match",
                    "keep_unknown_in_original": True
                }
            
            # 添加新规则
            new_rule = {
                "path": path,
                "keywords": keywords,
                "description": description
            }
            dir_structure_config["directory_rules"].append(new_rule)
            
            # 保存配置
            with open(self.config_paths["dir_structure"], 'w', encoding='utf-8') as f:
                json.dump(dir_structure_config, f, ensure_ascii=False, indent=4)
            
            # 更新界面
            self.dir_rules_listbox.insert(tk.END, f"{path} - {description}")
            self.log(f"添加目录规则: {path} - {description}")
            
            dialog.destroy()
        
        ttk.Button(button_frame, text="确定", command=on_ok).pack(side=tk.LEFT, padx=20)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=20)
    
    def delete_dir_rule(self):
        selected_indices = self.dir_rules_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("警告", "请先选择要删除的目录规则")
            return
        
        index = selected_indices[0]
        rule_text = self.dir_rules_listbox.get(index)
        
        if messagebox.askyesno("确认", f"确定要删除目录规则：{rule_text} 吗？"):
            try:
                # 加载现有的目录规则配置
                with open(self.config_paths["dir_structure"], 'r', encoding='utf-8') as f:
                    dir_structure_config = json.load(f)
                
                # 从配置中删除对应的规则
                if 0 <= index < len(dir_structure_config.get("directory_rules", [])):
                    deleted_rule = dir_structure_config["directory_rules"].pop(index)
                    
                    # 保存更新后的配置
                    with open(self.config_paths["dir_structure"], 'w', encoding='utf-8') as f:
                        json.dump(dir_structure_config, f, ensure_ascii=False, indent=4)
                    
                    # 更新界面
                    self.dir_rules_listbox.delete(index)
                    self.log(f"删除目录规则: {deleted_rule.get('path')} - {deleted_rule.get('description')}")
                else:
                    self.log("删除失败：索引超出范围")
                    messagebox.showerror("错误", "删除失败：索引超出范围")
            except Exception as e:
                self.log(f"删除目录规则失败: {e}")
                messagebox.showerror("错误", f"删除目录规则失败: {e}")
    
    def on_category_select(self, event):
        try:
            selected_index = self.categories_listbox.curselection()[0]
            category_name = self.categories_listbox.get(selected_index)
            # 这里需要完善加载关键词的逻辑
            # 暂时清空关键词文本框
            self.keywords_text.delete(1.0, tk.END)
            # 加载分类配置文件中的关键词
            with open(self.config_paths["categories"], 'r', encoding='utf-8') as f:
                categories_config = json.load(f)
                keywords = categories_config.get("custom_categories", {}).get(category_name, [])
                self.keywords_text.insert(tk.END, "\n".join(keywords))
        except (IndexError, Exception):
            pass
    
    def on_dir_rule_select(self, event):
        # 这里需要完善目录规则选择的逻辑
        pass
    
    def run_classification(self):
        try:
            # 首先保存配置
            self.save_configs()
            
            # 检查必要的目录是否设置
            source_dir = self.source_dir_var.get()
            target_dir = self.target_dir_var.get()
            
            if not source_dir:
                messagebox.showwarning("警告", "请先选择待处理目录")
                return
            if not target_dir:
                messagebox.showwarning("警告", "请先选择目标目录")
                return
            
            if not os.path.exists(source_dir):
                messagebox.showerror("错误", "待处理目录不存在")
                return
            
            # 确保必要的目录存在
            os.makedirs(target_dir, exist_ok=True)
            
            # 显示进度条对话框
            progress_dialog = tk.Toplevel(self.root)
            progress_dialog.title("文件分类中")
            progress_dialog.geometry("500x150")
            progress_dialog.resizable(False, False)
            progress_dialog.transient(self.root)
            progress_dialog.grab_set()
            
            ttk.Label(progress_dialog, text="正在对文件进行分类，请稍候...").pack(pady=20)
            progress_var = tk.DoubleVar()
            progress_bar = ttk.Progressbar(progress_dialog, variable=progress_var, length=400, mode='determinate')
            progress_bar.pack(pady=10)
            status_label = ttk.Label(progress_dialog, text="准备开始...")
            status_label.pack(pady=5)
            
            # 启动分类线程
            classification_thread = threading.Thread(target=self._run_classification_thread, 
                                                    args=(source_dir, target_dir, progress_dialog, progress_var, status_label))
            classification_thread.daemon = True
            classification_thread.start()
            
        except Exception as e:
            self.log(f"分类启动失败: {e}")
            messagebox.showerror("错误", f"分类启动失败: {e}")
    
    def _run_classification_thread(self, source_dir, target_dir, progress_dialog, progress_var, status_label):
        try:
            # 创建分类器实例
            classifier = TextClassifier(
                config_path=self.config_paths["config"],
                categories_path=self.config_paths["categories"],
                dir_structure_path=self.config_paths["dir_structure"]
            )
            
            # 设置未匹配文件目录
            classifier.dir_structure["unmatched_directory"] = self.unmatched_dir_var.get()
            
            # 初始化目录规则缓存
            classifier.analyze_directory_structure(target_dir)
            
            # 获取所有要处理的文件
            all_files = []
            for root, _, files in os.walk(source_dir):
                for file in files:
                    all_files.append(os.path.join(root, file))
            
            total_files = len(all_files)
            processed_files = 0
            
            # 处理每个文件
            for file_path in all_files:
                try:
                    # 更新进度
                    processed_files += 1
                    progress_percentage = (processed_files / total_files) * 100
                    progress_var.set(progress_percentage)
                    
                    # 获取文件名用于显示
                    file_name = os.path.basename(file_path)
                    status_label.config(text=f"处理文件: {file_name} ({processed_files}/{total_files})")
                    progress_dialog.update_idletasks()
                    
                    # 调用原始的文本分类功能处理单个文件
                    classifier.process_single_file(file_path, target_dir)
                    
                    # 记录日志
                    self.log(f"已处理文件: {file_path}")
                except Exception as e:
                    error_msg = f"处理文件失败 {file_path}: {e}"
                    self.log(error_msg)
                    # 继续处理下一个文件，不中断整个过程
            
            # 分类完成后关闭对话框
            progress_dialog.destroy()
            
            # 显示完成消息
            self.root.after(0, lambda: messagebox.showinfo("完成", "文件分类已完成"))
            self.root.after(0, lambda: self.log(f"文件分类已完成，共处理 {processed_files} 个文件"))
        except Exception as e:
            error_msg = f"文件分类失败: {e}"
            self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
            self.root.after(0, lambda: self.log(error_msg))
            self.root.after(0, progress_dialog.destroy)
    
    def log(self, message):
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        logger.info(message)
    
    def prompt_input(self, title, prompt):
        # 创建一个简单的输入对话框
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        ttk.Label(dialog, text=prompt).pack(pady=20)
        
        input_var = tk.StringVar()
        input_entry = ttk.Entry(dialog, textvariable=input_var, width=30)
        input_entry.pack(pady=5)
        input_entry.focus()
        
        result = [None]
        
        def on_ok():
            result[0] = input_var.get()
            dialog.destroy()
        
        def on_cancel():
            dialog.destroy()
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="确定", command=on_ok).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=on_cancel).pack(side=tk.LEFT, padx=10)
        
        # 绑定Enter键确认
        dialog.bind('<Return>', lambda event: on_ok())
        # 绑定Escape键取消
        dialog.bind('<Escape>', lambda event: on_cancel())
        
        self.root.wait_window(dialog)
        return result[0]

if __name__ == "__main__":
    # 配置日志系统，输出到文件和控制台
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("app_launch_log.txt"),
            logging.StreamHandler()
        ]
    )
    
    logging.info("=== 应用程序启动 ===")
    logging.info(f"Python版本: {sys.version}")
    logging.info(f"当前工作目录: {os.getcwd()}")
    logging.info(f"程序路径: {sys.argv[0]}")
    logging.info(f"命令行参数: {sys.argv}")
    
    try:
        # 确保这是一个GUI应用程序，而不是命令行工具
        if len(sys.argv) > 1 and '--cli' in sys.argv:
            logging.warning("检测到CLI模式标志，但强制启动GUI模式")
        
        # 确保tkinter可以正常工作
        logging.info("正在初始化tkinter...")
        root = tk.Tk()
        logging.info("tkinter初始化成功")
        
        # 创建应用程序实例
        logging.info("正在创建TextClassificationApp实例...")
        app = TextClassificationApp(root)
        logging.info("应用程序实例创建成功")
        
        # 启动主事件循环
        logging.info("正在启动主事件循环...")
        root.mainloop()
        logging.info("主事件循环已退出")
        
    except Exception as e:
        error_msg = f"应用程序启动失败: {str(e)}"
        logging.error(error_msg)
        logging.exception("异常堆栈信息:")
        
        # 尝试显示错误消息（即使主窗口创建失败）
        try:
            error_root = tk.Tk()
            error_root.title("错误")
            error_root.geometry("400x200")
            
            error_label = tk.Label(error_root, text=error_msg, wraplength=350, padx=20, pady=20)
            error_label.pack()
            
            ok_button = tk.Button(error_root, text="确定", command=error_root.destroy)
            ok_button.pack(pady=10)
            
            error_root.mainloop()
        except:
            logging.critical("无法显示错误消息窗口")
    finally:
        logging.info("=== 应用程序退出 ===")