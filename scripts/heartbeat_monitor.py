#!/usr/bin/env python3
"""小虹秘書 — 互相監督心跳監控（Telegram 頻道版）

偵測方式：
  1. 日誌頻道：讀取 LOG_CHANNEL_ID 中的 heartbeat/curtisworker 訊息，解析 epoch
  2. API 健檢：呼叫 worker bot token 的 getMe 確認 API 可達
  3. 超過 10 分鐘未收到心跳 → 告警 Curtis

附加功能：
  - 啟動時發送上線通知
  - 每日 08:00 UTC+8 健檢報告
  - HTTP API 供 dashboard 查詢狀態
"""

import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

import psutil
from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn

# ── 設定 ──────────────────────────────────────────────────────────────

# 小虹秘書 bot（自己）
SECRETARY_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# Worker bot
WORKER_BOT_TOKEN = os.environ.get("WORKER_BOT_TOKEN", "")

# 日誌頻道
LOG_CHANNEL_ID = int(os.environ.get("LOG_CHANNEL_ID", "-1003723094830"))

# 時間參數
CHECK_INTERVAL = 120       # 每 2 分鐘檢查
STALE_THRESHOLD = 600      # 10 分鐘未更新視為離線
ALERT_COOLDOWN = 1800      # 告警冷卻 30 分鐘

TZ_TAIPEI = timezone(timedelta(hours=8))

# ── 狀態 ──────────────────────────────────────────────────────────────

_worker_last_heartbeat = {"epoch": 0.0, "source": "", "message": ""}
_worker_api_ok = False
_last_alert_time = 0.0
_peer_was_offline = False
_secretary_start_time = time.time()
_last_update_id = 0  # Telegram getUpdates offset

# ── FastAPI ───────────────────────────────────────────────────────────

app = FastAPI(title="小虹秘書 Heartbeat", version="2.0")


@app.get("/api/heartbeat/status")
async def heartbeat_status():
    worker_age = time.time() - _worker_last_heartbeat["epoch"] if _worker_last_heartbeat["epoch"] > 0 else -1
    return {
        "secretary": {
            "status": "alive",
            "uptime_sec": int(time.time() - _secretary_start_time),
        },
        "worker": {
            "last_heartbeat": _worker_last_heartbeat,
            "age_sec": round(worker_age, 1) if worker_age >= 0 else None,
            "online": worker_age < STALE_THRESHOLD if worker_age >= 0 else False,
            "api_reachable": _worker_api_ok,
        },
        "config": {
            "check_interval": CHECK_INTERVAL,
            "stale_threshold": STALE_THRESHOLD,
            "log_channel_id": LOG_CHANNEL_ID,
        },
    }


