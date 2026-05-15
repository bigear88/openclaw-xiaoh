"""
健康管理 Agent
健康諮詢、用藥提醒、運動建議
"""

from .base_agent import BaseAgent


class HealthAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("HealthAgent")
    
    async def process(self, message: str) -> str:
        """處理健康相關諮詢"""
        try:
            message_lower = message.lower().strip()
            
            # 睡眠相關
            if any(keyword in message_lower for keyword in ["睡眠", "失眠", "睡不著", "睡覺"]):
                return self._get_sleep_advice()
            
            # 運動相關
            if any(keyword in message_lower for keyword in ["運動", "健身", "減肥", "瘦身"]):
                return self._get_exercise_advice()
            
            # 飲食相關
            if any(keyword in message_lower for keyword in ["飲食", "營養", "吃什麼", "飲食"]):
                return self._get_nutrition_advice()
            
            # 壓力相關
            if any(keyword in message_lower for keyword in ["壓力", "焦慮", "緊張", "放鬆"]):
                return self._get_stress_management()
            
            # 症狀相關
            if any(keyword in message_lower for keyword in ["頭痛", "感冒", "咳嗽", "發燒"]):
                return self._get_symptom_advice()
            
            # 健康檢查
            if any(keyword in message_lower for keyword in ["健康檢查", "體檢", "檢查"]):
                return self._get_health_checkup_info()
            
            # 預設健康建議
            return self._get_general_health_advice()
        
        except Exception as e:
            self.log(f"處理健康諮詢時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    def _get_sleep_advice(self) -> str:
        """睡眠建議"""
        return ("😴 **睡眠品質改善建議**\n\n"
               "**建立睡眠規律：**\n"
               "• 🕘 固定就寢和起床時間\n"
               "• 📱 睡前 1 小時避免藍光\n"
               "• 🛏️ 保持臥室涼爽、黑暗、安靜\n"
               "• ☕ 下午 3 點後避免咖啡因\n\n"
               "**睡前放鬆技巧：**\n"
               "• 🧘 深呼吸或冥想\n"
               "• 📖 閱讀輕鬆書籍\n"
               "• 🛀 溫水澡或泡腳\n"
               "• 🎵 輕柔音樂或白噪音\n\n"
               "**理想睡眠時間：**\n"
               "• 成人：7-9 小時\n"
               "• 青少年：8-10 小時\n\n"
               "⚠️ **重要：** 持續失眠超過 2 週請諮詢醫師")
    
    def _get_exercise_advice(self) -> str:
        """運動建議"""
        return ("🏃 **運動健身建議**\n\n"
               "**每週運動目標：**\n"
               "• 💪 中等強度運動 150 分鐘\n"
               "• 🏋️ 肌力訓練 2-3 次\n"
               "• 🤸 柔軟度訓練每天 10 分鐘\n\n"
               "**新手入門：**\n"
               "• 🚶 從快走 30 分鐘開始\n"
               "• 🏃 逐漸增加到慢跑\n"
               "• 🧘 瑜珈或伸展運動\n"
               "• 🏊 游泳（低衝擊運動）\n\n"
               "**運動安全：**\n"
               "• 🔥 運動前充分暖身\n"
               "• 💧 運動中適時補水\n"
               "• 😴 運動後充分休息\n"
               "• 🩺 有慢性疾病請先諮詢醫師\n\n"
               "**減重原則：**\n"
               "• 消耗熱量 > 攝取熱量\n"
               "• 每週減重 0.5-1 公斤為宜")
    
    def _get_nutrition_advice(self) -> str:
        """營養建議"""
        return ("🥗 **均衡營養建議**\n\n"
               "**每日飲食搭配：**\n"
               "• 🍚 全穀類 3-6 份\n"
               "• 🥬 蔬菜 3-5 份\n"
               "• 🍎 水果 2-4 份\n"
               "• 🥩 蛋白質 3-8 份\n"
               "• 🥛 乳製品 1-2 份\n\n"
               "**健康飲食原則：**\n"
               "• 🌈 食物多樣化\n"
               "• 💧 每天 2000ml 水分\n"
               "• 🧂 減少鹽分攝取\n"
               "• 🍯 少糖、少油炸\n\n"
               "**特殊族群：**\n"
               "• 👶 孕婦：增加葉酸、鐵質\n"
               "• 👴 銀髮族：補充鈣質、維生素 D\n"
               "• 🏃 運動者：增加蛋白質攝取\n\n"
               "⚠️ **提醒：** 有特殊疾病請諮詢營養師")
    
    def _get_stress_management(self) -> str:
        """壓力管理"""
        return ("😌 **壓力管理技巧**\n\n"
               "**立即紓壓方法：**\n"
               "• 🌬️ 腹式深呼吸（4-7-8 法則）\n"
               "• 🧘 5 分鐘冥想\n"
               "• 🚶 出去走走\n"
               "• 🎵 聽喜歡的音樂\n\n"
               "**長期壓力管理：**\n"
               "• ⏰ 合理安排時間\n"
               "• 🎯 設定實際可達成目標\n"
               "• 👥 保持社交聯繫\n"
               "• 😴 充足睡眠\n"
               "• 🏃 規律運動\n\n"
               "**放鬆技巧：**\n"
               "• 漸進式肌肉放鬆\n"
               "• 正念練習\n"
               "• 瑜珈或太極\n"
               "• 園藝或手工藝\n\n"
               "⚠️ **警示：** 持續焦慮、憂鬱請尋求專業協助")
    
    def _get_symptom_advice(self) -> str:
        """症狀處理建議"""
        return ("🩺 **常見症狀處理**\n\n"
               "**感冒症狀：**\n"
               "• 💧 多喝溫水\n"
               "• 😴 充分休息\n"
               "• 🍯 蜂蜜檸檬水\n"
               "• 🌡️ 監測體溫\n\n"
               "**頭痛緩解：**\n"
               "• 💧 確保水分充足\n"
               "• 🌙 確保充足睡眠\n"
               "• 🧊 冰敷或熱敷\n"
               "• 😌 避免壓力源\n\n"
               "**⚠️ 立即就醫警示：**\n"
               "• 🌡️ 發燒超過 38.5°C\n"
               "• 🤢 持續嘔吐\n"
               "• 💔 胸痛或呼吸困難\n"
               "• 😵 意識模糊\n"
               "• 🩸 異常出血\n\n"
               "**重要提醒：**\n"
               "• 症狀持續或惡化請就醫\n"
               "• 不要自行停藥\n"
               "• 我的建議不能取代醫師診斷")
    
    def _get_health_checkup_info(self) -> str:
        """健康檢查資訊"""
        return ("📋 **健康檢查建議**\n\n"
               "**基本檢查頻率：**\n"
               "• 👶 20-39 歲：2-3 年一次\n"
               "• 👨 40-64 歲：1-2 年一次\n"
               "• 👴 65 歲以上：每年一次\n\n"
               "**必要檢查項目：**\n"
               "• 🩸 血液檢查（血糖、血脂、肝腎功能）\n"
               "• 💓 心電圖、血壓\n"
               "• 🫁 胸部 X 光\n"
               "• 👀 視力、聽力檢查\n\n"
               "**特殊族群加做：**\n"
               "• 👩 女性：乳房攝影、子宮頸抹片\n"
               "• 👨 男性：攝護腺檢查\n"
               "• 🚬 吸菸者：肺部 CT\n"
               "• 👨‍👩‍👧‍👦 家族史：相關基因檢測\n\n"
               "**健檢後追蹤：**\n"
               "• 異常數值要回診\n"
               "• 保持健檢報告記錄\n"
               "• 根據結果調整生活習慣")
    
    def _get_general_health_advice(self) -> str:
        """一般健康建議"""
        return ("🌟 **健康生活指南**\n\n"
               "我可以提供以下健康建議：\n\n"
               "💤 **睡眠管理**\n"
               "• 改善睡眠品質\n"
               "• 處理失眠問題\n\n"
               "🏃 **運動健身**\n"
               "• 運動計劃建議\n"
               "• 減重瘦身指導\n\n"
               "🥗 **營養飲食**\n"
               "• 均衡飲食搭配\n"
               "• 特殊族群營養\n\n"
               "😌 **壓力管理**\n"
               "• 紓壓技巧\n"
               "• 心理健康\n\n"
               "🩺 **症狀處理**\n"
               "• 常見疾病建議\n"
               "• 就醫時機判斷\n\n"
               "⚠️ **重要聲明**\n"
               "以上建議僅供參考，不能替代專業醫療診斷。\n"
               "有健康疑慮請諮詢醫師或專業醫療人員。")