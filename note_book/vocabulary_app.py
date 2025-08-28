import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json
import random
import os
import datetime

class VocabularyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("单词记忆助手")
        self.root.geometry("600x400")
        
        # 设置中文字体
        self.font = ("SimHei", 12)
        self.large_font = ("SimHei", 20, "bold")
        
        # 数据文件路径
        self.data_file = "vocabulary_data.json"
        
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
        
        self.tab_control.pack(expand=1, fill="both")
        
        # 设置各选项卡的内容
        self.setup_study_tab()
        self.setup_manage_tab()
        self.setup_history_tab()
    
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
        # 选择需要学习的单词
        if not self.data["vocabulary"]:
            messagebox.showinfo("提示", "请先添加单词！")
            return
        
        # 记录学习开始时间
        self.session_start_time = datetime.datetime.now()
        self.session_known_count = 0
        self.session_unknown_count = 0
        
        # 获取今天需要复习的单词
        today = datetime.date.today().strftime("%Y-%m-%d")
        review_words = []
        new_words = []
        
        for word in self.data["vocabulary"]:
            if word.get("next_review") == today or not word.get("next_review"):
                review_words.append(word)
            else:
                # 也加入一些新单词或不常复习的单词
                new_words.append(word)
        
        # 如果没有需要复习的单词，从所有单词中随机选择
        if not review_words:
            review_words = random.sample(new_words, min(10, len(new_words)))
        
        # 打乱顺序
        random.shuffle(review_words)
        self.study_queue = review_words
        
        # 开始学习
        self.next_word()
    
    def next_word(self):
        if not self.study_queue:
            # 学习会话结束
            self.word_label.config(text="学习结束！")
            self.definition_label.config(text=f"本次学习：认识 {self.session_known_count} 个单词，不认识 {self.session_unknown_count} 个单词")
            self.example_label.config(text="")
            
            # 记录学习历史
            end_time = datetime.datetime.now()
            duration = (end_time - self.session_start_time).total_seconds() / 60
            self.data["study_history"].append({
                "date": end_time.strftime("%Y-%m-%d %H:%M:%S"),
                "known_count": self.session_known_count,
                "unknown_count": self.session_unknown_count,
                "duration": round(duration, 1)
            })
            self.save_data()
            
            return
        
        # 获取下一个单词
        self.current_word = self.study_queue.pop()
        self.word_label.config(text=self.current_word["word"])
        self.definition_label.config(text="点击'显示释义'查看释义")
        self.example_label.config(text="")
        self.show_definition_btn.config(state=tk.NORMAL)
    
    def show_definition(self):
        if not self.current_word:
            return
        
        # 显示释义
        definition_text = f"释义：{self.current_word['definition']}"
        if "part_of_speech" in self.current_word:
            definition_text = f"{self.current_word['part_of_speech']} {definition_text}"
        
        self.definition_label.config(text=definition_text)
        
        # 显示例句（如果有）
        if "example" in self.current_word:
            self.example_label.config(text=f"例句：{self.current_word['example']}")
        
        self.show_definition_btn.config(state=tk.DISABLED)
    
    def mark_known(self):
        if not self.current_word:
            return
        
        self.session_known_count += 1
        
        # 更新单词的复习信息
        self.update_word_review_info(self.current_word, known=True)
        self.next_word()
    
    def mark_unknown(self):
        if not self.current_word:
            return
        
        self.session_unknown_count += 1
        
        # 更新单词的复习信息
        self.update_word_review_info(self.current_word, known=False)
        self.next_word()
    
    def update_word_review_info(self, word, known):
        # 根据记忆情况设置下次复习时间
        # 简单的间隔重复算法：认识则增加间隔，不认识则缩短间隔
        review_count = word.get("review_count", 0) + 1
        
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
        word_index = next((i for i, w in enumerate(self.data["vocabulary"]) if w["word"] == word["word"]), -1)
        if word_index != -1:
            self.data["vocabulary"][word_index]["review_count"] = review_count
            self.data["vocabulary"][word_index]["next_review"] = next_review
            self.data["vocabulary"][word_index]["last_review"] = datetime.date.today().strftime("%Y-%m-%d")
            self.data["vocabulary"][word_index]["mastery_level"] = min(5, max(1, word.get("mastery_level", 1) + (1 if known else -1)))
            
            self.save_data()
    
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

if __name__ == "__main__":
    # 确保中文正常显示
    root = tk.Tk()
    app = VocabularyApp(root)
    root.mainloop()