@app.get("/api/heartbeat/secretary")
async def secretary_heartbeat():
    return {
        "service": "xiaohong-secretary",
        "status": "alive",
        "epoch": time.time(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_sec": int(time.time() - _secretary_start_time),
    }


# ── Telegram 工具 ────────────────────────────────────────────────────

def now_taipei() -> str:
    return datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d %H:%M:%S")


def send_telegram(text: str):
    if not SECRETARY_BOT_TOKEN or not CHAT_ID:
        print(f"[{now_taipei()}] No bot config, skip send")
        return
    url = f"https://api.telegram.org/bot{SECRETARY_BOT_TOKEN}/sendMessage"
    for parse_mode in ("HTML", None):
        params = {"chat_id": CHAT_ID, "text": text}
        if parse_mode:
            params["parse_mode"] = parse_mode
        data = urllib.parse.urlencode(params).encode()
        try:
            req = urllib.request.Request(url, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=15) as resp:
                if resp.status == 200:
                    return
        except urllib.error.HTTPError as e:
            if e.code == 400 and parse_mode:
                continue
            print(f"[{now_taipei()}] Telegram error: {e}")
            return
        except Exception as e:
            print(f"[{now_taipei()}] Telegram error: {e}")
            return


# ── 小虹秘書心跳發送 ──────────────────────────────────────────────────

def send_secretary_heartbeat():
    """發送小虹秘書的心跳到 BOT日誌頻道"""
    if not SECRETARY_BOT_TOKEN:
        return

    now = datetime.now(TZ_TAIPEI)
    epoch = int(time.time())
    uptime = int(time.time() - _secretary_start_time)

    text = (
        f"heartbeat|curtisopenclaw|{now.strftime('%Y-%m-%d %H:%M:%S')}"
        f"|epoch={epoch}|uptime={uptime}s"
    )

    url = f"https://api.telegram.org/bot{SECRETARY_BOT_TOKEN}/sendMessage"
    params = {
        "chat_id": str(LOG_CHANNEL_ID),
        "text": text,
        "disable_notification": True,
    }
    data = urllib.parse.urlencode(params).encode()
    try:
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            pass
    except Exception as e:
        print(f"[{now_taipei()}] Send heartbeat to log channel failed: {e}")


# ── 偵測方式 1: 日誌頻道監聽 ──────────────────────────────────────────

def poll_log_channel():
    """讀取日誌頻道中的 heartbeat/curtisworker 訊息"""
    global _last_update_id, _worker_last_heartbeat, _peer_was_offline

    if not SECRETARY_BOT_TOKEN:
        return

    url = f"https://api.telegram.org/bot{SECRETARY_BOT_TOKEN}/getUpdates"
    params = {
        "offset": _last_update_id + 1,
        "timeout": 0,
        "allowed_updates": json.dumps(["channel_post"]),
    }

    try:
        data = urllib.parse.urlencode(params).encode()
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read())
    except Exception as e:
        print(f"[{now_taipei()}] getUpdates error: {e}")
        return

    if not result.get("ok"):
        return

    for update in result.get("result", []):
        _last_update_id = max(_last_update_id, update["update_id"])

        # 只處理日誌頻道的訊息
        post = update.get("channel_post")
        if not post:
            continue

        chat_id = post.get("chat", {}).get("id", 0)
        if chat_id != LOG_CHANNEL_ID:
            continue

        text = post.get("text", "")
        if not text:
            continue

        # 篩選 heartbeat / curtisworker 相關訊息
        text_lower = text.lower()
        is_heartbeat = any(kw in text_lower for kw in [
            "heartbeat", "curtisworker", "worker_bot", "做工仔人",
            "pong", "alive", "心跳",
        ])

        if not is_heartbeat:
            continue

        # 嘗試解析 epoch
        epoch = _extract_epoch(text)
        if epoch is None:
            epoch = post.get("date", time.time())

        _worker_last_heartbeat = {
            "epoch": epoch,
            "source": "log_channel",
            "message": text[:200],
            "raw_date": post.get("date", 0),
        }

        # 恢復通知
        if _peer_was_offline:
            send_telegram(
                f"[小虹秘書] @curtisworker_bot 已恢復上線\n"
                f"來源: 日誌頻道\n"
                f"時間: {now_taipei()}"
            )
            _peer_was_offline = False

        print(f"[{now_taipei()}] Worker heartbeat received via channel: {text[:80]}")


def _extract_epoch(text: str) -> float | None:
    """從訊息中提取 epoch 數值"""
    import re

    # 匹配 epoch:1234567890 或 "epoch": 1234567890
    m = re.search(r'epoch["\s:]*(\d{10,13})', text)
    if m:
        val = int(m.group(1))
        if val > 1e12:
            val /= 1000  # milliseconds -> seconds
        return float(val)

    # 匹配 JSON 中的 epoch
    try:
        data = json.loads(text)
        if "epoch" in data:
            return float(data["epoch"])
    except (json.JSONDecodeError, ValueError):
        pass

    return None


# ── 偵測方式 2: API 健檢 ─────────────────────────────────────────────

def check_worker_api():
    """呼叫 worker bot token 的 getMe 確認 API 可達"""
    global _worker_api_ok

    if not WORKER_BOT_TOKEN:
        _worker_api_ok = False
        return

    url = f"https://api.telegram.org/bot{WORKER_BOT_TOKEN}/getMe"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read())
            _worker_api_ok = result.get("ok", False)
    except Exception:
        _worker_api_ok = False


# ── 心跳超時檢查 ─────────────────────────────────────────────────────

