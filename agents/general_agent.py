"""
一般對話 Agent
處理日常問答、閒聊、建議
"""

from .base_agent import BaseAgent
import random


class GeneralAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("GeneralAgent")
        self.responses = {
            "greetings": [
                "你好！有什麼我可以幫你的嗎？",
                "嗨！很高興見到你！",
                "Hello！今天過得如何？",
            ],
            "thanks": [
                "不客氣！很高興能幫到你",
                "沒問題！隨時為你服務",
                "樂意協助！有其他問題嗎？",
            ],
            "default": [
                "這是個有趣的問題！讓我想想...",
                "我理解你的想法，這確實需要考慮",
                "好問題！我覺得可以從幾個角度來看",
            ]
        }
    
    async def process(self, message: str) -> str:
        """處理一般對話訊息"""
        try:
            message_lower = message.lower().strip()
            
            # 問候語
            if any(keyword in message_lower for keyword in ["你好", "hello", "hi", "嗨"]):
                return random.choice(self.responses["greetings"])
            
            # 感謝語
            if any(keyword in message_lower for keyword in ["謝謝", "感謝", "thanks"]):
                return random.choice(self.responses["thanks"])
            
            # 天氣詢問
            if any(keyword in message_lower for keyword in ["天氣", "weather", "溫度"]):
                return "我建議你可以查看天氣 App 或問問天氣相關的工具！目前我無法直接查詢天氣資訊。"
            
            # 時間詢問
            if any(keyword in message_lower for keyword in ["時間", "幾點", "現在"]):
                import datetime
                now = datetime.datetime.now()
                return f"現在是 {now.strftime('%Y年%m月%d日 %H:%M:%S')}"
            
            # 自我介紹
            if any(keyword in message_lower for keyword in ["你是", "介紹", "小虹"]):
                return ("我是小虹，你的智能助手！😊\n\n"
                       "我可以協助你處理各種任務：\n"
                       "• 💬 日常對話和建議\n"
                       "• 📊 記帳和財務管理\n"
                       "• 💰 投資分析和股價查詢\n"
                       "• 🏥 健康管理建議\n"
                       "• 📚 學習計劃和知識問答\n"
                       "• 📰 新聞摘要和晨晚報\n"
                       "• 🙏 聖經靈修和經文查詢\n\n"
                       "有什麼需要幫忙的嗎？")
            
            # 預設回應
            response = random.choice(self.responses["default"])
            return f"{response}\n\n關於「{message}」這個話題，你想了解什麼特定的方面呢？"
            
        except Exception as e:
            self.log(f"處理訊息時發生錯誤: {e}", "ERROR")
            return self.format_error(e)