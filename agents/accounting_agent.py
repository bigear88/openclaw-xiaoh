"""
記帳 Agent
記錄收支、查詢帳目、生成報表
"""

from .base_agent import BaseAgent
import os
import json
from datetime import datetime, date
from typing import Dict, List


class AccountingAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("AccountingAgent")
        self.accounting_dir = "accounting"
        self.categories = {
            "expense": {
                "餐飲": ["早餐", "午餐", "晚餐", "點心", "飲料", "宵夜"],
                "交通": ["捷運", "公車", "計程車", "油錢", "停車費", "高鐵", "機票"],
                "購物": ["生活用品", "衣物", "電子產品", "書籍"],
                "娛樂": ["電影", "遊戲", "旅遊", "運動", "KTV"],
                "醫療": ["看診", "藥品", "健檢"],
                "教育": ["課程", "學費", "補習"],
                "居住": ["房租", "水電", "網路", "維修"],
                "其他": ["雜項支出"]
            },
            "income": {
                "薪資": ["正職薪水", "年終獎金"],
                "兼職": ["打工", "接案", "臨時工"],
                "投資": ["股票", "基金", "利息"],
                "其他收入": ["禮金", "獎金", "補助"]
            }
        }
        self._ensure_accounting_dir()
    
    def _ensure_accounting_dir(self):
        """確保記帳目錄存在"""
        if not os.path.exists(self.accounting_dir):
            os.makedirs(self.accounting_dir)
    
    async def process(self, message: str) -> str:
        """處理記帳相關指令"""
        try:
            message = message.strip()
            
            # 記錄支出
            if message.startswith("記錄支出") or "支出" in message:
                return await self._record_expense(message)
            
            # 記錄收入
            elif message.startswith("記錄收入") or "收入" in message:
                return await self._record_income(message)
            
            # 查詢今日帳目
            elif any(keyword in message for keyword in ["今日帳目", "今天", "今日"]):
                return await self._get_today_summary()
            
            # 查詢本月統計
            elif any(keyword in message for keyword in ["本月統計", "月度", "本月"]):
                return await self._get_monthly_summary()
            
            # 支出分析
            elif any(keyword in message for keyword in ["支出分析", "分析", "統計"]):
                return await self._get_expense_analysis()
            
            # 查詢分類
            elif any(keyword in message for keyword in ["分類", "類別"]):
                return self._get_categories_info()
            
            # 預設說明
            else:
                return self._get_help_info()
        
        except Exception as e:
            self.log(f"處理記帳指令時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    async def _record_expense(self, message: str) -> str:
        """記錄支出"""
        try:
            # 解析格式：記錄支出：項目名稱 金額
            parts = message.replace("記錄支出", "").replace("：", "").replace(":", "").strip().split()
            
            if len(parts) < 2:
                return "❌ 格式錯誤！請使用：記錄支出：項目名稱 金額\n例如：記錄支出：午餐便當 80"
            
            # 提取金額（最後一個數字）
            amount_str = parts[-1].replace("元", "")
            try:
                amount = float(amount_str)
            except ValueError:
                return "❌ 金額格式錯誤！請輸入數字"
            
            # 提取項目名稱
            item_name = " ".join(parts[:-1])
            
            # 自動分類
            category = self._auto_categorize_expense(item_name)
            
            # 記錄到今日檔案
            today = date.today().strftime("%Y-%m-%d")
            self._add_transaction(today, "支出", item_name, category, amount)
            
            return f"✅ 已記錄支出：{item_name} {amount}元 ({category})"
        
        except Exception as e:
            return f"❌ 記錄支出時發生錯誤：{e}"
    
    async def _record_income(self, message: str) -> str:
        """記錄收入"""
        try:
            # 解析格式：記錄收入：項目名稱 金額
            parts = message.replace("記錄收入", "").replace("：", "").replace(":", "").strip().split()
            
            if len(parts) < 2:
                return "❌ 格式錯誤！請使用：記錄收入：項目名稱 金額\n例如：記錄收入：薪水 50000"
            
            # 提取金額
            amount_str = parts[-1].replace("元", "")
            try:
                amount = float(amount_str)
            except ValueError:
                return "❌ 金額格式錯誤！請輸入數字"
            
            # 提取項目名稱
            item_name = " ".join(parts[:-1])
            
            # 自動分類
            category = self._auto_categorize_income(item_name)
            
            # 記錄到今日檔案
            today = date.today().strftime("%Y-%m-%d")
            self._add_transaction(today, "收入", item_name, category, amount)
            
            return f"✅ 已記錄收入：{item_name} {amount}元 ({category})"
        
        except Exception as e:
            return f"❌ 記錄收入時發生錯誤：{e}"
    
    def _auto_categorize_expense(self, item_name: str) -> str:
        """自動分類支出"""
        item_lower = item_name.lower()
        
        for category, keywords in self.categories["expense"].items():
            if any(keyword in item_name for keyword in keywords):
                return category
            
        # 根據關鍵字判斷
        if any(word in item_lower for word in ["餐", "飯", "麵", "便當", "蛋餅"]):
            return "餐飲"
        elif any(word in item_lower for word in ["車", "票", "油", "停車"]):
            return "交通"
        elif any(word in item_lower for word in ["衣", "鞋", "包"]):
            return "購物"
        else:
            return "其他"
    
    def _auto_categorize_income(self, item_name: str) -> str:
        """自動分類收入"""
        item_lower = item_name.lower()
        
        for category, keywords in self.categories["income"].items():
            if any(keyword in item_name for keyword in keywords):
                return category
        
        # 根據關鍵字判斷
        if any(word in item_lower for word in ["薪", "工資", "月薪"]):
            return "薪資"
        elif any(word in item_lower for word in ["股", "基金", "利息"]):
            return "投資"
        else:
            return "其他收入"
    
    def _add_transaction(self, date_str: str, type_: str, item: str, category: str, amount: float):
        """添加交易記錄到檔案"""
        file_path = os.path.join(self.accounting_dir, f"{date_str}.md")
        
        # 讀取現有內容或建立新檔案
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            content = f"# 記帳本 - {date_str}\n\n## 支出記錄\n\n| 時間 | 項目 | 分類 | 金額 | 備註 |\n|------|------|------|------|------|\n\n## 收入記錄\n\n| 時間 | 項目 | 分類 | 金額 | 備註 |\n|------|------|------|------|------|\n\n## 統計\n- **總收入：** 0 元\n- **總支出：** 0 元\n- **淨收入：** 0 元\n"
        
        # 添加新記錄
        now = datetime.now().strftime("%H:%M")
        new_line = f"| {now} | {item} | {category} | {amount} | |\n"
        
        if type_ == "支出":
            # 在支出記錄表格末尾添加
            insert_pos = content.find("## 收入記錄")
            content = content[:insert_pos] + new_line + "\n" + content[insert_pos:]
        else:
            # 在收入記錄表格末尾添加
            insert_pos = content.find("## 統計")
            content = content[:insert_pos] + new_line + "\n" + content[insert_pos:]
        
        # 更新統計
        content = self._update_daily_summary(content)
        
        # 寫回檔案
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _update_daily_summary(self, content: str) -> str:
        """更新日統計"""
        # 簡化版：重新計算統計數字
        lines = content.split('\n')
        total_income = 0
        total_expense = 0
        
        in_expense_table = False
        in_income_table = False
        
        for line in lines:
            if "## 支出記錄" in line:
                in_expense_table = True
                in_income_table = False
                continue
            elif "## 收入記錄" in line:
                in_expense_table = False
                in_income_table = True
                continue
            elif "## 統計" in line:
                break
            
            if (in_expense_table or in_income_table) and line.startswith("|") and "時間" not in line and "---" not in line and line.count("|") >= 4:
                try:
                    parts = [p.strip() for p in line.split("|")]
                    if len(parts) >= 5:
                        amount = float(parts[4])
                        if in_expense_table:
                            total_expense += amount
                        else:
                            total_income += amount
                except (ValueError, IndexError):
                    continue
        
        # 替換統計部分
        net_income = total_income - total_expense
        new_stats = f"## 統計\n- **總收入：** {total_income} 元\n- **總支出：** {total_expense} 元\n- **淨收入：** {net_income} 元\n"
        
        # 找到統計部分並替換
        stats_start = content.find("## 統計")
        if stats_start != -1:
            content = content[:stats_start] + new_stats
        
        return content
    
    async def _get_today_summary(self) -> str:
        """取得今日帳目摘要"""
        today = date.today().strftime("%Y-%m-%d")
        file_path = os.path.join(self.accounting_dir, f"{today}.md")
        
        if not os.path.exists(file_path):
            return f"📊 **今日帳目 ({today})**\n\n尚無記錄"
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return f"📊 **今日帳目 ({today})**\n\n{content}"
    
    async def _get_monthly_summary(self) -> str:
        """取得本月統計"""
        today = date.today()
        month_str = today.strftime("%Y-%m")
        
        # 尋找本月所有檔案
        month_files = []
        if os.path.exists(self.accounting_dir):
            for file in os.listdir(self.accounting_dir):
                if file.startswith(month_str) and file.endswith(".md"):
                    month_files.append(file)
        
        if not month_files:
            return f"📈 **本月統計 ({month_str})**\n\n尚無記錄"
        
        # 統計本月數據
        total_income = 0
        total_expense = 0
        category_expenses = {}
        
        for file in month_files:
            file_path = os.path.join(self.accounting_dir, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                lines = content.split('\n')
                in_expense_table = False
                
                for line in lines:
                    if "## 支出記錄" in line:
                        in_expense_table = True
                        continue
                    elif "## 收入記錄" in line:
                        in_expense_table = False
                        continue
                    elif "## 統計" in line:
                        # 從統計區域提取總計
                        break
                    
                    if in_expense_table and line.startswith("|") and "時間" not in line and "---" not in line:
                        try:
                            parts = [p.strip() for p in line.split("|")]
                            if len(parts) >= 5:
                                category = parts[3]
                                amount = float(parts[4])
                                total_expense += amount
                                category_expenses[category] = category_expenses.get(category, 0) + amount
                        except (ValueError, IndexError):
                            continue
                
            except Exception as e:
                self.log(f"讀取檔案 {file} 時發生錯誤: {e}", "ERROR")
        
        # 格式化輸出
        result = f"📈 **本月統計 ({month_str})**\n\n"
        result += f"💰 **總收入：** {total_income} 元\n"
        result += f"💸 **總支出：** {total_expense} 元\n"
        result += f"💵 **淨收入：** {total_income - total_expense} 元\n\n"
        
        if category_expenses:
            result += "📊 **支出分類：**\n"
            for category, amount in sorted(category_expenses.items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / total_expense * 100) if total_expense > 0 else 0
                result += f"• {category}：{amount} 元 ({percentage:.1f}%)\n"
        
        return result
    
    async def _get_expense_analysis(self) -> str:
        """取得支出分析"""
        # 這裡可以實作更詳細的分析
        return await self._get_monthly_summary()
    
    def _get_categories_info(self) -> str:
        """取得分類資訊"""
        result = "📂 **支出分類設定**\n\n"
        
        for category, keywords in self.categories["expense"].items():
            result += f"• **{category}：** {', '.join(keywords[:3])}{'...' if len(keywords) > 3 else ''}\n"
        
        result += "\n💰 **收入分類設定**\n\n"
        
        for category, keywords in self.categories["income"].items():
            result += f"• **{category}：** {', '.join(keywords)}\n"
        
        return result
    
    def _get_help_info(self) -> str:
        """取得說明資訊"""
        return ("💰 **記帳系統使用說明**\n\n"
               "📝 **記錄指令：**\n"
               "• `記錄支出：項目名稱 金額` - 記錄支出\n"
               "• `記錄收入：項目名稱 金額` - 記錄收入\n\n"
               "📊 **查詢指令：**\n"
               "• `今日帳目` - 查看當天收支\n"
               "• `本月統計` - 查看月度統計\n"
               "• `支出分析` - 分析支出分布\n"
               "• `分類` - 查看分類設定\n\n"
               "💡 **使用範例：**\n"
               "• 記錄支出：早餐蛋餅 55元\n"
               "• 記錄收入：薪水 50000元\n"
               "• 今日帳目\n"
               "• 本月統計\n\n"
               "系統會自動分類你的收支項目！")