def check_worker_stale():
    """檢查 worker 心跳是否超時"""
    global _last_alert_time, _peer_was_offline

    if _worker_last_heartbeat["epoch"] == 0:
        # 從未收到心跳 — 啟動後 5 分鐘才開始告警
        if time.time() - _secretary_start_time < 300:
            return
        now = time.time()
        if now - _last_alert_time > ALERT_COOLDOWN and not _peer_was_offline:
            api_status = "API 可達" if _worker_api_ok else "API 不可達"
            send_telegram(
                f"[小虹秘書] @curtisworker_bot 尚未回報心跳\n"
                f"API 健檢: {api_status}\n"
                f"時間: {now_taipei()}"
            )
            _last_alert_time = now
            _peer_was_offline = True
        return

    age = time.time() - _worker_last_heartbeat["epoch"]
    age_min = age / 60

    if age > STALE_THRESHOLD:
        now = time.time()
        if now - _last_alert_time > ALERT_COOLDOWN:
            last_seen = datetime.fromtimestamp(
                _worker_last_heartbeat["epoch"], TZ_TAIPEI
            ).strftime("%H:%M:%S")
            api_status = "API 可達" if _worker_api_ok else "API 不可達"
            send_telegram(
                f"[小虹秘書] @curtisworker_bot 可能離線！\n"
                f"最後心跳: {last_seen} ({age_min:.0f} 分鐘前)\n"
                f"來源: {_worker_last_heartbeat.get('source', '?')}\n"
                f"API 健檢: {api_status}\n"
                f"閾值: {STALE_THRESHOLD // 60} 分鐘\n"
                f"時間: {now_taipei()}"
            )
            _last_alert_time = now
            _peer_was_offline = True


# ── Credentials 新鮮度檢查 ────────────────────────────────────────────

CREDENTIALS_PATH = Path.home() / ".claude" / ".credentials.json"
CREDENTIALS_STALE_SEC = 600  # 10 分鐘

def check_credentials_freshness():
    """檢查 credentials.json mtime，超過 10 分鐘就主動 pull"""
    if not CREDENTIALS_PATH.exists():
        return

    mtime = CREDENTIALS_PATH.stat().st_mtime
    age = time.time() - mtime

    if age > CREDENTIALS_STALE_SEC:
        try:
            import sys as _sys
            _sys.path.insert(0, str(Path.home() / "openclaw-xiaoh" / "scripts"))
            from claude_oauth_sync import pull_credentials_now
            ok, msg = pull_credentials_now()
            result = "ok" if ok else "fail"
            log_msg = f"pull_credentials_now {result}: {msg[:100]}"
            print(f"[{now_taipei()}] {log_msg}")

            # 回報到 BOT 日誌頻道
            send_to_log_channel(f"credentials_sync|{result}|{now_taipei()}|{msg[:80]}")
        except Exception as e:
            print(f"[{now_taipei()}] credentials pull error: {e}")


def send_to_log_channel(text: str):
    """發送訊息到 BOT 日誌頻道"""
    if not SECRETARY_BOT_TOKEN:
        return
    url = f"https://api.telegram.org/bot{SECRETARY_BOT_TOKEN}/sendMessage"
    params = {
        "chat_id": str(LOG_CHANNEL_ID),
        "text": text,
        "disable_notification": True,
    }
    data = urllib.parse.urlencode(params).encode()
    try:
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=10):
            pass
    except Exception:
        pass


# ── 啟動 & 每日報告 ──────────────────────────────────────────────────

def send_startup_message():
    import platform
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    load1, load5, load15 = psutil.getloadavg()

    msg = (
        f"<b>[小虹秘書] 上線通知</b>\n"
        f"時間: {now_taipei()}\n"
        f"主機: {platform.node()}\n\n"
        f"<b>系統:</b>\n"
        f"  CPU: {cpu}% | Load: {load1:.1f}/{load5:.1f}/{load15:.1f}\n"
        f"  RAM: {mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB ({mem.percent}%)\n"
        f"  Disk: {disk.used/(1024**3):.1f}/{disk.total/(1024**3):.1f} GB ({disk.percent}%)\n\n"
        f"<b>監控模式:</b>\n"
        f"  日誌頻道: {LOG_CHANNEL_ID}\n"
        f"  Worker API: {'已設定' if WORKER_BOT_TOKEN else '未設定'}\n"
        f"  檢查間隔: {CHECK_INTERVAL}s | 超時: {STALE_THRESHOLD//60}min"
    )
    send_telegram(msg)


