"""
小虹 Agent 基底類別
提供統一的介面和基礎功能
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import os


class BaseAgent(ABC):
    """所有 Agent 的基底類別"""
    
    def __init__(self, name: str = "BaseAgent"):
        self.name = name
        self.is_mcp_mode = os.getenv("XIAOHONG_MODE") == "mcp"
    
    @abstractmethod
    async def process(self, message: str) -> str:
        """
        處理使用者訊息
        
        Args:
            message: 使用者輸入訊息
            
        Returns:
            回應內容字串
        """
        pass
    
    def log(self, message: str, level: str = "INFO"):
        """簡單的日誌輸出"""
        if not self.is_mcp_mode:  # MCP 模式下不輸出日誌避免干擾
            print(f"[{self.name}] {level}: {message}")
    
    def format_error(self, error: Exception) -> str:
        """格式化錯誤訊息"""
        return f"❌ {self.name} 發生錯誤：{type(error).__name__}: {str(error)}"
    
    def format_success(self, message: str) -> str:
        """格式化成功訊息"""
        return f"✅ {message}"
    
    def format_warning(self, message: str) -> str:
        """格式化警告訊息"""
        return f"⚠️ {message}"