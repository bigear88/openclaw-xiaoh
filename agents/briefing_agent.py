"""
晨晚報 Agent
生成每日晨報、晚報摘要
"""

from .base_agent import BaseAgent
from datetime import datetime


class BriefingAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("BriefingAgent")
    
    async def process(self, message: str) -> str:
        """處理晨晚報請求"""
        try:
            message_lower = message.lower().strip()
            
            # 晨報
            if any(keyword in message_lower for keyword in ["晨報", "morning", "早報"]):
                return self._generate_morning_briefing()
            
            # 晚報
            elif any(keyword in message_lower for keyword in ["晚報", "evening", "evening briefing"]):
                return self._generate_evening_briefing()
            
            # 今日摘要
            elif any(keyword in message_lower for keyword in ["今日", "today", "摘要"]):
                return self._generate_daily_summary()
            
            # 新聞
            elif any(keyword in message_lower for keyword in ["新聞", "news"]):
                return self._get_news_info()
            
            # 預設說明
            else:
                return self._get_briefing_help()
        
        except Exception as e:
            self.log(f"處理晨晚報請求時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    def _generate_morning_briefing(self) -> str:
        """生成晨報"""
        now = datetime.now()
        date_str = now.strftime("%Y年%m月%d日")
        weekday = self._get_weekday(now.weekday())
        
        return (f"🌅 **晨報 - {date_str} ({weekday})**\n\n"
               "**☀️ 早安！今日重點：**\n\n"
               "📅 **今日行程**\n"
               "• ⚠️ 需要查看行事曆取得具體行程\n"
               "• 建議檢查 Google Calendar 或其他行程 App\n\n"
               "🌤️ **天氣預報**\n"
               "• ⚠️ 需要設定天氣 API 才能提供即時資訊\n"
               "• 建議查看天氣 App 或詢問天氣工具\n\n"
               "📰 **重要新聞**\n"
               f"{self._get_latest_news_sync()}\n\n"
               "💰 **投資市場**\n"
               "• 台股、美股開盤前重要資訊\n"
               "• 主要股指期貨走勢\n"
               "• ⚠️ 需要金融 API 設定\n\n"
               "✅ **今日建議**\n"
               "• 🧘 從 5 分鐘晨間冥想開始\n"
               "• 💧 記得喝足夠的水\n"
               "• 📋 檢視並優先處理重要任務\n"
               "• 🌱 保持正向心態\n\n"
               "祝你有美好的一天！✨")
    
    def _generate_evening_briefing(self) -> str:
        """生成晚報"""
        now = datetime.now()
        date_str = now.strftime("%Y年%m月%d日")
        weekday = self._get_weekday(now.weekday())
        
        return (f"🌙 **晚報 - {date_str} ({weekday})**\n\n"
               "**🌆 晚安！今日回顧：**\n\n"
               "📈 **市場收盤**\n"
               "• 台股加權指數變化\n"
               "• 美股主要指數表現\n"
               "• 匯率波動情況\n"
               "• ⚠️ 需要金融 API 設定\n\n"
               "📰 **今日要聞**\n"
               f"{self._get_evening_news_sync()}\n\n"
               "📊 **個人統計**\n"
               "• 今日支出記錄總覽\n"
               "• 學習或工作進度\n"
               "• 健康指標追蹤\n"
               "• ⚠️ 需要連接個人數據\n\n"
               "🔮 **明日預告**\n"
               "• 📅 明日重要行程\n"
               "• 🌤️ 明日天氣預報\n"
               "• 📊 市場開盤重點\n"
               "• ⚠️ 需要行事曆存取\n\n"
               "💤 **睡前提醒**\n"
               "• 😴 建議 10:30 PM 前上床\n"
               "• 📱 關閉電子設備\n"
               "• 🧘 進行睡前放鬆\n"
               "• 💭 感謝今日收穫\n\n"
               "晚安，做個好夢！😴✨")
    
    def _generate_daily_summary(self) -> str:
        """生成今日摘要"""
        now = datetime.now()
        date_str = now.strftime("%Y年%m月%d日")
        weekday = self._get_weekday(now.weekday())
        
        return (f"📋 **今日摘要 - {date_str} ({weekday})**\n\n"
               "**📊 數據總覽**\n\n"
               "💰 **財務狀況**\n"
               "• 今日收入：需連接記帳系統\n"
               "• 今日支出：需連接記帳系統\n"
               "• 本月累計：需連接記帳系統\n\n"
               "⏰ **時間運用**\n"
               "• 工作/學習時間：需時間追蹤\n"
               "• 休息娛樂時間：需時間追蹤\n"
               "• 運動時間：需健康 App 連接\n\n"
               "💪 **健康指標**\n"
               "• 步數：需健康 App 連接\n"
               "• 睡眠時間：需睡眠追蹤\n"
               "• 水分攝取：需手動記錄\n\n"
               "📚 **學習進度**\n"
               "• 閱讀時間：需手動記錄\n"
               "• 學習課程：需進度追蹤\n"
               "• 技能練習：需手動記錄\n\n"
               "🎯 **目標進度**\n"
               "• 短期目標達成率\n"
               "• 習慣養成進度\n"
               "• 待辦事項完成率\n\n"
               "⚠️ **系統提醒**\n"
               "大部分數據需要連接相應的 API 或手動輸入才能提供準確資訊")
    
    def _get_news_info(self) -> str:
        """新聞相關資訊"""
        return ("📰 **新聞資訊服務**\n\n"
               "**⚠️ 當前限制：**\n"
               "• 需要設定新聞 API 金鑰\n"
               "• 網路搜尋功能需要 Brave API\n\n"
               "**推薦新聞來源：**\n\n"
               "🇹🇼 **台灣新聞**\n"
               "• 中央社 (CNA)\n"
               "• 自由時報\n"
               "• 聯合新聞網\n"
               "• ETtoday 新聞雲\n\n"
               "🌍 **國際新聞**\n"
               "• BBC News\n"
               "• CNN\n"
               "• Reuters\n"
               "• Associated Press\n\n"
               "💼 **財經新聞**\n"
               "• 工商時報\n"
               "• 經濟日報\n"
               "• Bloomberg\n"
               "• CNBC\n\n"
               "🔧 **科技新聞**\n"
               "• TechCrunch\n"
               "• The Verge\n"
               "• Ars Technica\n"
               "• iThome\n\n"
               "💡 **建議：**\n"
               "• 設定 RSS 閱讀器\n"
               "• 關注可靠媒體\n"
               "• 交叉比對消息來源\n"
               "• 避免假新聞陷阱")
    
    def _get_briefing_help(self) -> str:
        """晨晚報說明"""
        return ("📊 **晨晚報服務**\n\n"
               "我可以為你提供：\n\n"
               "🌅 **晨報功能**\n"
               "• 每日重點摘要\n"
               "• 天氣預報\n"
               "• 行程提醒\n"
               "• 市場開盤前資訊\n"
               "• 今日建議事項\n\n"
               "🌙 **晚報功能**\n"
               "• 今日新聞回顧\n"
               "• 市場收盤總結\n"
               "• 個人數據統計\n"
               "• 明日預告\n"
               "• 睡前提醒\n\n"
               "📋 **摘要功能**\n"
               "• 財務狀況總覽\n"
               "• 時間運用分析\n"
               "• 健康指標追蹤\n"
               "• 學習進度檢視\n"
               "• 目標達成率\n\n"
               "💡 **使用方式：**\n"
               "• 輸入「晨報」取得今日開始摘要\n"
               "• 輸入「晚報」取得今日結束總結\n"
               "• 輸入「今日摘要」取得完整統計\n\n"
               "⚠️ **功能完整性：**\n"
               "目前大部分功能需要連接外部 API：\n"
               "• 新聞 API (NewsAPI)\n"
               "• 天氣 API (OpenWeatherMap)\n"
               "• 金融 API (Alpha Vantage)\n"
               "• 行事曆 API (Google Calendar)\n\n"
               "設定這些 API 後，報告內容將更加豐富準確！")
    
    def _get_weekday(self, weekday_num: int) -> str:
        """取得中文星期名稱"""
        weekdays = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
        return weekdays[weekday_num]
    
    def _get_latest_news_sync(self) -> str:
        """取得最新新聞（同步版本，用於晨報）"""
        return ("• ✨ OpenManus 瀏覽器搜尋功能已整合\n"
               "• 💡 使用 'web_search_agent' 工具可搜尋即時新聞\n"
               "• 🔍 支援台灣、國際、財經、科技新聞搜尋\n"
               "• 📱 建議查看主要新聞 App 獲取最新資訊")
    
    def _get_evening_news_sync(self) -> str:
        """取得晚間新聞（同步版本）"""
        return ("• ✨ OpenManus 瀏覽器搜尋功能已整合\n"
               "• 💡 可透過網路搜尋取得各類即時新聞\n"
               "• 🌍 支援台灣、國際、財經多分類搜尋\n"
               "• 📺 建議查看晚間新聞或新聞 App")
    
    async def get_news_headlines(self, category: str = "台灣") -> str:
        """取得新聞標題（異步方法，供外部調用）"""
        try:
            from .web_search_agent import WebSearchAgent
            search_agent = WebSearchAgent()
            
            news_results = await search_agent.search_news_headlines(category)
            
            if news_results:
                news_summary = f"📰 **{category}新聞headlines:**\n\n"
                for i, news in enumerate(news_results[:5], 1):
                    news_summary += f"{i}. {news['title']}\n"
                    news_summary += f"   📅 {news['time']} | 📰 {news['source']}\n\n"
                news_summary += "🔍 由 OpenManus 瀏覽器技術提供"
                return news_summary
            else:
                return f"❌ 暫時無法取得 {category} 新聞"
                
        except Exception as e:
            self.log(f"取得新聞headlines時發生錯誤: {e}", "ERROR")
            return f"❌ 新聞服務暫時不可用：{e}"