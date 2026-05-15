"""
聖經靈修 Agent
經文查詢、靈修分享、禱告指引
"""

from .base_agent import BaseAgent
import random


class BibleAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("BibleAgent")
        
        # 常用經文
        self.popular_verses = {
            "約翰福音 3:16": "神愛世人，甚至將他的獨生子賜給他們，叫一切信他的，不致滅亡，反得永生。",
            "腓立比書 4:13": "我靠著那加給我力量的，凡事都能做。",
            "詩篇 23:1": "耶和華是我的牧者，我必不致缺乏。",
            "羅馬書 8:28": "我們曉得萬事都互相效力，叫愛神的人得益處，就是按他旨意被召的人。",
            "以弗所書 2:8": "你們得救是本乎恩，也因著信；這並不是出於自己，乃是神所賜的。",
            "腓立比書 4:6-7": "應當一無掛慮，只要凡事藉著禱告、祈求，和感謝，將你們所要的告訴神。神所賜、出人意外的平安必在基督耶穌裡保守你們的心懷意念。",
            "箴言 3:5-6": "你要專心仰賴耶和華，不可倚靠自己的聰明，在你一切所行的事上都要認定他，他必指引你的路。",
            "馬太福音 11:28": "凡勞苦擔重擔的人可以到我這裡來，我就使你們得安息。",
            "詩篇 46:10": "你們要休息，要知道我是神！我必在外邦中被尊崇，在遍地上也被尊崇。",
            "以賽亞書 40:31": "但那等候耶和華的必重新得力。他們必如鷹展翅上騰；他們奔跑卻不困倦，行走卻不疲乏。"
        }
        
        # 每日靈修主題
        self.devotion_themes = [
            "神的愛與恩典",
            "信心與盼望",
            "禱告的力量",
            "感恩的心",
            "寬恕與和解",
            "服事與奉獻",
            "智慧與引導",
            "平安與喜樂",
            "忍耐與堅持",
            "聖靈的果子"
        ]
    
    async def process(self, message: str) -> str:
        """處理聖經靈修請求"""
        try:
            message_lower = message.lower().strip()
            
            # 經文查詢
            if any(keyword in message_lower for keyword in ["經文", "聖經", "查經", "經節"]):
                return self._search_verse(message)
            
            # 靈修
            if any(keyword in message_lower for keyword in ["靈修", "devotion", "今日靈修"]):
                return self._daily_devotion()
            
            # 禱告
            if any(keyword in message_lower for keyword in ["禱告", "prayer", "祈禱"]):
                return self._prayer_guide()
            
            # 鼓勵經文
            if any(keyword in message_lower for keyword in ["鼓勵", "安慰", "困難", "挫折"]):
                return self._encouraging_verse()
            
            # 感謝讚美
            if any(keyword in message_lower for keyword in ["感謝", "讚美", "感恩"]):
                return self._thanksgiving_verses()
            
            # 智慧指引
            if any(keyword in message_lower for keyword in ["智慧", "指引", "決定", "選擇"]):
                return self._wisdom_verses()
            
            # 預設聖經指南
            return self._bible_guide()
        
        except Exception as e:
            self.log(f"處理聖經靈修請求時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    def _search_verse(self, message: str) -> str:
        """查詢經文"""
        # 簡單的經文查詢
        message_clean = message.replace("經文", "").replace("查詢", "").strip()
        
        # 檢查是否提到特定經卷
        if any(book in message for book in ["約翰", "腓立比", "詩篇", "羅馬", "馬太"]):
            for verse_ref, verse_text in self.popular_verses.items():
                if any(word in verse_ref for word in message_clean.split()):
                    return f"📖 **{verse_ref}**\n\n「{verse_text}」\n\n✨ 願這段經文帶給你安慰和力量！"
        
        # 如果沒有找到特定經文，返回推薦經文
        verse_ref, verse_text = random.choice(list(self.popular_verses.items()))
        return (f"📖 **推薦經文 - {verse_ref}**\n\n"
               f"「{verse_text}」\n\n"
               "✨ 這是一段美好的經文，希望對你有幫助！\n\n"
               "💡 **如何查詢特定經文：**\n"
               "• 輸入經卷名稱（如：約翰福音、詩篇）\n"
               "• 輸入關鍵字（如：愛、平安、智慧）\n"
               "• 說出你的需要（如：鼓勵、安慰）")
    
    def _daily_devotion(self) -> str:
        """每日靈修"""
        from datetime import datetime
        
        today = datetime.now()
        date_str = today.strftime("%Y年%m月%d日")
        
        # 隨機選擇今日主題和經文
        theme = random.choice(self.devotion_themes)
        verse_ref, verse_text = random.choice(list(self.popular_verses.items()))
        
        devotions = {
            "神的愛與恩典": (
                "神的愛是無條件的，祂的恩典夠我們用。無論我們犯了什麼錯、面對什麼困難，神的愛永不改變。"
                "今天讓我們思想神在我們生命中的恩典，感謝祂的供應和保護。",
                "默想：神如何在我生命中顯現祂的愛？我如何回應神的恩典？"
            ),
            "信心與盼望": (
                "信心不是沒有疑惑，而是在疑惑中仍然相信神。盼望不是逃避現實，而是相信神有美好的計畫。"
                "當我們面對不確定的未來時，讓我們將眼光轉向那位永不改變的神。",
                "默想：我的信心建立在什麼基礎上？我的盼望來自何處？"
            ),
            "禱告的力量": (
                "禱告不是說服神照我們的意思行，而是讓我們的心與神的心對齊。"
                "透過禱告，我們經歷神的同在，得到智慧和力量面對生活的挑戰。",
                "默想：我的禱告生活如何？我是否真實地與神交流？"
            ),
            "感恩的心": (
                "感恩不是因為一切都順利，而是在任何環境中都能看見神的恩典。"
                "當我們學會感恩，我們的心就不再被焦慮和抱怨佔據，而是被喜樂和平安充滿。",
                "默想：今天我可以為什麼事感謝神？如何培養感恩的習慣？"
            ),
            "寬恕與和解": (
                "寬恕不是說傷害不重要，而是選擇不讓傷害繼續控制我們。"
                "當我們寬恕別人時，我們自己也得到自由。神先寬恕了我們，我們也要學習寬恕。",
                "默想：有什麼人事物我需要學習寬恕？神的寬恕如何改變我？"
            )
        }
        
        if theme in devotions:
            reflection, question = devotions[theme]
        else:
            reflection = f"今天讓我們思想「{theme}」這個主題，看看神如何在我們生命中工作。"
            question = f"默想：關於「{theme}」，神要對我說什麼？"
        
        return (f"🙏 **每日靈修 - {date_str}**\n\n"
               f"**📖 今日經文 - {verse_ref}**\n\n"
               f"「{verse_text}」\n\n"
               f"**💭 今日主題：{theme}**\n\n"
               f"{reflection}\n\n"
               f"**🤔 反思問題：**\n"
               f"{question}\n\n"
               "**📝 禱告回應：**\n"
               "親愛的天父，感謝您透過您的話語對我說話。"
               "求您幫助我將今天所學的真理應用在生活中，"
               "讓我的生命更像基督。奉主耶穌的名禱告，阿們。\n\n"
               "✨ 願主的話成為你今日腳前的燈，路上的光！")
    
    def _prayer_guide(self) -> str:
        """禱告指引"""
        return ("🙏 **禱告指引**\n\n"
               "**🕊️ 什麼是禱告？**\n"
               "禱告是與神對話，不只是向神要東西，更是與祂建立關係。"
               "神渴望聽到我們的聲音，無論是感謝、讚美、認罪，或是祈求。\n\n"
               "**📋 ACTS 禱告模式：**\n\n"
               "**A - Adoration（敬拜讚美）**\n"
               "• 讚美神的屬性（慈愛、聖潔、全能）\n"
               "• 為神的作為感謝（創造、救贖、看顧）\n"
               "• 例：「天父，您是創造天地的主，您是愛..」\n\n"
               "**C - Confession（認罪悔改）**\n"
               "• 承認我們的過錯和軟弱\n"
               "• 祈求神的寬恕和潔淨\n"
               "• 例：「主啊，我承認我今天..求您赦免」\n\n"
               "**T - Thanksgiving（感恩）**\n"
               "• 為神的恩典和祝福感謝\n"
               "• 為日常生活中的美好事物感恩\n"
               "• 例：「感謝神賜給我健康、家庭、工作..」\n\n"
               "**S - Supplication（祈求）**\n"
               "• 為自己的需要禱告\n"
               "• 為他人代禱\n"
               "• 為世界和社會禱告\n"
               "• 例：「求神幫助我..為我的朋友禱告..」\n\n"
               "**💡 禱告提醒：**\n"
               "• 🕰️ 沒有時間限制，長短都可以\n"
               "• 🗣️ 可以出聲或默禱\n"
               "• 📍 任何地點都可以禱告\n"
               "• ❤️ 最重要的是真誠的心\n\n"
               "**📖 禱告經文：**\n"
               "「應當一無掛慮，只要凡事藉著禱告、祈求，和感謝，"
               "將你們所要的告訴神。」- 腓立比書 4:6")
    
    def _encouraging_verse(self) -> str:
        """鼓勵經文"""
        encouraging_verses = {
            "約書亞記 1:9": "我豈沒有吩咐你嗎？你當剛強壯膽！不要懼怕，也不要驚惶；因為你無論往哪裡去，耶和華─你的神必與你同在。",
            "以賽亞書 41:10": "你不要害怕，因為我與你同在；不要驚惶，因為我是你的神。我必堅固你，我必幫助你；我必用我公義的右手扶持你。",
            "詩篇 55:22": "你要把你的重擔卸給耶和華，他必撫養你；他永不叫義人動搖。",
            "哥林多後書 12:9": "他對我說：我的恩典夠你用的，因為我的能力是在人的軟弱上顯得完全。",
            "羅馬書 8:31": "既是這樣，還有什麼說的呢？神若幫助我們，誰能敵擋我們呢？"
        }
        
        verse_ref, verse_text = random.choice(list(encouraging_verses.items()))
        
        return (f"💪 **鼓勵的話語**\n\n"
               f"📖 **{verse_ref}**\n\n"
               f"「{verse_text}」\n\n"
               "🌟 **親愛的朋友：**\n"
               "無論你現在面對什麼困難或挑戰，請記住你並不孤單。"
               "神知道你的處境，祂關心你的需要。\n\n"
               "💝 **神的應許：**\n"
               "• 神永遠與你同在\n"
               "• 神的恩典夠你用\n"
               "• 神會為你開出路\n"
               "• 神會給你力量和智慧\n\n"
               "🙏 **為你禱告：**\n"
               "願神的平安充滿你的心，願祂的力量扶持你，"
               "願你在困難中經歷神的恩典和愛。\n\n"
               "✨ 加油！神愛你，我也為你禱告！")
    
    def _thanksgiving_verses(self) -> str:
        """感謝讚美經文"""
        thanksgiving_verses = {
            "詩篇 100:4-5": "當感謝進入他的門；當讚美進入他的院。當感謝他，稱頌他的名！因為耶和華本為善。他的慈愛存到永遠；他的信實直到萬代。",
            "帖撒羅尼迦前書 5:18": "凡事謝恩；因為這是神在基督耶穌裡向你們所定的旨意。",
            "詩篇 136:1": "你們要稱謝耶和華，因他本為善；他的慈愛永遠長存。",
            "以弗所書 5:20": "凡事要奉我們主耶穌基督的名常常感謝父神。",
            "歌羅西書 3:17": "無論做什麼，或說話或行事，都要奉主耶穌的名，藉著他感謝父神。"
        }
        
        verse_ref, verse_text = random.choice(list(thanksgiving_verses.items()))
        
        return (f"🙏 **感謝讚美**\n\n"
               f"📖 **{verse_ref}**\n\n"
               f"「{verse_text}」\n\n"
               "💖 **值得感謝的事：**\n"
               "• 🌅 每一天的生命氣息\n"
               "• ❤️ 家人朋友的愛與陪伴\n"
               "• 🏠 有地方遮風避雨\n"
               "• 🍞 日用的飲食供應\n"
               "• 🌈 神在困難中的恩典\n"
               "• ✝️ 耶穌基督的救恩\n\n"
               "🎵 **讚美的話語：**\n"
               "「天父，我感謝您...\n"
               "因為您是良善的神\n"
               "您的慈愛永遠長存\n"
               "您的信實直到萬代\n"
               "感謝您在我生命中的每一個恩典」\n\n"
               "✨ 今天你最想為什麼事感謝神呢？\n"
               "帶著感恩的心，生活會變得更美好！")
    
    def _wisdom_verses(self) -> str:
        """智慧指引經文"""
        wisdom_verses = {
            "箴言 3:5-6": "你要專心仰賴耶和華，不可倚靠自己的聰明，在你一切所行的事上都要認定他，他必指引你的路。",
            "雅各書 1:5": "你們中間若有缺少智慧的，應當求那厚賜與眾人、也不斥責人的神，主就必賜給他。",
            "詩篇 32:8": "我要教導你，指示你當行的路；我要定睛在你身上勸戒你。",
            "箴言 27:1": "不要為明日自誇，因為一日要生何事，你尚且不能知道。",
            "傳道書 3:1": "凡事都有定期，天下萬務都有定時。"
        }
        
        verse_ref, verse_text = random.choice(list(wisdom_verses.items()))
        
        return (f"🧭 **智慧指引**\n\n"
               f"📖 **{verse_ref}**\n\n"
               f"「{verse_text}」\n\n"
               "🤔 **面對人生選擇時：**\n"
               "• 🙏 先禱告尋求神的心意\n"
               "• 📖 查考聖經相關教導\n"
               "• 👥 尋求敬虔長輩的建議\n"
               "• ⏰ 不急躁，等候神的時間\n"
               "• ❤️ 考慮對他人的影響\n\n"
               "🔍 **辨別神的旨意：**\n"
               "• 是否符合聖經真理？\n"
               "• 是否帶來內心平安？\n"
               "• 是否榮耀神的名？\n"
               "• 是否造就人，建立愛？\n\n"
               "💡 **記住：**\n"
               "神的智慧高過人的智慧，\n"
               "神的道路高過人的道路。\n"
               "當我們謙卑尋求時，\n"
               "祂必指引我們當行的路。\n\n"
               "🙏 **禱告：**\n"
               "「主啊，求您賜給我智慧，\n"
               "讓我明白您的心意，\n"
               "行走在您所喜悅的道路上。」")
    
    def _bible_guide(self) -> str:
        """聖經指南"""
        return ("📖 **聖經靈修指南**\n\n"
               "歡迎來到聖經靈修時光！我可以協助你：\n\n"
               "📜 **經文查詢**\n"
               "• 搜尋特定經卷或主題\n"
               "• 推薦相關經文\n"
               "• 經文背景解釋\n\n"
               "🙏 **靈修指導**\n"
               "• 每日靈修內容\n"
               "• 主題式默想\n"
               "• 生活應用建議\n\n"
               "🕊️ **禱告指引**\n"
               "• 禱告方法教導\n"
               "• 代禱事項提醒\n"
               "• 禱告經文分享\n\n"
               "💪 **生活應用**\n"
               "• 困難中的安慰\n"
               "• 決定時的智慧\n"
               "• 感恩讚美的心\n\n"
               "💡 **使用方式：**\n"
               "• 「靈修」- 取得今日靈修\n"
               "• 「禱告指引」- 學習禱告\n"
               "• 「鼓勵」- 獲得安慰經文\n"
               "• 「智慧」- 尋求生活指導\n"
               "• 「感謝」- 感恩讚美經文\n"
               "• 「約翰福音」- 查詢特定經卷\n\n"
               "🌟 **今日推薦經文：**\n"
               f"{random.choice(list(self.popular_verses.items()))[1]}\n\n"
               "願神的話語成為你生命的力量和引導！✨")