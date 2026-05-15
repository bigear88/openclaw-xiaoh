#!/usr/bin/env python3
"""
快速切換 Claude 模型腳本
直接修改 OpenClaw 配置檔案
"""

import json
import sys
import shutil
from datetime import datetime
import argparse


def load_config(config_path="/home/curtis/.openclaw/openclaw.json"):
    """載入 OpenClaw 配置"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 載入配置失敗: {e}")
        return None


def save_config(config, config_path="/home/curtis/.openclaw/openclaw.json"):
    """儲存 OpenClaw 配置"""
    try:
        # 備份原始檔案
        backup_path = f"{config_path}.bak.{int(datetime.now().timestamp())}"
        shutil.copy2(config_path, backup_path)
        print(f"✅ 已備份配置到: {backup_path}")
        
        # 儲存新配置
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 配置已儲存到: {config_path}")
        return True
    except Exception as e:
        print(f"❌ 儲存配置失敗: {e}")
        return False


def get_available_models():
    """取得可用模型列表"""
    return {
        "sonnet-4": "anthropic/claude-sonnet-4-20250514",
        "opus-3": "anthropic/claude-opus-3",
        "sonnet-3.5": "anthropic/claude-sonnet-3.5",
        "sonnet-3": "anthropic/claude-sonnet-3",
        "haiku-3.5": "anthropic/claude-haiku-3.5",
        "haiku-3": "anthropic/claude-haiku-3",
    }


def switch_model(model_name, config_path="/home/curtis/.openclaw/openclaw.json"):
    """切換模型"""
    # 載入配置
    config = load_config(config_path)
    if not config:
        return False
    
    # 取得模型 ID
    models = get_available_models()
    
    if model_name not in models:
        print(f"❌ 未知模型: {model_name}")
        print(f"可用模型: {', '.join(models.keys())}")
        return False
    
    model_id = models[model_name]
    
    # 取得目前模型
    current_model = config.get("agents", {}).get("defaults", {}).get("model", "未知")
    
    # 更新配置
    if "agents" not in config:
        config["agents"] = {}
    if "defaults" not in config["agents"]:
        config["agents"]["defaults"] = {}
    
    config["agents"]["defaults"]["model"] = model_id
    
    # 更新小虹 Agent 配置
    for agent in config["agents"].get("list", []):
        if agent.get("id") == "xiaohong":
            agent["model"] = model_id
    
    # 儲存配置
    if save_config(config, config_path):
        print(f"\n🎉 模型切換成功!")
        print(f"🔄 從: {current_model}")
        print(f"🎯 到: {model_id}")
        print(f"\n⚠️  請重啟 OpenClaw 服務:")
        print(f"   sudo systemctl restart openclaw")
        return True
    
    return False


def show_current_model(config_path="/home/curtis/.openclaw/openclaw.json"):
    """顯示目前模型"""
    config = load_config(config_path)
    if not config:
        return
    
    current_model = config.get("agents", {}).get("defaults", {}).get("model", "未設定")
    xiaohong_model = None
    
    # 檢查小虹 Agent 模型
    for agent in config["agents"].get("list", []):
        if agent.get("id") == "xiaohong":
            xiaohong_model = agent.get("model")
            break
    
    print("🤖 目前模型配置:")
    print(f"   系統預設: {current_model}")
    if xiaohong_model:
        print(f"   小虹 Agent: {xiaohong_model}")


def list_models():
    """列出可用模型"""
    models = get_available_models()
    
    print("🤖 可用的 Claude 模型:")
    print()
    for short_name, full_id in models.items():
        print(f"   {short_name:<12} → {full_id}")
    print()
    print("💡 使用方式:")
    print(f"   python {sys.argv[0]} sonnet-3.5")
    print(f"   python {sys.argv[0]} --current")


def main():
    parser = argparse.ArgumentParser(description="快速切換 Claude 模型")
    parser.add_argument("model", nargs="?", help="模型名稱 (sonnet-4, opus-3, sonnet-3.5, haiku-3.5, etc.)")
    parser.add_argument("--list", action="store_true", help="列出可用模型")
    parser.add_argument("--current", action="store_true", help="顯示目前模型")
    parser.add_argument("--config", default="/home/curtis/.openclaw/openclaw.json", help="OpenClaw 配置檔案路徑")
    
    args = parser.parse_args()
    
    if args.list:
        list_models()
    elif args.current:
        show_current_model(args.config)
    elif args.model:
        switch_model(args.model, args.config)
    else:
        parser.print_help()
        print()
        list_models()


if __name__ == "__main__":
    main()