#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import random
import os
import datetime
import time
import requests
import re

class VocabularyCLI:
    def __init__(self):
        # 数据文件路径
        self.data_file = "vocabulary_data.json"
        
        # 加载词汇数据
        self.load_data()
    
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
    
    def clear_screen(self):
        # 跨平台清屏
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_menu(self):
        self.clear_screen()
        print("=" * 50)
        print("          单词记忆助手 (命令行版)")
        print("=" * 50)
        print("1. 开始学习")
        print("2. 单词管理")
        print("3. 学习记录")
        print("4. 单词查询")
        print("5. 退出程序")
        print("=" * 50)
    
    def start_study(self):
        if not self.data["vocabulary"]:
            print("\n错误: 请先添加单词！")
            input("按Enter键返回主菜单...")
            return
        
        # 记录学习开始时间
        session_start_time = datetime.datetime.now()
        session_known_count = 0
        session_unknown_count = 0
        
        # 获取今天需要复习的单词
        today = datetime.date.today().strftime("%Y-%m-%d")
        review_words = []
        new_words = []
        
        for word in self.data["vocabulary"]:
            if word.get("next_review") == today or not word.get("next_review"):
                review_words.append(word)
            else:
                new_words.append(word)
        
        # 如果没有需要复习的单词，从所有单词中随机选择
        if not review_words:
            review_words = random.sample(new_words, min(10, len(new_words)))
        
        # 打乱顺序
        random.shuffle(review_words)
        
        # 开始学习
        print(f"\n本次学习共 {len(review_words)} 个单词。")
        print("输入 'd' 显示释义, 'y' 认识, 'n' 不认识, 'q' 退出学习\n")
        
        for word in review_words:
            self.clear_screen()
            print("=" * 50)
            print(f"单词: {word['word']}")
            print("=" * 50)
            print("释义: 按 'd' 显示")
            print("=" * 50)
            
            while True:
                choice = input("请输入选择 (d/y/n/q): ").lower().strip()
                
                if choice == 'd':
                    # 显示释义
                    print("=" * 50)
                    print(f"单词: {word['word']}")
                    if "part_of_speech" in word:
                        print(f"词性: {word['part_of_speech']}")
                    print(f"释义: {word['definition']}")
                    if "example" in word:
                        print(f"例句: {word['example']}")
                    print("=" * 50)
                elif choice == 'y':
                    # 标记为认识
                    session_known_count += 1
                    self.update_word_review_info(word, known=True)
                    break
                elif choice == 'n':
                    # 标记为不认识
                    session_unknown_count += 1
                    self.update_word_review_info(word, known=False)
                    break
                elif choice == 'q':
                    # 退出学习
                    print("\n已退出学习模式")
                    return
                else:
                    print("无效的选择，请重新输入")
            
            # 短暂停顿
            time.sleep(0.5)
        
        # 学习会话结束
        self.clear_screen()
        print("=" * 50)
        print("          学习结束！")
        print("=" * 50)
        print(f"本次学习：认识 {session_known_count} 个单词，不认识 {session_unknown_count} 个单词")
        
        # 记录学习历史
        end_time = datetime.datetime.now()
        duration = (end_time - session_start_time).total_seconds() / 60
        self.data["study_history"].append({
            "date": end_time.strftime("%Y-%m-%d %H:%M:%S"),
            "known_count": session_known_count,
            "unknown_count": session_unknown_count,
            "duration": round(duration, 1)
        })
        self.save_data()
        
        input("\n按Enter键返回主菜单...")
    
    def update_word_review_info(self, word, known):
        # 根据记忆情况设置下次复习时间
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
    
    def manage_words(self):
        while True:
            self.clear_screen()
            print("=" * 50)
            print("          单词管理")
            print("=" * 50)
            print("1. 添加单词")
            print("2. 查看单词列表")
            print("3. 编辑单词")
            print("4. 删除单词")
            print("5. 返回主菜单")
            print("=" * 50)
            
            choice = input("请输入选择 (1-5): ").strip()
            
            if choice == '1':
                self.add_word()
            elif choice == '2':
                self.view_words()
            elif choice == '3':
                self.edit_word()
            elif choice == '4':
                self.delete_word()
            elif choice == '5':
                break
            else:
                print("无效的选择，请重新输入")
                input("按Enter键继续...")
    
    def add_word(self):
        self.clear_screen()
        print("=" * 50)
        print("          添加单词")
        print("=" * 50)
        
        word = input("请输入单词: ").strip()
        if not word:
            print("错误: 单词不能为空！")
            input("按Enter键继续...")
            return
        
        # 检查单词是否已存在
        for word_info in self.data["vocabulary"]:
            if word_info["word"].lower() == word.lower():
                print("错误: 该单词已存在！")
                input("按Enter键继续...")
                return
        
        pos = input("请输入词性 (可选): ").strip()
        definition = input("请输入释义: ").strip()
        if not definition:
            print("错误: 释义不能为空！")
            input("按Enter键继续...")
            return
        
        example = input("请输入例句 (可选): ").strip()
        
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
        
        print(f"\n成功: 单词 '{word}' 已添加！")
        input("按Enter键继续...")
    
    def view_words(self):
        self.clear_screen()
        print("=" * 80)
        print("          单词列表")
        print("=" * 80)
        
        if not self.data["vocabulary"]:
            print("\n暂无单词！")
            input("\n按Enter键继续...")
            return
        
        # 分页显示
        page_size = 5
        total_pages = (len(self.data["vocabulary"]) + page_size - 1) // page_size
        current_page = 1
        
        while True:
            self.clear_screen()
            print("=" * 80)
            print(f"          单词列表 (第 {current_page}/{total_pages} 页)")
            print("=" * 80)
            
            # 计算当前页的单词范围
            start_idx = (current_page - 1) * page_size
            end_idx = min(start_idx + page_size, len(self.data["vocabulary"]))
            
            # 显示当前页的单词
            for i, word_info in enumerate(self.data["vocabulary"][start_idx:end_idx], start=start_idx+1):
                print(f"{i}. {word_info['word']}")
                if "part_of_speech" in word_info:
                    print(f"   词性: {word_info['part_of_speech']}")
                print(f"   释义: {word_info['definition']}")
                if "example" in word_info:
                    print(f"   例句: {word_info['example']}")
                print()
            
            print("=" * 80)
            print("导航: (p) 上一页  (n) 下一页  (q) 返回")
            print("=" * 80)
            
            choice = input("请输入选择: ").lower().strip()
            
            if choice == 'p' and current_page > 1:
                current_page -= 1
            elif choice == 'n' and current_page < total_pages:
                current_page += 1
            elif choice == 'q':
                break
    
    def edit_word(self):
        self.clear_screen()
        print("=" * 50)
        print("          编辑单词")
        print("=" * 50)
        
        if not self.data["vocabulary"]:
            print("\n暂无单词！")
            input("按Enter键继续...")
            return
        
        # 显示单词列表供选择
        for i, word_info in enumerate(self.data["vocabulary"], start=1):
            print(f"{i}. {word_info['word']}")
        
        try:
            choice = int(input("\n请输入要编辑的单词编号: ").strip())
            if choice < 1 or choice > len(self.data["vocabulary"]):
                raise ValueError
        except ValueError:
            print("错误: 无效的编号！")
            input("按Enter键继续...")
            return
        
        # 获取要编辑的单词
        word_info = self.data["vocabulary"][choice - 1]
        original_word = word_info["word"]
        
        self.clear_screen()
        print("=" * 50)
        print(f"          编辑单词: {original_word}")
        print("=" * 50)
        
        # 显示当前信息，允许用户修改
        new_word = input(f"单词 [{original_word}]: ").strip() or original_word
        new_pos = input(f"词性 [{word_info.get('part_of_speech', '')}]: ").strip()
        new_definition = input(f"释义 [{word_info['definition']}]: ").strip() or word_info['definition']
        new_example = input(f"例句 [{word_info.get('example', '')}]: ").strip()
        
        # 验证输入
        if not new_word or not new_definition:
            print("错误: 单词和释义不能为空！")
            input("按Enter键继续...")
            return
        
        # 检查单词是否与其他单词重复
        if new_word.lower() != original_word.lower():
            for w in self.data["vocabulary"]:
                if w["word"].lower() == new_word.lower():
                    print("错误: 该单词已存在！")
                    input("按Enter键继续...")
                    return
        
        # 更新单词
        word_info["word"] = new_word
        word_info["definition"] = new_definition
        
        if new_pos:
            word_info["part_of_speech"] = new_pos
        elif "part_of_speech" in word_info:
            del word_info["part_of_speech"]
            
        if new_example:
            word_info["example"] = new_example
        elif "example" in word_info:
            del word_info["example"]
        
        self.save_data()
        
        print(f"\n成功: 单词已更新！")
        input("按Enter键继续...")
    
    def delete_word(self):
        self.clear_screen()
        print("=" * 50)
        print("          删除单词")
        print("=" * 50)
        
        if not self.data["vocabulary"]:
            print("\n暂无单词！")
            input("按Enter键继续...")
            return
        
        # 显示单词列表供选择
        for i, word_info in enumerate(self.data["vocabulary"], start=1):
            print(f"{i}. {word_info['word']}")
        
        try:
            choice = int(input("\n请输入要删除的单词编号: ").strip())
            if choice < 1 or choice > len(self.data["vocabulary"]):
                raise ValueError
        except ValueError:
            print("错误: 无效的编号！")
            input("按Enter键继续...")
            return
        
        # 获取要删除的单词
        word_info = self.data["vocabulary"][choice - 1]
        word = word_info["word"]
        
        # 确认删除
        confirm = input(f"\n确定要删除单词 '{word}' 吗？(y/n): ").lower().strip()
        
        if confirm == 'y':
            # 删除单词
            self.data["vocabulary"].pop(choice - 1)
            self.save_data()
            
            print(f"\n成功: 单词 '{word}' 已删除！")
        
        input("按Enter键继续...")
    
    def view_history(self):
        self.clear_screen()
        print("=" * 80)
        print("          学习记录")
        print("=" * 80)
        
        if not self.data["study_history"]:
            print("\n暂无学习记录！")
            input("\n按Enter键返回主菜单...")
            return
        
        # 分页显示
        page_size = 5
        total_pages = (len(self.data["study_history"]) + page_size - 1) // page_size
        current_page = 1
        
        while True:
            self.clear_screen()
            print("=" * 80)
            print(f"          学习记录 (第 {current_page}/{total_pages} 页)")
            print("=" * 80)
            
            # 计算当前页的记录范围
            start_idx = len(self.data["study_history"]) - (current_page - 1) * page_size - page_size
            if start_idx < 0:
                start_idx = 0
            end_idx = len(self.data["study_history"]) - (current_page - 1) * page_size
            
            # 显示当前页的记录（倒序）
            for history in reversed(self.data["study_history"][start_idx:end_idx]):
                print(f"日期: {history['date']}")
                print(f"学习成果: 认识 {history['known_count']} 个，不认识 {history['unknown_count']} 个")
                print(f"学习时长: {history['duration']} 分钟")
                print("-" * 50)
            
            print("=" * 80)
            print("导航: (p) 上一页  (n) 下一页  (q) 返回")
            print("=" * 80)
            
            choice = input("请输入选择: ").lower().strip()
            
            if choice == 'p' and current_page > 1:
                current_page -= 1
            elif choice == 'n' and current_page < total_pages:
                current_page += 1
            elif choice == 'q':
                break
    
    def query_word(self):
        self.clear_screen()
        print("=" * 50)
        print("          单词查询")
        print("=" * 50)
        
        while True:
            word = input("请输入要查询的单词 (输入'q'返回主菜单): ").strip().lower()
            
            if word == 'q':
                break
            
            if not word or not re.match(r'^[a-zA-Z]+$', word):
                print("错误: 请输入有效的英文单词！")
                continue
            
            # 先检查单词是否已存在于单词本中
            existing_word = None
            for w in self.data["vocabulary"]:
                if w["word"].lower() == word:
                    existing_word = w
                    break
            
            if existing_word:
                # 单词已存在，显示其信息
                self.clear_screen()
                print("=" * 50)
                print(f"单词: {existing_word['word']}")
                if "part_of_speech" in existing_word:
                    print(f"词性: {existing_word['part_of_speech']}")
                print(f"释义: {existing_word['definition']}")
                if "example" in existing_word:
                    print(f"例句: {existing_word['example']}")
                print("=" * 50)
                print("该单词已存在于单词本中")
            else:
                # 单词不存在，调用翻译API获取翻译
                try:
                    # 使用百度翻译API的免费接口
                    url = f"https://fanyi.baidu.com/sug"
                    params = {
                        "kw": word
                    }
                    headers = {
                        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36"
                    }
                    response = requests.get(url, params=params, headers=headers, timeout=5)
                    result = response.json()
                    
                    self.clear_screen()
                    print("=" * 50)
                    print(f"单词: {word}")
                    
                    # 解析翻译结果
                    if "data" in result and result["data"]:
                        definitions = []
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
                        
                        # 显示翻译结果
                        print("释义:")
                        for i, definition in enumerate(definitions[:3], 1):  # 只显示前3个释义
                            print(f"  {i}. {definition}")
                        
                        # 询问是否添加到单词本
                        add_to_dict = input("\n是否将该单词添加到单词本？(y/n): ").lower().strip()
                        if add_to_dict == 'y':
                            # 获取用户确认的释义
                            while True:
                                try:
                                    def_choice = int(input("请选择要保存的释义序号 (1-3): ").strip())
                                    if 1 <= def_choice <= len(definitions[:3]):
                                        selected_def = definitions[def_choice - 1]
                                        # 提取词性和释义
                                        if '.' in selected_def:
                                            pos, def_text = selected_def.split('.', 1)
                                            pos = pos.strip()
                                            def_text = def_text.strip()
                                        else:
                                            pos = ""
                                            def_text = selected_def.strip()
                                        
                                        # 添加到单词本
                                        word_data = {
                                            "word": word,
                                            "definition": def_text
                                        }
                                        if pos:
                                            word_data["part_of_speech"] = pos
                                        
                                        self.data["vocabulary"].append(word_data)
                                        self.save_data()
                                        print(f"\n成功: 单词 '{word}' 已添加到单词本！")
                                        break
                                    else:
                                        print("错误: 请输入有效的序号！")
                                except ValueError:
                                    print("错误: 请输入有效的数字！")
                    else:
                        print("未找到该单词的翻译结果。")
                except Exception as e:
                    print(f"查询失败: {str(e)}")
                    print("可能是网络问题或API限制，请稍后再试。")
            
            input("\n按Enter键继续...")
            self.clear_screen()
            print("=" * 50)
            print("          单词查询")
            print("=" * 50)
    
    def run(self):
        while True:
            self.display_menu()
            choice = input("请输入选择 (1-5): ").strip()
            
            if choice == '1':
                self.start_study()
            elif choice == '2':
                self.manage_words()
            elif choice == '3':
                self.view_history()
            elif choice == '4':
                self.query_word()
            elif choice == '5':
                print("\n感谢使用单词记忆助手！再见！")
                break
            else:
                print("无效的选择，请重新输入")
                input("按Enter键继续...")

if __name__ == "__main__":
    app = VocabularyCLI()
    app.run()