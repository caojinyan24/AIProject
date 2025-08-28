import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json
import random
import os
import datetime
import requests
import re

class VocabularyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("dict_note")
        self.root.geometry("600x400")
        
        # 设置中文字体
        self.font = ("SimHei", 12)
        self.large_font = ("SimHei", 20, "bold")
        
        # 获取用户的文档目录，确保应用程序在任何位置都能找到数据文件
        self.user_documents = os.path.expanduser("~/Documents")
        
        # 创建dict_note文件夹
        self.app_folder = os.path.join(self.user_documents, "dict_note")
        if not os.path.exists(self.app_folder):
            os.makedirs(self.app_folder)
            
        # 设置数据文件路径
        self.data_file = os.path.join(self.app_folder, "vocabulary_data.json")
        
        # 如果是第一次运行或没有数据文件，检查当前目录是否有数据文件并复制
        if not os.path.exists(self.data_file) and os.path.exists("vocabulary_data.json"):
            import shutil
            shutil.copy2("vocabulary_data.json", self.data_file)
        
        # 加载词汇数据
        self.load_data()
        
        # 创建UI
        self.create_ui()
        
    def load_data(self):
        # 检查数据文件是否存在，不存在则创建
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            except:
                self.data = {"vocabulary": [], "study_history": []}
        else:
            self.data = {"vocabulary": [], "study_history": []}
        
    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def create_ui(self):
        # 创建选项卡
        self.tab_control = ttk.Notebook(self.root)
        
        # 学习选项卡
        self.study_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.study_tab, text="学习")
        
        # 单词管理选项卡
        self.manage_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.manage_tab, text="单词管理")
        
        # 学习记录选项卡
        self.history_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.history_tab, text="学习记录")
        
        # 翻译选项卡
        self.translation_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.translation_tab, text="单词翻译")
        
        self.tab_control.pack(expand=1, fill="both")
        
        # 设置各选项卡的内容
        self.setup_study_tab()
        self.setup_manage_tab()
        self.setup_history_tab()
        self.setup_translation_tab()
    
    def setup_study_tab(self):
        # 学习区域
        self.word_frame = tk.Frame(self.study_tab)
        self.word_frame.pack(pady=20, fill=tk.BOTH, expand=True)
        
        # 单词显示
        self.word_label = tk.Label(self.word_frame, text="点击开始学习", font=self.large_font)
        self.word_label.pack(pady=20)
        
        # 释义显示
        self.definition_label = tk.Label(self.word_frame, text="", font=self.font, wraplength=500)
        self.definition_label.pack(pady=10)
        
        # 例句显示
        self.example_label = tk.Label(self.word_frame, text="", font=self.font, wraplength=500, fg="gray")
        self.example_label.pack(pady=10)
        
        # 按钮区域
        self.button_frame = tk.Frame(self.study_tab)
        self.button_frame.pack(pady=20)
        
        self.show_definition_btn = tk.Button(self.button_frame, text="显示释义", command=self.show_definition, font=self.font)
        self.show_definition_btn.pack(side=tk.LEFT, padx=10)
        
        self.known_btn = tk.Button(self.button_frame, text="认识", command=self.mark_known, font=self.font, bg="lightgreen")
        self.known_btn.pack(side=tk.LEFT, padx=10)
        
        self.unknown_btn = tk.Button(self.button_frame, text="不认识", command=self.mark_unknown, font=self.font, bg="lightcoral")
        self.unknown_btn.pack(side=tk.LEFT, padx=10)
        
        self.next_btn = tk.Button(self.button_frame, text="下一个", command=self.next_word, font=self.font)
        self.next_btn.pack(side=tk.LEFT, padx=10)
        
        # 初始化当前单词
        self.current_word = None
        self.start_new_session()
    
    def start_new_session(self):
        # 找出今天或之前需要复习的单词
        today = datetime.date.today().strftime("%Y-%m-%d")
        self.review_words = [word for word in self.data["vocabulary"] if word.get("next_review", today) <= today]
        
        # 如果没有需要复习的单词，使用所有单词
        if not self.review_words and self.data["vocabulary"]:
            self.review_words = self.data["vocabulary"].copy()
            # 打乱顺序
            random.shuffle(self.review_words)
        
        self.session_words = self.review_words[:20]  # 每次学习最多20个单词
        self.current_index = 0
        self.session_known_count = 0
        self.session_unknown_count = 0
        self.session_start_time = datetime.datetime.now()
        
        # 如果有单词，显示第一个
        if self.session_words:
            self.show_word(self.session_words[0])
        else:
            self.word_label.config(text="暂无单词，请先添加单词！")
            self.definition_label.config(text="")
            self.example_label.config(text="")
    
    def show_word(self, word):
        self.current_word = word
        self.word_label.config(text=word["word"])
        self.definition_label.config(text="")
        self.example_label.config(text="")
    
    def show_definition(self):
        if not self.current_word:
            return
        
        # 显示释义
        pos_text = f"{self.current_word.get('part_of_speech', '')} " if self.current_word.get('part_of_speech') else ""
        self.definition_label.config(text=f"{pos_text}{self.current_word['definition']}")
        
        # 显示例句
        if self.current_word.get('example'):
            self.example_label.config(text=f"例句: {self.current_word['example']}")
        else:
            self.example_label.config(text="")
    
    def mark_known(self):
        self.update_word_knowledge(True)
        self.session_known_count += 1
        self.next_word()
    
    def mark_unknown(self):
        self.update_word_knowledge(False)
        self.session_unknown_count += 1
        self.next_word()
    
    def update_word_knowledge(self, known):
        if not self.current_word:
            return
        
        # 根据记忆情况设置下次复习时间
        # 简单的间隔重复算法：认识则增加间隔，不认识则缩短间隔
        review_count = self.current_word.get("review_count", 0) + 1
        
        if known:
            # 认识的单词，间隔递增
            if review_count == 1:
                days_later = 1
            elif review_count == 2:
                days_later = 3
            elif review_count == 3:
                days_later = 7
            elif review_count == 4:
                days_later = 15
            else:
                days_later = 30
        else:
            # 不认识的单词，缩短间隔
            days_later = 1
            # 重置复习次数
            review_count = max(1, review_count - 2)
        
        # 计算下次复习日期
        next_review = (datetime.date.today() + datetime.timedelta(days=days_later)).strftime("%Y-%m-%d")
        
        # 更新单词信息
        word_index = next((i for i, w in enumerate(self.data["vocabulary"]) if w["word"] == self.current_word["word"]), -1)
        if word_index != -1:
            self.data["vocabulary"][word_index]["review_count"] = review_count
            self.data["vocabulary"][word_index]["next_review"] = next_review
            self.data["vocabulary"][word_index]["last_review"] = datetime.date.today().strftime("%Y-%m-%d")
            self.data["vocabulary"][word_index]["mastery_level"] = min(5, max(1, self.current_word.get("mastery_level", 1) + (1 if known else -1)))
            
            self.save_data()
    
    def next_word(self):
        # 检查是否还有单词
        if self.current_index < len(self.session_words) - 1:
            self.current_index += 1
            self.show_word(self.session_words[self.current_index])
        else:
            # 学习完成
            session_end_time = datetime.datetime.now()
            duration = int((session_end_time - self.session_start_time).total_seconds() / 60)
            
            # 记录学习历史
            self.data["study_history"].append({
                "date": datetime.date.today().strftime("%Y-%m-%d"),
                "known_count": self.session_known_count,
                "unknown_count": self.session_unknown_count,
                "duration": duration
            })
            self.save_data()
            
            # 显示学习结果
            messagebox.showinfo("学习完成", f"本次学习完成！\n认识: {self.session_known_count} 个单词\n不认识: {self.session_unknown_count} 个单词\n学习时长: {duration} 分钟")
            
            # 开始新的学习会话
            self.start_new_session()
    
    def setup_manage_tab(self):
        # 创建控件
        control_frame = tk.Frame(self.manage_tab)
        control_frame.pack(pady=10, fill=tk.X)
        
        tk.Label(control_frame, text="单词：", font=self.font).grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.word_entry = tk.Entry(control_frame, font=self.font)
        self.word_entry.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W+tk.E)
        
        tk.Label(control_frame, text="词性：", font=self.font).grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.pos_entry = tk.Entry(control_frame, font=self.font)
        self.pos_entry.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W+tk.E)
        
        tk.Label(control_frame, text="释义：", font=self.font).grid(row=2, column=0, padx=5, pady=5, sticky=tk.NW)
        self.definition_text = tk.Text(control_frame, height=3, width=40, font=self.font)
        self.definition_text.grid(row=2, column=1, padx=5, pady=5, sticky=tk.W+tk.E+tk.N+tk.S)
        
        tk.Label(control_frame, text="例句：", font=self.font).grid(row=3, column=0, padx=5, pady=5, sticky=tk.NW)
        self.example_text = tk.Text(control_frame, height=2, width=40, font=self.font)
        self.example_text.grid(row=3, column=1, padx=5, pady=5, sticky=tk.W+tk.E+tk.N+tk.S)
        
        # 设置列权重，使输入框可以扩展
        control_frame.grid_columnconfigure(1, weight=1)
        
        # 按钮
        button_frame = tk.Frame(self.manage_tab)
        button_frame.pack(pady=10)
        
        self.add_btn = tk.Button(button_frame, text="添加单词", command=self.add_word, font=self.font)
        self.add_btn.pack(side=tk.LEFT, padx=10)
        
        self.update_btn = tk.Button(button_frame, text="更新单词", command=self.update_word, font=self.font)
        self.update_btn.pack(side=tk.LEFT, padx=10)
        
        self.delete_btn = tk.Button(button_frame, text="删除单词", command=self.delete_word, font=self.font)
        self.delete_btn.pack(side=tk.LEFT, padx=10)
        
        self.clear_btn = tk.Button(button_frame, text="清空输入", command=self.clear_entries, font=self.font)
        self.clear_btn.pack(side=tk.LEFT, padx=10)
        
        # 单词列表
        list_frame = tk.Frame(self.manage_tab)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建滚动条
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建列表框
        self.word_listbox = tk.Listbox(list_frame, font=self.font, yscrollcommand=scrollbar.set, width=50, height=10)
        self.word_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.word_listbox.yview)
        
        # 绑定列表框选择事件
        self.word_listbox.bind('<<ListboxSelect>>', self.on_word_select)
        
        # 加载单词列表
        self.refresh_word_list()
    
    def refresh_word_list(self):
        # 清空列表
        self.word_listbox.delete(0, tk.END)
        
        # 添加单词到列表
        for word_info in self.data["vocabulary"]:
            display_text = f"{word_info['word']} - {word_info.get('part_of_speech', '')} - {word_info['definition'][:30]}..."
            self.word_listbox.insert(tk.END, display_text)
    
    def add_word(self):
        # 获取输入
        word = self.word_entry.get().strip()
        pos = self.pos_entry.get().strip()
        definition = self.definition_text.get("1.0", tk.END).strip()
        example = self.example_text.get("1.0", tk.END).strip()
        
        # 验证输入
        if not word or not definition:
            messagebox.showerror("错误", "单词和释义不能为空！")
            return
        
        # 检查单词是否已存在
        for word_info in self.data["vocabulary"]:
            if word_info["word"].lower() == word.lower():
                messagebox.showerror("错误", "该单词已存在！")
                return
        
        # 添加单词
        word_data = {
            "word": word,
            "definition": definition,
        }
        
        if pos:
            word_data["part_of_speech"] = pos
        if example:
            word_data["example"] = example
        
        self.data["vocabulary"].append(word_data)
        self.save_data()
        
        # 刷新列表
        self.refresh_word_list()
        
        # 清空输入
        self.clear_entries()
        
        messagebox.showinfo("成功", f"单词 '{word}' 已添加！")
    
    def on_word_select(self, event):
        # 获取选中的索引
        selection = self.word_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        if index >= len(self.data["vocabulary"]):
            return
        
        # 获取单词信息
        word_info = self.data["vocabulary"][index]
        
        # 填充输入框
        self.word_entry.delete(0, tk.END)
        self.word_entry.insert(0, word_info["word"])
        
        self.pos_entry.delete(0, tk.END)
        self.pos_entry.insert(0, word_info.get("part_of_speech", ""))
        
        self.definition_text.delete("1.0", tk.END)
        self.definition_text.insert("1.0", word_info["definition"])
        
        self.example_text.delete("1.0", tk.END)
        self.example_text.insert("1.0", word_info.get("example", ""))
    
    def update_word(self):
        # 获取选中的索引
        selection = self.word_listbox.curselection()
        if not selection:
            messagebox.showerror("错误", "请先选择要更新的单词！")
            return
        
        index = selection[0]
        if index >= len(self.data["vocabulary"]):
            return
        
        # 获取输入
        word = self.word_entry.get().strip()
        pos = self.pos_entry.get().strip()
        definition = self.definition_text.get("1.0", tk.END).strip()
        example = self.example_text.get("1.0", tk.END).strip()
        
        # 验证输入
        if not word or not definition:
            messagebox.showerror("错误", "单词和释义不能为空！")
            return
        
        # 检查单词是否与其他单词重复
        original_word = self.data["vocabulary"][index]["word"]
        if word.lower() != original_word.lower():
            for word_info in self.data["vocabulary"]:
                if word_info["word"].lower() == word.lower():
                    messagebox.showerror("错误", "该单词已存在！")
                    return
        
        # 更新单词
        self.data["vocabulary"][index]["word"] = word
        self.data["vocabulary"][index]["definition"] = definition
        
        if pos:
            self.data["vocabulary"][index]["part_of_speech"] = pos
        elif "part_of_speech" in self.data["vocabulary"][index]:
            del self.data["vocabulary"][index]["part_of_speech"]
            
        if example:
            self.data["vocabulary"][index]["example"] = example
        elif "example" in self.data["vocabulary"][index]:
            del self.data["vocabulary"][index]["example"]
        
        self.save_data()
        
        # 刷新列表
        self.refresh_word_list()
        
        messagebox.showinfo("成功", f"单词 '{word}' 已更新！")
    
    def delete_word(self):
        # 获取选中的索引
        selection = self.word_listbox.curselection()
        if not selection:
            messagebox.showerror("错误", "请先选择要删除的单词！")
            return
        
        index = selection[0]
        if index >= len(self.data["vocabulary"]):
            return
        
        # 确认删除
        word = self.data["vocabulary"][index]["word"]
        if messagebox.askyesno("确认", f"确定要删除单词 '{word}' 吗？"):
            # 删除单词
            self.data["vocabulary"].pop(index)
            self.save_data()
            
            # 刷新列表
            self.refresh_word_list()
            
            # 清空输入
            self.clear_entries()
            
            messagebox.showinfo("成功", f"单词 '{word}' 已删除！")
    
    def clear_entries(self):
        self.word_entry.delete(0, tk.END)
        self.pos_entry.delete(0, tk.END)
        self.definition_text.delete("1.0", tk.END)
        self.example_text.delete("1.0", tk.END)
    
    def setup_history_tab(self):
        # 创建滚动条
        scrollbar = tk.Scrollbar(self.history_tab)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建文本框显示历史记录
        self.history_text = tk.Text(self.history_tab, font=self.font, yscrollcommand=scrollbar.set, wrap=tk.WORD)
        self.history_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.config(command=self.history_text.yview)
        
        # 禁止编辑
        self.history_text.config(state=tk.DISABLED)
        
        # 刷新历史记录
        self.refresh_history()
        
        # 添加刷新按钮
        refresh_btn = tk.Button(self.history_tab, text="刷新", command=self.refresh_history, font=self.font)
        refresh_btn.pack(pady=10)
    
    def refresh_history(self):
        # 清空文本框
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete("1.0", tk.END)
        
        # 没有历史记录
        if not self.data["study_history"]:
            self.history_text.insert(tk.END, "暂无学习记录")
            self.history_text.config(state=tk.DISABLED)
            return
        
        # 按时间倒序显示
        for history in reversed(self.data["study_history"]):
            self.history_text.insert(tk.END, f"日期：{history['date']}\n")
            self.history_text.insert(tk.END, f"学习成果：认识 {history['known_count']} 个，不认识 {history['unknown_count']} 个\n")
            self.history_text.insert(tk.END, f"学习时长：{history['duration']} 分钟\n")
            self.history_text.insert(tk.END, "-" * 50 + "\n\n")
        
        # 禁止编辑
        self.history_text.config(state=tk.DISABLED)
    
    def setup_translation_tab(self):
        # 创建输入区域
        input_frame = tk.Frame(self.translation_tab)
        input_frame.pack(pady=10, fill=tk.X, padx=10)
        
        tk.Label(input_frame, text="请输入要翻译的单词：", font=self.font).pack(side=tk.LEFT, padx=5)
        self.translation_entry = tk.Entry(input_frame, font=self.font)
        self.translation_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.translation_entry.bind('<Return>', lambda event: self.translate_word())
        
        self.translate_btn = tk.Button(input_frame, text="翻译", command=self.translate_word, font=self.font)
        self.translate_btn.pack(side=tk.LEFT, padx=5)
        
        # 创建结果显示区域
        result_frame = tk.Frame(self.translation_tab)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建滚动条
        scrollbar = tk.Scrollbar(result_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建文本框显示翻译结果
        self.translation_result = tk.Text(result_frame, font=self.font, yscrollcommand=scrollbar.set, wrap=tk.WORD, height=10)
        self.translation_result.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.translation_result.yview)
        
        # 禁止编辑
        self.translation_result.config(state=tk.DISABLED)
        
        # 创建添加按钮
        button_frame = tk.Frame(self.translation_tab)
        button_frame.pack(pady=10)
        
        self.add_to_vocab_btn = tk.Button(button_frame, text="添加到单词本", command=self.add_translated_word, font=self.font, state=tk.DISABLED)
        self.add_to_vocab_btn.pack(pady=5)
        
        # 存储当前翻译的单词和释义
        self.current_translation = {}
    
    def translate_word(self):
        # 获取要翻译的文本
        text = self.translation_entry.get().strip()
        if not text:
            messagebox.showinfo("提示", "请输入要翻译的文本！")
            return
        
        # 清空之前的结果
        self.translation_result.config(state=tk.NORMAL)
        self.translation_result.delete("1.0", tk.END)
        self.translation_result.config(state=tk.DISABLED)
        
        try:
            # 改进的语言识别功能：基于字符比例和特征检测
            # 1. 计算中文和英文的字符比例
            chinese_chars = [char for char in text if '\u4e00' <= char <= '\u9fff']
            english_chars = [char for char in text if 'a' <= char.lower() <= 'z']
            
            total_chars = max(1, len(text))  # 避免除以零
            chinese_ratio = len(chinese_chars) / total_chars
            english_ratio = len(english_chars) / total_chars
            
            # 2. 智能判断语言
            # 如果中文比例 > 30% 或 中文数量 > 英文数量，判断为中文
            is_chinese = chinese_ratio > 0.3 or (len(chinese_chars) > len(english_chars) and chinese_ratio > 0.1)
            
            # 3. 特殊情况处理：纯数字或符号
            if len(chinese_chars) == 0 and len(english_chars) == 0:
                is_chinese = False  # 默认为非中文
                
            # 显示识别结果
            detected_language = "中文" if is_chinese else "英文"
            
            # 先显示语言识别结果
            self.translation_result.config(state=tk.NORMAL)
            self.translation_result.insert(tk.END, f"原文: {text}\n")
            self.translation_result.insert(tk.END, f"检测到的语言: {detected_language}\n\n")
            self.translation_result.config(state=tk.DISABLED)
            
            # 使用多种翻译API组合，提高成功率
            definitions = []
            
            if is_chinese:
                # 中译英 - 尝试多个翻译服务以提高成功率
                translation_apis = [
                    # 1. 百度翻译API
                    {
                        "url": "https://api.mymemory.translated.net/get",
                        "params": {
                            "q": text,
                            "langpair": "zh|en"
                        }
                    },
                    # 2. 有道翻译API 替代方案
                    {
                        "url": "https://api.mymemory.translated.net/get",
                        "params": {
                            "q": text,
                            "langpair": "zh-CN|en"
                        }
                    },
                    # 3. 备选翻译接口
                    {
                        "url": "https://fanyi-api.baidu.com/api/trans/vip/translate",
                        "params": {
                            "q": text,
                            "from": "zh",
                            "to": "en",
                            "appid": "20230401001653384",  # 公开测试用appid
                            "salt": "1435660288",
                            "sign": "12345678"
                        }
                    }
                ]
                
                headers = {
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36",
                    "Accept": "application/json, text/javascript, */*; q=0.01",
                    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
                    "X-Requested-With": "XMLHttpRequest"
                }
                
                # 尝试每个翻译API
                for api in translation_apis:
                    if definitions:
                        break  # 如果已经有结果，就停止尝试
                    
                    try:
                        # 打印详细的API调用信息（会在终端中显示）
                        print(f"\n[翻译API调试信息]")
                        print(f"调用API: {api['url']}")
                        print(f"请求参数: {api['params']}")
                        
                        # 检查是否支持中译英
                        if ("langpair" in api["params"] and (api["params"]["langpair"].startswith("zh") or api["params"]["langpair"].startswith("zh-CN"))) or \
                           (api["params"].get("from") == "zh" and api["params"].get("to") == "en"):
                            print(f"API支持中译英功能")
                        
                        response = requests.get(api["url"], params=api["params"], headers=headers, timeout=5)
                        print(f"响应状态码: {response.status_code}")
                        
                        try:
                            result = response.json()
                            print(f"响应内容(JSON格式): {result}")
                        except ValueError:
                            # 如果响应不是JSON格式
                            print(f"响应内容(非JSON格式): {response.text[:200]}...")
                            result = {}
                        
                        # 解析翻译结果
                        if "responseData" in result and "translatedText" in result["responseData"]:
                            # 处理mymemory翻译结果
                            translated_text = result["responseData"]["translatedText"]
                            if translated_text and translated_text.strip() and translated_text.lower() != text.lower():
                                definitions.append(translated_text)
                        elif "trans_result" in result and isinstance(result["trans_result"], list):
                            # 处理百度翻译结果
                            for item in result["trans_result"]:
                                if "dst" in item and item["dst"]:
                                    definitions.append(item["dst"])
                        elif "dst" in result:
                            definitions.append(result["dst"])
                        
                        print(f"从该API获取的翻译结果数量: {len(definitions)}")
                    
                    except Exception as e:
                        print(f"尝试翻译API {api['url']} 时出错: {type(e).__name__}: {str(e)}")
                        # 打印异常的详细信息，包括堆栈跟踪
                        import traceback
                        traceback.print_exc()
            else:
                # 英译中 - 保持原有逻辑
                url = "https://fanyi.baidu.com/sug"
                params = {"kw": text}
                
                headers = {
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
                }
                
                try:
                    response = requests.get(url, params=params, headers=headers, timeout=5)
                    result = response.json()
                    
                    if "data" in result and result["data"]:
                        for item in result["data"]:
                            if "v" in item and "k" in item:
                                # 提取词性和释义
                                parts = item["v"].split(';')
                                for part in parts:
                                    if '\t' in part:
                                        pos, def_text = part.split('\t', 1)
                                        definitions.append(f"{pos}. {def_text}")
                                    else:
                                        definitions.append(part)
                except Exception as e:
                    print(f"英译中时出错: {e}")
            
            # 处理翻译结果
            self.translation_result.config(state=tk.NORMAL)
            
            if is_chinese:
                # 中译英结果处理
                if definitions:
                    self.translation_result.insert(tk.END, "翻译结果:\n")
                    for i, definition in enumerate(definitions, 1):
                        self.translation_result.insert(tk.END, f"{i}. {definition}\n")
                    
                    # 存储当前翻译结果，用于添加到单词本
                    self.current_translation = {
                        "word": definitions[0],  # 使用第一个翻译结果作为单词
                        "definitions": [text]  # 将原文作为释义
                    }
                    # 启用添加按钮
                    self.add_to_vocab_btn.config(state=tk.NORMAL)
                else:
                    # 如果所有API都失败，尝试使用本地词典作为最后的后备
                    # 增加更多常用词汇以提高基本词汇的翻译成功率
                    common_chinese_dict = {
                        "书": "book",
                        "苹果": "apple",
                        "电脑": "computer",
                        "手机": "mobile phone",
                        "学习": "study",
                        "工作": "work",
                        "中国": "China",
                        "北京": "Beijing",
                        "桌子": "table",
                        "椅子": "chair",
                        "杯子": "cup",
                        "钢笔": "pen",
                        "铅笔": "pencil",
                        "书包": "schoolbag",
                        "教室": "classroom",
                        "老师": "teacher",
                        "学生": "student",
                        "朋友": "friend",
                        "家庭": "family",
                        "父亲": "father",
                        "母亲": "mother",
                        "兄弟": "brother",
                        "姐妹": "sister",
                        "食物": "food",
                        "水": "water",
                        "米饭": "rice",
                        "面条": "noodles",
                        "面包": "bread",
                        "牛奶": "milk",
                        "茶": "tea",
                        "咖啡": "coffee",
                        "红色": "red",
                        "蓝色": "blue",
                        "绿色": "green",
                        "黄色": "yellow",
                        "黑色": "black",
                        "白色": "white",
                        "大的": "big",
                        "小的": "small",
                        "高的": "tall",
                        "矮的": "short",
                        "胖的": "fat",
                        "瘦的": "thin",
                        "好的": "good",
                        "坏的": "bad",
                        "新的": "new",
                        "旧的": "old",
                        "热的": "hot",
                        "冷的": "cold",
                        "多的": "many",
                        "少的": "few",
                        "一": "one",
                        "二": "two",
                        "三": "three",
                        "四": "four",
                        "五": "five",
                        "六": "six",
                        "七": "seven",
                        "八": "eight",
                        "九": "nine",
                        "十": "ten"
                    }
                    
                    if text in common_chinese_dict:
                        local_translation = common_chinese_dict[text]
                        self.translation_result.insert(tk.END, "翻译结果 (本地词典):\n")
                        self.translation_result.insert(tk.END, f"1. {local_translation}\n")
                        
                        self.current_translation = {
                            "word": local_translation,
                            "definitions": [text]
                        }
                        self.add_to_vocab_btn.config(state=tk.NORMAL)
                    else:
                        self.translation_result.insert(tk.END, "未找到翻译结果。\n\n提示: 翻译服务可能暂时不可用，请稍后再试。\n如果问题持续，请检查网络连接。\n\n如何查看详细日志：\n1. 关闭当前应用\n2. 打开终端（Terminal）\n3. 输入命令：cd /Users/caojinyan/Documents/github/note_book/dist && ./dict_note\n4. 应用将在终端中运行，所有API调用详情和错误信息都会显示在终端中")
                        self.add_to_vocab_btn.config(state=tk.DISABLED)
            else:
                # 英译中结果处理
                if definitions:
                    self.translation_result.insert(tk.END, "释义:\n")
                    for i, definition in enumerate(definitions, 1):
                        self.translation_result.insert(tk.END, f"{i}. {definition}\n")
                    
                    # 存储当前翻译结果，用于添加到单词本
                    self.current_translation = {
                        "word": text,
                        "definitions": definitions
                    }
                    
                    # 启用添加按钮
                    self.add_to_vocab_btn.config(state=tk.NORMAL)
                else:
                    self.translation_result.insert(tk.END, "未找到该单词的翻译结果。\n\n提示: 请检查单词拼写或稍后再试。")
                    self.add_to_vocab_btn.config(state=tk.DISABLED)
            
            self.translation_result.config(state=tk.DISABLED)
            
        except requests.exceptions.RequestException as e:
            messagebox.showerror("错误", f"查询失败: {str(e)}")
            messagebox.showinfo("提示", "可能是网络问题或API限制，请稍后再试。")
        except Exception as e:
            messagebox.showerror("错误", f"翻译过程中发生错误: {str(e)}")
    
    def add_translated_word(self):
        if not self.current_translation:
            return
        
        word = self.current_translation["word"]
        definitions = self.current_translation["definitions"]
        
        # 检查单词是否已存在
        for word_info in self.data["vocabulary"]:
            if word_info["word"].lower() == word.lower():
                self.translation_entry.delete(0, tk.END)  # 清空翻译输入框
                return
        
        # 将所有释义合并为一个字符串
        combined_definition = "\n".join(definitions)
        
        # 添加到单词本
        word_data = {
            "word": word,
            "definition": combined_definition
        }
        
        self.data["vocabulary"].append(word_data)
        self.save_data()
        
        # 如果在单词管理选项卡，刷新单词列表
        if hasattr(self, 'word_listbox'):
            self.refresh_word_list()
        
        # 清空翻译输入框
        self.translation_entry.delete(0, tk.END)

if __name__ == "__main__":
    # 确保中文正常显示
    root = tk.Tk()
    app = VocabularyApp(root)
    root.mainloop()