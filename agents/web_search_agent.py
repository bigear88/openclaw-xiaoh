"""
網路搜尋 Agent
使用 OpenManus 瀏覽器自動化技術替代 Brave Search API
透過 Google 搜尋和網頁解析提供搜尋結果
"""

from .base_agent import BaseAgent
import asyncio
import re
import json
from typing import List, Dict, Any
import urllib.parse


class WebSearchAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("WebSearchAgent")
        self.search_engines = {
            "google": "https://www.google.com/search?q={}",
            "bing": "https://www.bing.com/search?q={}",
            "duckduckgo": "https://duckduckgo.com/?q={}"
        }
    
    async def process(self, message: str) -> str:
        """處理搜尋請求"""
        try:
            message = message.strip()
            
            # 解析搜尋指令
            if message.startswith("搜尋") or message.startswith("search"):
                query = message.replace("搜尋", "").replace("search", "").strip()
                return await self._web_search(query)
            
            # 新聞搜尋
            elif message.startswith("新聞") or "news" in message.lower():
                query = message.replace("新聞", "").strip() + " 新聞"
                return await self._news_search(query)
            
            # 股價搜尋
            elif any(keyword in message for keyword in ["股價", "stock", "台積電", "2330"]):
                return await self._stock_search(message)
            
            # 天氣搜尋
            elif any(keyword in message for keyword in ["天氣", "weather", "溫度"]):
                return await self._weather_search(message)
            
            # 一般網頁搜尋
            else:
                return await self._web_search(message)
                
        except Exception as e:
            self.log(f"處理搜尋請求時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    async def _web_search(self, query: str, max_results: int = 5) -> str:
        """執行網頁搜尋"""
        try:
            from mcp_servers.browser.browser_manager import browser_manager
            
            # URL 編碼搜尋查詢
            encoded_query = urllib.parse.quote_plus(query)
            search_url = self.search_engines["google"].format(encoded_query)
            
            # 使用瀏覽器搜尋
            await browser_manager.navigate(search_url, wait_until="networkidle")
            
            # 等待搜尋結果載入
            await asyncio.sleep(2)
            
            # 取得搜尋結果
            results = await browser_manager.evaluate("""
                () => {
                    const results = [];
                    const searchResults = document.querySelectorAll('div[data-ved] h3');
                    
                    for (let i = 0; i < Math.min(5, searchResults.length); i++) {
                        const titleElement = searchResults[i];
                        const linkElement = titleElement.closest('a');
                        const snippetElement = titleElement.closest('[data-ved]').querySelector('span[data-ved]');
                        
                        if (titleElement && linkElement) {
                            results.push({
                                title: titleElement.textContent.trim(),
                                url: linkElement.href,
                                snippet: snippetElement ? snippetElement.textContent.trim() : ''
                            });
                        }
                    }
                    return results;
                }
            """)
            
            if not results:
                return f"❌ 搜尋「{query}」沒有找到結果，可能是頁面載入問題"
            
            # 格式化結果
            formatted_results = f"🔍 **搜尋結果：{query}**\n\n"
            
            for i, result in enumerate(results[:max_results], 1):
                title = result.get('title', '無標題')
                url = result.get('url', '')
                snippet = result.get('snippet', '無摘要')[:150] + ('...' if len(result.get('snippet', '')) > 150 else '')
                
                formatted_results += f"**{i}. {title}**\n"
                formatted_results += f"🔗 {url}\n"
                if snippet:
                    formatted_results += f"📄 {snippet}\n"
                formatted_results += "\n"
            
            formatted_results += "✨ 搜尋結果由 OpenManus 瀏覽器自動化技術提供"
            return formatted_results
            
        except ImportError:
            return "❌ 瀏覽器模組未安裝或不可用"
        except Exception as e:
            return f"❌ 搜尋過程發生錯誤：{e}"
    
    async def _news_search(self, query: str) -> str:
        """新聞搜尋"""
        try:
            from mcp_servers.browser.browser_manager import browser_manager
            
            # 使用 Google 新聞搜尋
            encoded_query = urllib.parse.quote_plus(query)
            news_url = f"https://news.google.com/search?q={encoded_query}&hl=zh-TW"
            
            await browser_manager.navigate(news_url, wait_until="networkidle")
            await asyncio.sleep(3)
            
            # 提取新聞結果
            results = await browser_manager.evaluate("""
                () => {
                    const results = [];
                    const articles = document.querySelectorAll('article');
                    
                    for (let i = 0; i < Math.min(5, articles.length); i++) {
                        const article = articles[i];
                        const titleElement = article.querySelector('h3') || article.querySelector('h4');
                        const linkElement = article.querySelector('a[href^="./articles"]');
                        const timeElement = article.querySelector('time');
                        const sourceElement = article.querySelector('[data-n-tid]');
                        
                        if (titleElement) {
                            results.push({
                                title: titleElement.textContent.trim(),
                                source: sourceElement ? sourceElement.textContent.trim() : '未知來源',
                                time: timeElement ? timeElement.textContent.trim() : '時間未知',
                                url: linkElement ? linkElement.href : ''
                            });
                        }
                    }
                    return results;
                }
            """)
            
            if not results:
                return f"📰 新聞搜尋「{query}」暫時無法取得結果"
            
            formatted_results = f"📰 **新聞搜尋：{query}**\n\n"
            
            for i, result in enumerate(results, 1):
                title = result.get('title', '無標題')
                source = result.get('source', '未知來源')
                time = result.get('time', '時間未知')
                
                formatted_results += f"**{i}. {title}**\n"
                formatted_results += f"📅 {time} | 📰 {source}\n\n"
            
            formatted_results += "🔍 新聞搜尋由 Google News 提供"
            return formatted_results
            
        except Exception as e:
            return f"❌ 新聞搜尋發生錯誤：{e}"
    
    async def _stock_search(self, query: str) -> str:
        """股價搜尋"""
        try:
            from mcp_servers.browser.browser_manager import browser_manager
            
            # 判斷是台股還是美股
            if any(code in query for code in ["2330", "台積電", "2317", "2454"]):
                # 台股搜尋
                stock_code = ""
                if "2330" in query or "台積電" in query:
                    stock_code = "2330"
                elif "2317" in query:
                    stock_code = "2317"
                elif "2454" in query:
                    stock_code = "2454"
                
                search_url = f"https://www.google.com/search?q={stock_code}+股價+台股"
            else:
                # 一般股價搜尋
                encoded_query = urllib.parse.quote_plus(f"{query} 股價")
                search_url = f"https://www.google.com/search?q={encoded_query}"
            
            await browser_manager.navigate(search_url, wait_until="networkidle")
            await asyncio.sleep(2)
            
            # 嘗試提取股價資訊
            stock_info = await browser_manager.evaluate("""
                () => {
                    // 嘗試從 Google 股價卡片提取資訊
                    const priceElement = document.querySelector('[data-ved] [jsname="vWLAgc"]') || 
                                       document.querySelector('[class*="price"]') ||
                                       document.querySelector('[data-ved] .g');
                    
                    if (priceElement) {
                        return {
                            found: true,
                            text: priceElement.textContent.substring(0, 300)
                        };
                    }
                    
                    // 如果沒有股價卡片，提取第一個相關結果
                    const firstResult = document.querySelector('div[data-ved] h3');
                    if (firstResult) {
                        const snippet = firstResult.closest('[data-ved]').querySelector('span');
                        return {
                            found: false,
                            title: firstResult.textContent,
                            snippet: snippet ? snippet.textContent.substring(0, 200) : ''
                        };
                    }
                    
                    return { found: false };
                }
            """)
            
            if stock_info.get('found'):
                return f"💰 **股價資訊**\n\n{stock_info['text']}\n\n⚠️ 資料僅供參考，實際交易請以券商資訊為準"
            elif stock_info.get('title'):
                return f"💰 **股價搜尋結果**\n\n**{stock_info['title']}**\n{stock_info.get('snippet', '')}\n\n💡 建議直接到券商 App 查看即時股價"
            else:
                return f"💰 **股價搜尋：{query}**\n\n⚠️ 無法取得即時股價資訊\n\n**建議查詢方式：**\n• 券商 App（富邦、元大、凱基等）\n• Yahoo Finance\n• Google Finance"
            
        except Exception as e:
            return f"❌ 股價搜尋發生錯誤：{e}"
    
    async def _weather_search(self, query: str) -> str:
        """天氣搜尋"""
        try:
            from mcp_servers.browser.browser_manager import browser_manager
            
            # 提取地點資訊
            location = query.replace("天氣", "").replace("weather", "").strip()
            if not location:
                location = "台北"
            
            search_url = f"https://www.google.com/search?q={urllib.parse.quote_plus(f'{location} 天氣')}"
            
            await browser_manager.navigate(search_url, wait_until="networkidle")
            await asyncio.sleep(2)
            
            # 提取天氣資訊
            weather_info = await browser_manager.evaluate("""
                () => {
                    // 尋找 Google 天氣卡片
                    const weatherCard = document.querySelector('[data-ved*="weather"]') || 
                                       document.querySelector('[id*="weather"]') ||
                                       document.querySelector('.g');
                    
                    if (weatherCard) {
                        const tempElement = weatherCard.querySelector('[style*="font-size"]');
                        const conditionElement = weatherCard.querySelector('span[style*="line-height"]');
                        const locationElement = weatherCard.querySelector('[data-ved] div:first-child');
                        
                        return {
                            found: true,
                            location: locationElement ? locationElement.textContent : '',
                            temperature: tempElement ? tempElement.textContent : '',
                            condition: conditionElement ? conditionElement.textContent : '',
                            full_text: weatherCard.textContent.substring(0, 400)
                        };
                    }
                    
                    return { found: false };
                }
            """)
            
            if weather_info.get('found'):
                result = f"🌤️ **天氣資訊**\n\n"
                if weather_info.get('location'):
                    result += f"📍 {weather_info['location']}\n"
                if weather_info.get('temperature'):
                    result += f"🌡️ {weather_info['temperature']}\n"
                if weather_info.get('condition'):
                    result += f"☀️ {weather_info['condition']}\n"
                result += f"\n📊 詳細資訊：\n{weather_info['full_text'][:200]}..."
                return result
            else:
                return f"🌤️ **天氣查詢：{location}**\n\n⚠️ 無法取得天氣資訊\n\n**建議：**\n• 使用天氣 App\n• 查看中央氣象署官網\n• Google 搜尋「{location} 天氣」"
            
        except Exception as e:
            return f"❌ 天氣搜尋發生錯誤：{e}"
    
    async def search_news_headlines(self, category: str = "台灣") -> List[Dict[str, str]]:
        """取得新聞標題列表（用於晨晚報）"""
        try:
            from mcp_servers.browser.browser_manager import browser_manager
            
            # 依分類選擇搜尋關鍵字
            if category == "台灣":
                query = "台灣 今日新聞"
            elif category == "國際":
                query = "國際新聞 今日"
            elif category == "財經":
                query = "財經新聞 股市"
            elif category == "科技":
                query = "科技新聞 今日"
            else:
                query = f"{category} 新聞"
            
            encoded_query = urllib.parse.quote_plus(query)
            news_url = f"https://news.google.com/search?q={encoded_query}&hl=zh-TW"
            
            await browser_manager.navigate(news_url, wait_until="networkidle")
            await asyncio.sleep(3)
            
            results = await browser_manager.evaluate("""
                () => {
                    const results = [];
                    const articles = document.querySelectorAll('article');
                    
                    for (let i = 0; i < Math.min(8, articles.length); i++) {
                        const article = articles[i];
                        const titleElement = article.querySelector('h3') || article.querySelector('h4');
                        const timeElement = article.querySelector('time');
                        const sourceElement = article.querySelector('[data-n-tid]');
                        
                        if (titleElement) {
                            results.push({
                                title: titleElement.textContent.trim(),
                                source: sourceElement ? sourceElement.textContent.trim() : '未知來源',
                                time: timeElement ? timeElement.textContent.trim() : '時間未知'
                            });
                        }
                    }
                    return results;
                }
            """)
            
            return results
            
        except Exception as e:
            self.log(f"取得新聞標題時發生錯誤: {e}", "ERROR")
            return []