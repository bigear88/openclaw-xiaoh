"""
模型管理 Agent
管理和切換 Anthropic Claude 模型，提供模型選擇和配置功能
"""

from .base_agent import BaseAgent
import json
import os
import shutil
from typing import Dict, List, Any
from datetime import datetime


class ModelManagerAgent(BaseAgent):
    
    def __init__(self):
        super().__init__("ModelManagerAgent")
        self.models_config_path = "model_config/anthropic_models.json"
        self.openclaw_config_path = "/home/curtis/.openclaw/openclaw.json"
        
    async def process(self, message: str) -> str:
        """處理模型管理請求"""
        try:
            message_lower = message.lower().strip()
            
            # 顯示可用模型
            if any(keyword in message_lower for keyword in ["顯示模型", "列出模型", "available models", "模型列表"]):
                return self._list_available_models()
            
            # 切換模型
            elif message_lower.startswith("切換模型") or message_lower.startswith("change model"):
                model_name = message.replace("切換模型", "").replace("change model", "").strip()
                return await self._change_model(model_name)
            
            # 顯示目前模型
            elif any(keyword in message_lower for keyword in ["目前模型", "current model", "現在模型"]):
                return self._show_current_model()
            
            # 模型建議
            elif any(keyword in message_lower for keyword in ["模型建議", "推薦模型", "model recommendation"]):
                return self._get_model_recommendations()
            
            # 配置文件
            elif any(keyword in message_lower for keyword in ["配置檔案", "profile", "模型配置"]):
                profile_name = self._extract_profile_name(message)
                return await self._apply_profile(profile_name)
            
            # Agent 特定模型
            elif "agent" in message_lower and any(keyword in message_lower for keyword in ["模型", "model"]):
                return self._show_agent_models()
            
            # 模型比較
            elif any(keyword in message_lower for keyword in ["比較", "compare", "差異"]):
                return self._compare_models()
            
            # 模型效能
            elif any(keyword in message_lower for keyword in ["效能", "performance", "性能"]):
                return self._show_model_performance()
            
            # 預設說明
            else:
                return self._get_help_info()
                
        except Exception as e:
            self.log(f"處理模型管理請求時發生錯誤: {e}", "ERROR")
            return self.format_error(e)
    
    def _load_models_config(self) -> Dict[str, Any]:
        """載入模型配置"""
        try:
            with open(self.models_config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            return {"error": "模型配置檔案不存在"}
        except Exception as e:
            return {"error": f"載入模型配置失敗: {e}"}
    
    def _load_openclaw_config(self) -> Dict[str, Any]:
        """載入 OpenClaw 配置"""
        try:
            with open(self.openclaw_config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            return {"error": f"載入 OpenClaw 配置失敗: {e}"}
    
    def _save_openclaw_config(self, config: Dict[str, Any]) -> bool:
        """儲存 OpenClaw 配置"""
        try:
            # 備份原始檔案
            backup_path = f"{self.openclaw_config_path}.bak.{int(datetime.now().timestamp())}"
            shutil.copy2(self.openclaw_config_path, backup_path)
            
            # 儲存新配置
            with open(self.openclaw_config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            self.log(f"儲存 OpenClaw 配置失敗: {e}", "ERROR")
            return False
    
    def _list_available_models(self) -> str:
        """列出可用模型"""
        config = self._load_models_config()
        if "error" in config:
            return f"❌ {config['error']}"
        
        models = config.get("anthropic_models", {})
        current_config = self._load_openclaw_config()
        current_model = current_config.get("agents", {}).get("defaults", {}).get("model", "未知")
        
        result = "🤖 **可用的 Anthropic Claude 模型**\n\n"
        
        for model_key, model_info in models.items():
            is_current = "✅ **目前使用**" if model_info["id"] == current_model else ""
            
            result += f"**{model_info['name']}** {is_current}\n"
            result += f"• **ID:** `{model_info['id']}`\n"
            result += f"• **描述:** {model_info['description']}\n"
            result += f"• **Context Window:** {model_info['context_window']:,} tokens\n"
            result += f"• **Max Output:** {model_info['max_tokens']:,} tokens\n"
            result += f"• **優勢:** {', '.join(model_info['strengths'])}\n"
            result += f"• **適用場景:** {', '.join(model_info['use_cases'])}\n\n"
        
        result += "💡 **使用方式:**\n"
        result += "• `切換模型 claude-3-5-sonnet` - 切換到指定模型\n"
        result += "• `配置檔案 均衡配置` - 套用預設配置\n"
        result += "• `模型建議` - 查看 Agent 專用建議"
        
        return result
    
    async def _change_model(self, model_name: str) -> str:
        """切換模型"""
        if not model_name:
            return "❌ 請指定要切換的模型名稱"
        
        config = self._load_models_config()
        if "error" in config:
            return f"❌ {config['error']}"
        
        models = config.get("anthropic_models", {})
        
        # 尋找模型
        target_model = None
        for model_key, model_info in models.items():
            if (model_name.lower() in model_key.lower() or 
                model_name.lower() in model_info['name'].lower() or
                model_name in model_info['id']):
                target_model = model_info
                break
        
        if not target_model:
            available = list(models.keys())
            return f"❌ 找不到模型 '{model_name}'\n\n可用模型: {', '.join(available)}"
        
        # 更新 OpenClaw 配置
        openclaw_config = self._load_openclaw_config()
        if "error" in openclaw_config:
            return f"❌ {openclaw_config['error']}"
        
        # 更新預設模型
        if "agents" not in openclaw_config:
            openclaw_config["agents"] = {}
        if "defaults" not in openclaw_config["agents"]:
            openclaw_config["agents"]["defaults"] = {}
        
        old_model = openclaw_config["agents"]["defaults"].get("model", "未知")
        openclaw_config["agents"]["defaults"]["model"] = target_model["id"]
        
        # 更新小虹 Agent 模型
        for agent in openclaw_config["agents"].get("list", []):
            if agent.get("id") == "xiaohong":
                agent["model"] = target_model["id"]
        
        # 儲存配置
        if self._save_openclaw_config(openclaw_config):
            return (f"✅ **模型切換成功**\n\n"
                   f"🔄 **從:** `{old_model}`\n"
                   f"🎯 **到:** `{target_model['id']}`\n\n"
                   f"**模型資訊:**\n"
                   f"• **名稱:** {target_model['name']}\n"
                   f"• **描述:** {target_model['description']}\n"
                   f"• **優勢:** {', '.join(target_model['strengths'])}\n\n"
                   f"⚠️ **注意:** 需要重啟 OpenClaw 服務才會生效\n"
                   f"執行: `systemctl restart openclaw` 或重新啟動系統")
        else:
            return "❌ 儲存配置失敗"
    
    def _show_current_model(self) -> str:
        """顯示目前使用的模型"""
        openclaw_config = self._load_openclaw_config()
        if "error" in openclaw_config:
            return f"❌ {openclaw_config['error']}"
        
        current_model = openclaw_config.get("agents", {}).get("defaults", {}).get("model", "未設定")
        xiaohong_model = None
        
        # 檢查小虹 Agent 的模型
        for agent in openclaw_config["agents"].get("list", []):
            if agent.get("id") == "xiaohong":
                xiaohong_model = agent.get("model")
                break
        
        models_config = self._load_models_config()
        model_details = None
        
        if "anthropic_models" in models_config:
            for model_info in models_config["anthropic_models"].values():
                if model_info["id"] == current_model:
                    model_details = model_info
                    break
        
        result = "🤖 **目前模型配置**\n\n"
        result += f"**系統預設模型:** `{current_model}`\n"
        
        if xiaohong_model:
            result += f"**小虹 Agent 模型:** `{xiaohong_model}`\n"
        
        if model_details:
            result += f"\n**模型詳細資訊:**\n"
            result += f"• **名稱:** {model_details['name']}\n"
            result += f"• **描述:** {model_details['description']}\n"
            result += f"• **Context Window:** {model_details['context_window']:,} tokens\n"
            result += f"• **Max Output:** {model_details['max_tokens']:,} tokens\n"
            result += f"• **優勢:** {', '.join(model_details['strengths'])}\n"
            result += f"• **適用場景:** {', '.join(model_details['use_cases'])}\n"
        
        return result
    
    def _get_model_recommendations(self) -> str:
        """取得模型建議"""
        config = self._load_models_config()
        if "error" in config:
            return f"❌ {config['error']}"
        
        recommendations = config.get("agent_recommendations", {})
        
        result = "💡 **Agent 模型建議**\n\n"
        
        for agent_name, rec_info in recommendations.items():
            agent_display = agent_name.replace("_agent", "").replace("_", " ").title()
            result += f"**{agent_display}:**\n"
            result += f"• **推薦:** `{rec_info['recommended']}`\n"
            result += f"• **原因:** {rec_info['reason']}\n"
            result += f"• **替代方案:** {', '.join([f'`{alt}`' for alt in rec_info['alternatives']])}\n\n"
        
        profiles = config.get("model_profiles", {})
        if profiles:
            result += "🎛️ **預設配置檔案:**\n\n"
            for profile_name, profile_info in profiles.items():
                result += f"**{profile_name}:**\n"
                result += f"• **主模型:** `{profile_info['model']}`\n"
                result += f"• **描述:** {profile_info['description']}\n"
                result += f"• **使用:** `配置檔案 {profile_name}`\n\n"
        
        return result
    
    def _extract_profile_name(self, message: str) -> str:
        """從訊息中提取配置檔案名稱"""
        # 移除關鍵字
        cleaned = message.replace("配置檔案", "").replace("profile", "").replace("模型配置", "").strip()
        return cleaned if cleaned else ""
    
    async def _apply_profile(self, profile_name: str) -> str:
        """套用配置檔案"""
        if not profile_name:
            config = self._load_models_config()
            profiles = config.get("model_profiles", {})
            
            result = "📋 **可用的配置檔案:**\n\n"
            for name, info in profiles.items():
                result += f"**{name}:**\n"
                result += f"• **主模型:** `{info['model']}`\n"
                result += f"• **描述:** {info['description']}\n"
                result += f"• **使用:** `配置檔案 {name}`\n\n"
            
            return result
        
        config = self._load_models_config()
        if "error" in config:
            return f"❌ {config['error']}"
        
        profiles = config.get("model_profiles", {})
        
        if profile_name not in profiles:
            available = list(profiles.keys())
            return f"❌ 找不到配置檔案 '{profile_name}'\n\n可用配置: {', '.join(available)}"
        
        profile = profiles[profile_name]
        
        # 套用主模型
        return await self._change_model(profile["model"])
    
    def _show_agent_models(self) -> str:
        """顯示各 Agent 的模型配置"""
        config = self._load_models_config()
        if "error" in config:
            return f"❌ {config['error']}"
        
        recommendations = config.get("agent_recommendations", {})
        
        result = "🤖 **各 Agent 模型配置**\n\n"
        
        agents_info = {
            "general_agent": "一般對話",
            "investment_agent": "投資分析",
            "health_agent": "健康管理",
            "accounting_agent": "記帳系統",
            "learning_agent": "學習助手",
            "briefing_agent": "晨晚報",
            "bible_agent": "聖經靈修",
            "web_search_agent": "網路搜尋",
            "notion_sync_agent": "Notion 同步"
        }
        
        for agent_id, display_name in agents_info.items():
            if agent_id in recommendations:
                rec = recommendations[agent_id]
                result += f"**{display_name} ({agent_id}):**\n"
                result += f"• 推薦模型: `{rec['recommended']}`\n"
                result += f"• 原因: {rec['reason']}\n\n"
        
        result += "💡 **注意:** 目前所有 Agent 使用統一模型，"
        result += "個別 Agent 模型配置功能正在開發中"
        
        return result
    
    def _compare_models(self) -> str:
        """比較模型"""
        config = self._load_models_config()
        if "error" in config:
            return f"❌ {config['error']}"
        
        models = config.get("anthropic_models", {})
        
        result = "📊 **Claude 模型比較**\n\n"
        
        # 按性能層級分組
        result += "🚀 **高性能模型:**\n"
        result += "• **Claude Sonnet 4** - 最新最強，全方位優秀\n"
        result += "• **Claude 3 Opus** - 頂級推理，複雜任務首選\n\n"
        
        result += "⚖️ **平衡型模型:**\n"
        result += "• **Claude 3.5 Sonnet** - 最佳性價比，日常推薦\n"
        result += "• **Claude 3 Sonnet** - 穩定可靠，中等複雜度\n\n"
        
        result += "⚡ **快速模型:**\n"
        result += "• **Claude 3.5 Haiku** - 最新快速版，回應迅速\n"
        result += "• **Claude 3 Haiku** - 經濟實用，簡單任務\n\n"
        
        result += "🎯 **選擇建議:**\n"
        result += "• **速度優先** → Claude 3.5 Haiku\n"
        result += "• **均衡使用** → Claude 3.5 Sonnet  ✨推薦\n"
        result += "• **複雜分析** → Claude Sonnet 4\n"
        result += "• **頂級性能** → Claude 3 Opus\n"
        result += "• **成本考量** → Claude 3 Haiku"
        
        return result
    
    def _show_model_performance(self) -> str:
        """顯示模型效能"""
        return ("📈 **Claude 模型效能指標**\n\n"
               "🏆 **綜合排名:**\n"
               "1. Claude Sonnet 4 - ⭐⭐⭐⭐⭐ (目前使用)\n"
               "2. Claude 3 Opus - ⭐⭐⭐⭐⭐\n"
               "3. Claude 3.5 Sonnet - ⭐⭐⭐⭐☆\n"
               "4. Claude 3 Sonnet - ⭐⭐⭐☆☆\n"
               "5. Claude 3.5 Haiku - ⭐⭐⭐☆☆\n"
               "6. Claude 3 Haiku - ⭐⭐☆☆☆\n\n"
               "💭 **推理能力:**\n"
               "• Claude Sonnet 4: 🧠🧠🧠🧠🧠\n"
               "• Claude 3 Opus: 🧠🧠🧠🧠🧠\n"
               "• Claude 3.5 Sonnet: 🧠🧠🧠🧠\n\n"
               "⚡ **回應速度:**\n"
               "• Claude 3.5 Haiku: 🚀🚀🚀🚀🚀\n"
               "• Claude 3 Haiku: 🚀🚀🚀🚀\n"
               "• Claude 3.5 Sonnet: 🚀🚀🚀\n\n"
               "💰 **成本效益:**\n"
               "• Claude 3 Haiku: 💰💰💰💰💰\n"
               "• Claude 3.5 Haiku: 💰💰💰💰\n"
               "• Claude 3.5 Sonnet: 💰💰💰\n\n"
               "🎨 **創意能力:**\n"
               "• Claude 3 Opus: 🎨🎨🎨🎨🎨\n"
               "• Claude Sonnet 4: 🎨🎨🎨🎨🎨\n"
               "• Claude 3.5 Sonnet: 🎨🎨🎨🎨")
    
    def _get_help_info(self) -> str:
        """取得說明資訊"""
        return ("🤖 **Claude 模型管理系統**\n\n"
               "我可以幫你管理和切換 Anthropic Claude 模型：\n\n"
               "📋 **查詢指令:**\n"
               "• `顯示模型` - 列出所有可用模型\n"
               "• `目前模型` - 顯示當前使用模型\n"
               "• `模型建議` - 查看 Agent 專用建議\n"
               "• `比較` - 比較各模型差異\n"
               "• `效能` - 查看模型效能指標\n\n"
               "⚙️ **操作指令:**\n"
               "• `切換模型 claude-3-5-sonnet` - 切換到指定模型\n"
               "• `配置檔案 均衡配置` - 套用預設配置\n"
               "• `配置檔案` - 查看所有配置選項\n\n"
               "🎛️ **配置檔案:**\n"
               "• **速度優先** - 最快回應 (Haiku 3.5)\n"
               "• **成本優化** - 最經濟 (Haiku 3)\n"
               "• **均衡配置** - 推薦日常使用 (Sonnet 3.5)\n"
               "• **性能優先** - 高效能 (Sonnet 4)\n"
               "• **專家模式** - 頂級性能 (Opus 3)\n\n"
               "🤖 **可用模型:**\n"
               "• Claude Sonnet 4 (目前使用) - 最新最強\n"
               "• Claude 3 Opus - 頂級推理\n"
               "• Claude 3.5 Sonnet - 最佳平衡 ✨\n"
               "• Claude 3 Sonnet - 穩定可靠\n"
               "• Claude 3.5 Haiku - 快速回應\n"
               "• Claude 3 Haiku - 經濟實用\n\n"
               "💡 **快速開始:**\n"
               "1. 輸入 `顯示模型` 查看所有選項\n"
               "2. 輸入 `切換模型 claude-3-5-sonnet` 切換\n"
               "3. 重啟服務讓變更生效")