def run_daily_health_report():
    now = datetime.now(TZ_TAIPEI)
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    load1, load5, load15 = psutil.getloadavg()

    services = [
        "openclaw-gateway", "xiaohong-monitor",
        "xiaohong-dashboard", "xiaohong-browser-monitor",
        "heartbeat-monitor",
    ]
    svc_lines = []
    for svc in services:
        try:
            r = subprocess.run(
                ["systemctl", "is-active", svc],
                capture_output=True, text=True, timeout=5,
            )
            status = r.stdout.strip()
            icon = "OK" if status == "active" else "FAIL"
            svc_lines.append(f"  [{icon}] {svc}")
        except Exception:
            svc_lines.append(f"  [?] {svc}")

    timers = ["token-refresh", "auth-health-check", "response-monitor", "telegram-digest"]
    tmr_lines = []
    for tmr in timers:
        try:
            r = subprocess.run(
                ["systemctl", "is-active", f"{tmr}.timer"],
                capture_output=True, text=True, timeout=5,
            )
            status = r.stdout.strip()
            icon = "OK" if status == "active" else "FAIL"
            tmr_lines.append(f"  [{icon}] {tmr}")
        except Exception:
            tmr_lines.append(f"  [?] {tmr}")

    worker_age = time.time() - _worker_last_heartbeat["epoch"] if _worker_last_heartbeat["epoch"] > 0 else -1
    if worker_age >= 0:
        peer_status = f"正常 ({worker_age/60:.0f}m ago)" if worker_age < STALE_THRESHOLD else f"離線 ({worker_age/60:.0f}m ago)"
    else:
        peer_status = "未連線"
    api_status = "可達" if _worker_api_ok else "不可達"

    msg = (
        f"<b>[小虹秘書] 每日健檢報告</b>\n"
        f"{now.strftime('%Y-%m-%d %H:%M')}\n\n"
        f"<b>系統:</b>\n"
        f"  CPU: {cpu}% | Load: {load1:.1f}/{load5:.1f}/{load15:.1f}\n"
        f"  RAM: {mem.percent}% ({mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB)\n"
        f"  Disk: {disk.percent}% ({disk.used/(1024**3):.1f}/{disk.total/(1024**3):.1f} GB)\n\n"
        f"<b>Services:</b>\n" + "\n".join(svc_lines) + "\n\n"
        f"<b>Timers:</b>\n" + "\n".join(tmr_lines) + "\n\n"
        f"<b>Worker Bot:</b> {peer_status}\n"
        f"<b>Worker API:</b> {api_status}"
    )
    send_telegram(msg)


# ── 背景監控迴圈 ──────────────────────────────────────────────────────

def monitor_loop():
    time.sleep(3)
    send_startup_message()

    last_daily_report_date = ""

    while True:
        try:
            # 0. 發送自己的心跳到日誌頻道
            send_secretary_heartbeat()

            # 1. 讀取日誌頻道
            poll_log_channel()

            # 2. API 健檢
            check_worker_api()

            # 3. 超時檢查
            check_worker_stale()

            # 4. credentials.json mtime 檢查
            check_credentials_freshness()

            # 5. 每日報告 (08:00 UTC+8)
            now = datetime.now(TZ_TAIPEI)
            today = now.strftime("%Y-%m-%d")
            if now.hour == 8 and now.minute < 3 and today != last_daily_report_date:
                run_daily_health_report()
                last_daily_report_date = today

        except Exception as e:
            print(f"[{now_taipei()}] Monitor error: {e}")

        time.sleep(CHECK_INTERVAL)


@app.on_event("startup")
async def startup():
    t = threading.Thread(target=monitor_loop, daemon=True)
    t.start()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8766, log_level="warning")
