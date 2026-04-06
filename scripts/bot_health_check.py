#!/usr/bin/env python3
"""每 8 小時檢查 @CurtisOpenClaw_bot 是否正常運作

檢查項目：
  1. getMe — Bot API 可達
  2. openclaw-gateway service — systemd 狀態
  3. 發送測試訊息 — 確認能發 Telegram
"""

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

BOT_TOKEN = "8696190977:AAHeUCGhmD4a7DV0FXKvL-h42vWMZVXJ_mw"
CHAT_ID = "517858175"
TZ_TAIPEI = timezone(timedelta(hours=8))

def now_str():
    return datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d %H:%M:%S")

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for pm in ("HTML", None):
        params = {"chat_id": CHAT_ID, "text": text}
        if pm:
            params["parse_mode"] = pm
        data = urllib.parse.urlencode(params).encode()
        try:
            req = urllib.request.Request(url, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status == 200:
                    return True
        except urllib.error.HTTPError as e:
            if e.code == 400 and pm:
                continue
            return False
        except Exception:
            return False
    return False

def check_getme():
    """1. Bot API getMe"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getMe"
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read())
            if data.get("ok"):
                uname = data["result"]["username"]
                return True, "@" + uname + " 正常"
    except Exception as e:
        return False, f"getMe 失敗: {e}"
    return False, "getMe 回應異常"

def check_gateway():
    """2. openclaw-gateway systemd service"""
    try:
        r = subprocess.run(
            ["systemctl", "is-active", "openclaw-gateway"],
            capture_output=True, text=True, timeout=5,
        )
        status = r.stdout.strip()
        if status == "active":
            # 取得記憶體和 uptime
            r2 = subprocess.run(
                ["systemctl", "show", "openclaw-gateway",
                 "--property=MemoryCurrent,ActiveEnterTimestamp"],
                capture_output=True, text=True, timeout=5,
            )
            props = {}
            for line in r2.stdout.strip().splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    props[k] = v
            mem = props.get("MemoryCurrent", "?")
            if mem.isdigit():
                mem = f"{int(mem)/(1024*1024):.0f}MB"
            since = props.get("ActiveEnterTimestamp", "")
            return True, f"active (mem:{mem})"
        return False, f"status: {status}"
    except Exception as e:
        return False, f"systemctl 錯誤: {e}"

def check_send():
    """3. 嘗試發送測試訊息（用 silent 模式不發通知）"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    params = {
        "chat_id": CHAT_ID,
        "text": ".",
        "disable_notification": True,
    }
    data = urllib.parse.urlencode(params).encode()
    try:
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read())
            if result.get("ok"):
                # 刪除測試訊息
                msg_id = result["result"]["message_id"]
                del_url = f"https://api.telegram.org/bot{BOT_TOKEN}/deleteMessage"
                del_data = urllib.parse.urlencode({"chat_id": CHAT_ID, "message_id": msg_id}).encode()
                try:
                    urllib.request.urlopen(urllib.request.Request(del_url, data=del_data, method="POST"), timeout=5)
                except Exception:
                    pass
                return True, "發送正常"
    except Exception as e:
        return False, f"發送失敗: {e}"
    return False, "發送回應異常"

def main():
    results = []

    checks = [
        ("Bot API", check_getme),
        ("Gateway Service", check_gateway),
        ("訊息發送", check_send),
    ]

    all_ok = True
    for name, func in checks:
        try:
            ok, detail = func()
        except Exception as e:
            ok, detail = False, str(e)
        if not ok:
            all_ok = False
        icon = "OK" if ok else "FAIL"
        results.append(f"  [{icon}] {name}: {detail}")

    now = now_str()

    if all_ok:
        print(f"[{now}] Bot health check: 3/3 PASS")
    else:
        # 有失敗 → 告警
        msg = (
            f"<b>[Bot 健檢] @CurtisOpenClaw_bot</b>\n"
            f"{now}\n\n"
            + "\n".join(results)
        )
        send_telegram(msg)
        print(f"[{now}] Bot health check: FAILED, alert sent")
        sys.exit(1)

if __name__ == "__main__":
    main()
