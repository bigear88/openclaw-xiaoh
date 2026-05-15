"""
學習助手 Agent
學習計畫、知識問答、學習進度追蹤
"""

from .base_agent import BaseAgent


class LearningAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("LearningAgent")
    
    async def process(self, message: str) -> str:
        """處理學習相關請求"""
        try:
            message_lower = message.lower().strip()
            
            # 英文學習
            if any(keyword in message_lower for keyword in ["英文", "english", "複習英文"]):
                return self._get_english_learning()
            
            # 程式學習
            if any(keyword in message_lower for keyword in ["程式", "programming", "coding", "python"]):
                return self._get_programming_learning()
            
            # 學習計畫
            if any(keyword in message_lower for keyword in ["計畫", "plan", "schedule"]):
                return self._get_learning_plan()
            
            # 記憶技巧
            if any(keyword in message_lower for keyword in ["記憶", "背書", "記住"]):
                return self._get_memory_techniques()
            
            # 考試準備
            if any(keyword in message_lower for keyword in ["考試", "exam", "測驗"]):
                return self._get_exam_preparation()
            
            # 預設學習指南
            return self._get_general_learning_guide()
        
        except Exception as e:
            self.log(f"處理學習請求時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    def _get_english_learning(self) -> str:
        """英文學習指導"""
        return ("📚 **英文學習指南**\n\n"
               "**評估目前水平：**\n"
               "• 🎯 設定明確目標（多益、雅思、生活對話）\n"
               "• 📝 測試現有程度\n"
               "• 🔍 找出弱點領域\n\n"
               "**四大技能提升：**\n\n"
               "🗣️ **口說練習**\n"
               "• 每天 15 分鐘自言自語\n"
               "• 錄音檢討發音\n"
               "• 參加語言交換\n"
               "• 模仿影片對話\n\n"
               "👂 **聽力訓練**\n"
               "• 英文 Podcast（由慢到快）\n"
               "• Netflix 英文字幕\n"
               "• BBC Learning English\n"
               "• TED Talks\n\n"
               "📖 **閱讀理解**\n"
               "• 從簡單新聞開始\n"
               "• 每天 10 個新單字\n"
               "• 英文小說（初階）\n"
               "• 線上文章\n\n"
               "✍️ **寫作練習**\n"
               "• 每日英文日記\n"
               "• 社群媒體英文發文\n"
               "• 商業 Email 練習\n"
               "• 文法檢查工具\n\n"
               "**學習資源推薦：**\n"
               "• App：Duolingo, Anki\n"
               "• 網站：Cambridge Dictionary\n"
               "• YouTube：阿滴英文、VoiceTube")
    
    def _get_programming_learning(self) -> str:
        """程式學習指導"""
        return ("💻 **程式學習路線圖**\n\n"
               "**新手入門建議：**\n"
               "• 🐍 選擇 Python 作為第一語言\n"
               "• 📚 學習基本語法和邏輯\n"
               "• 💡 多動手實作專案\n"
               "• 👥 加入程式社群\n\n"
               "**學習步驟：**\n\n"
               "**Phase 1: 基礎語法（2-4 週）**\n"
               "• 變數、資料型態\n"
               "• 迴圈、條件判斷\n"
               "• 函數、類別\n"
               "• 錯誤處理\n\n"
               "**Phase 2: 實際應用（1-2 月）**\n"
               "• 檔案操作\n"
               "• 網路爬蟲\n"
               "• 資料處理\n"
               "• 小專案實作\n\n"
               "**Phase 3: 進階主題**\n"
               "• Web 開發（Flask/Django）\n"
               "• 資料科學（Pandas/NumPy）\n"
               "• 機器學習（Scikit-learn）\n"
               "• 雲端部署\n\n"
               "**學習資源：**\n"
               "• 📖 書籍：Python Crash Course\n"
               "• 🎥 線上課程：Codecademy, Coursera\n"
               "• 🔧 練習平台：HackerRank, LeetCode\n"
               "• 💻 開發工具：VS Code, PyCharm\n\n"
               "**實作專案建議：**\n"
               "• 計算機程式\n"
               "• 爬蟲收集資料\n"
               "• 個人網站\n"
               "• 自動化腳本")
    
    def _get_learning_plan(self) -> str:
        """學習計畫制定"""
        return ("📅 **高效學習計畫制定**\n\n"
               "**SMART 目標設定：**\n"
               "• 🎯 **Specific（具體）：** 明確學習內容\n"
               "• 📏 **Measurable（可測量）：** 設定可量化指標\n"
               "• 🎪 **Achievable（可達成）：** 符合能力範圍\n"
               "• 🔗 **Relevant（相關性）：** 與目標相關\n"
               "• ⏰ **Time-bound（時限）：** 設定完成期限\n\n"
               "**時間管理技巧：**\n\n"
               "🍅 **番茄工作法**\n"
               "• 25 分鐘專注學習\n"
               "• 5 分鐘休息\n"
               "• 4 個番茄後長休息\n\n"
               "📋 **每日計畫結構**\n"
               "• 🌅 早晨複習（30 分鐘）\n"
               "• 🏫 主要學習時段（1-2 小時）\n"
               "• 🌙 晚間總結（15 分鐘）\n\n"
               "**學習方法：**\n"
               "• 🔄 主動回想（不看筆記回憶）\n"
               "• 🕰️ 間隔重複（隔天、週、月複習）\n"
               "• 🧠 費曼技巧（教別人）\n"
               "• 🗺️ 心智圖整理\n\n"
               "**進度追蹤：**\n"
               "• 📊 每週學習時數統計\n"
               "• ✅ 完成率檢核\n"
               "• 📈 定期評估調整\n"
               "• 🏆 里程碑慶祝")
    
    def _get_memory_techniques(self) -> str:
        """記憶技巧"""
        return ("🧠 **高效記憶技巧**\n\n"
               "**基本記憶原理：**\n"
               "• 🔗 **關聯記憶：** 連結已知知識\n"
               "• 🖼️ **視覺化：** 轉換成圖像\n"
               "• 📖 **故事法：** 編成有趣故事\n"
               "• 🔄 **重複練習：** 多次複習鞏固\n\n"
               "**實用記憶法：**\n\n"
               "🏰 **記憶宮殿法**\n"
               "• 選擇熟悉場所\n"
               "• 規劃行走路線\n"
               "• 在各點放置記憶內容\n"
               "• 走過路線回憶內容\n\n"
               "🔤 **首字母縮寫**\n"
               "• ROYGBIV（彩虹七色）\n"
               "• 自創有意義縮寫\n\n"
               "🎵 **韻律記憶**\n"
               "• 配上旋律或節拍\n"
               "• 朗朗上口的口訣\n\n"
               "**學習最佳時機：**\n"
               "• 🌅 早晨：新知識學習\n"
               "• 🌆 晚間：複習鞏固\n"
               "• 😴 睡前：重要內容最後複習\n\n"
               "**複習時間表：**\n"
               "• 1 小時後\n"
               "• 1 天後\n"
               "• 3 天後\n"
               "• 1 週後\n"
               "• 1 月後")
    
    def _get_exam_preparation(self) -> str:
        """考試準備策略"""
        return ("📝 **考試準備完全指南**\n\n"
               "**考前 4-6 週：規劃階段**\n"
               "• 📋 分析考試範圍和題型\n"
               "• 📅 制定讀書計畫\n"
               "• 📚 收集教材和資源\n"
               "• 🎯 設定階段性目標\n\n"
               "**考前 2-3 週：密集複習**\n"
               "• 📖 完整複習所有重點\n"
               "• 📝 整理重點筆記\n"
               "• 🔍 練習歷屆試題\n"
               "• 🕰️ 模擬考試時間\n\n"
               "**考前 1 週：最後衝刺**\n"
               "• 🎯 專注弱點補強\n"
               "• 📋 複習重點整理\n"
               "• 😌 保持輕鬆心態\n"
               "• 😴 確保充足睡眠\n\n"
               "**考試當天：**\n"
               "• 🍳 營養早餐\n"
               "• ⏰ 提早到場\n"
               "• 📖 最後快速瀏覽\n"
               "• 🧘 放鬆深呼吸\n\n"
               "**答題策略：**\n"
               "• 📊 先瀏覽全卷分配時間\n"
               "• 🎯 先答會的題目\n"
               "• ⏰ 控制每題作答時間\n"
               "• ✅ 檢查答案正確性\n\n"
               "**心理調適：**\n"
               "• 🎯 專注過程不只結果\n"
               "• 💪 相信準備充分\n"
               "• 😌 適度緊張是正常的\n"
               "• 🔄 錯誤是學習機會")
    
    def _get_general_learning_guide(self) -> str:
        """一般學習指導"""
        return ("🎓 **學習助手功能總覽**\n\n"
               "我可以協助你：\n\n"
               "📚 **語言學習**\n"
               "• 英文學習規劃\n"
               "• 單字記憶技巧\n"
               "• 口說聽力練習\n\n"
               "💻 **程式學習**\n"
               "• Python 入門指導\n"
               "• 專案實作建議\n"
               "• 學習資源推薦\n\n"
               "📅 **學習規劃**\n"
               "• 目標設定方法\n"
               "• 時間管理技巧\n"
               "• 進度追蹤系統\n\n"
               "🧠 **記憶技巧**\n"
               "• 記憶宮殿法\n"
               "• 間隔重複\n"
               "• 視覺化記憶\n\n"
               "📝 **考試準備**\n"
               "• 複習計畫制定\n"
               "• 答題策略\n"
               "• 心理調適\n\n"
               "💡 **使用方式：**\n"
               "直接告訴我你想學習的主題，如：\n"
               "• 「我想學 Python」\n"
               "• 「如何準備英文考試」\n"
               "• 「記憶技巧」\n"
               "• 「制定學習計畫」")