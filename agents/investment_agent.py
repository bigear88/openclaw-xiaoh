"""
投資分析 Agent
查詢股價、分析市場、投資建議
"""

from .base_agent import BaseAgent


class InvestmentAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("InvestmentAgent")
        self.popular_stocks = {
            "2330": "台積電",
            "2317": "鴻海",
            "2454": "聯發科",
            "2881": "富邦金",
            "2882": "國泰金",
            "2303": "聯電",
            "2308": "台達電",
            "2412": "中華電",
        }
    
    async def process(self, message: str) -> str:
        """處理投資相關查詢"""
        try:
            message_lower = message.lower().strip()
            
            # 台積電相關
            if any(keyword in message for keyword in ["台積電", "2330", "tsm"]):
                return self._get_tsmc_info()
            
            # 股價查詢
            if any(keyword in message_lower for keyword in ["股價", "stock", "price"]):
                return self._handle_stock_query(message)
            
            # 投資建議
            if any(keyword in message_lower for keyword in ["建議", "推薦", "投資", "買什麼"]):
                return self._get_investment_advice()
            
            # 市場分析
            if any(keyword in message_lower for keyword in ["市場", "分析", "趨勢"]):
                return self._get_market_analysis()
            
            # 預設回應
            return ("我可以協助你：\n\n"
                   "📈 **股價查詢**\n"
                   "• 輸入股票名稱或代號（如：台積電、2330）\n"
                   "• 查詢美股 ADR（如：TSM）\n\n"
                   "💡 **投資建議**\n"
                   "• 詢問「投資建議」獲得一般性建議\n"
                   "• 風險評估和資產配置建議\n\n"
                   "📊 **市場分析**\n"
                   "• 台股、美股市場概況\n"
                   "• 產業趨勢分析\n\n"
                   "⚠️ **風險提醒：** 投資有風險，以上僅供參考，不構成投資建議")
        
        except Exception as e:
            self.log(f"處理投資查詢時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    def _get_tsmc_info(self) -> str:
        """台積電相關資訊"""
        return ("📊 **台積電 (2330 / TSM)**\n\n"
               "**基本資訊：**\n"
               "• 台股代號：2330\n"
               "• 美股 ADR：TSM\n"
               "• 產業：半導體製造\n"
               "• 市場地位：全球晶圓代工龍頭\n\n"
               "**投資重點：**\n"
               "• AI、5G、電動車需求推動\n"
               "• 先進製程技術領先\n"
               "• 地緣政治風險需注意\n\n"
               "⚠️ 實際股價請查看券商 App 或財經網站")
    
    def _handle_stock_query(self, message: str) -> str:
        """處理股價查詢"""
        # 檢查是否提到特定股票
        for code, name in self.popular_stocks.items():
            if code in message or name in message:
                return (f"📈 **{name} ({code})**\n\n"
                       f"⚠️ 抱歉，目前無法提供即時股價\n\n"
                       f"**查詢建議：**\n"
                       f"• 券商 App（富邦、元大、凱基等）\n"
                       f"• Yahoo Finance 搜尋「{code}」\n"
                       f"• Google 搜尋「{name} 股價」\n"
                       f"• 台灣證券交易所官網")
        
        return ("📈 **股價查詢**\n\n"
               "抱歉，目前需要設定 API 金鑰才能提供即時股價\n\n"
               "**熱門股票代號：**\n"
               + "\n".join([f"• {code} - {name}" for code, name in self.popular_stocks.items()]) +
               "\n\n**查詢建議：**\n"
               "• 券商 App 或網站\n"
               "• Yahoo Finance\n"
               "• Google Finance\n"
               "• 台灣證券交易所")
    
    def _get_investment_advice(self) -> str:
        """投資建議"""
        return ("💡 **投資建議原則**\n\n"
               "**基本原則：**\n"
               "• 📊 分散風險，不要把雞蛋放在同個籃子\n"
               "• 💰 只投資你能承受損失的金額\n"
               "• 📚 投資前充分了解標的\n"
               "• ⏰ 長期投資勝過短期投機\n\n"
               "**資產配置建議：**\n"
               "• 🏦 緊急預備金（6個月支出）\n"
               "• 💎 核心持股（大型穩健股）60-80%\n"
               "• 🚀 成長股 10-20%\n"
               "• 🌍 海外市場 10-20%\n\n"
               "⚠️ **重要提醒：** 這些僅為一般性建議，實際投資請諮詢專業理財顧問")
    
    def _get_market_analysis(self) -> str:
        """市場分析"""
        return ("📊 **市場分析重點**\n\n"
               "**台股關鍵指標：**\n"
               "• 台積電（權重 30%+）走勢\n"
               "• 美股那斯達克影響\n"
               "• 新台幣匯率\n"
               "• 外資買超賣超\n\n"
               "**重要事件影響：**\n"
               "• 🏛️ 央行利率決策\n"
               "• 🌏 地緣政治風險\n"
               "• 💻 AI、半導體需求\n"
               "• 📱 蘋果供應鏈動態\n\n"
               "**投資策略：**\n"
               "• 關注基本面強健公司\n"
               "• 定期定額分散風險\n"
               "• 避免追高殺低\n\n"
               "📈 建議定期關注財經新聞和公司財報")