#!/usr/bin/env python3
"""小虹秘書 — 互相監督心跳監控（HTTP API 版）

跨機器互相監測機制：
  @curtisworker_bot ──POST──→ /api/heartbeat/worker  ──→ 小虹秘書記錄
  小虹秘書           ──POST──→ worker_bot 的 API       ──→ worker 記錄
  任一方心跳超過 10 分鐘 → 對方通知 Curtis

功能：
  1. 啟動時發送「上線」訊息 + 每日健檢報告
  2. 每 2 分鐘 POST 心跳到 worker bot（如果有設定 URL）
  3. 每 2 分鐘檢查 worker bot 最後心跳，超過 10 分鐘未更新則告警
  4. 提供 HTTP API 讓 worker bot 回報心跳 + 查詢秘書狀態
  5. 告警後 30 分鐘 cooldown，避免重複通知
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
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn

# ── 設定 ──────────────────────────────────────────────────────────────

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# Worker bot 的心跳 API URL（worker 部署後設定）
WORKER_HEARTBEAT_URL = os.environ.get("WORKER_HEARTBEAT_URL", "")

CHECK_INTERVAL = 120       # 每 2 分鐘
STALE_THRESHOLD = 600      # 10 分鐘未更新視為離線
ALERT_COOLDOWN = 1800      # 告警冷卻 30 分鐘

TZ_TAIPEI = timezone(timedelta(hours=8))

# ── 狀態 ──────────────────────────────────────────────────────────────

_worker_last_heartbeat = {
    "epoch": 0.0,
    "timestamp": "",
    "service": "",
    "status": "unknown",
}
_secretary_start_time = time.time()
_last_alert_time = 0.0
_peer_was_offline = False

# ── FastAPI ───────────────────────────────────────────────────────────

app = FastAPI(title="小虹秘書 Heartbeat API", version="1.0")


@app.post("/api/heartbeat/worker")
async def receive_worker_heartbeat(request: Request):
    """接收 @curtisworker_bot 的心跳"""
    global _worker_last_heartbeat, _peer_was_offline, _last_alert_time

    try:
        data = await request.json()
    except Exception:
        data = {}

    _worker_last_heartbeat = {
        "epoch": time.time(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "service": data.get("service", "worker"),
        "status": data.get("status", "alive"),
        "extra": data,
    }

    # 如果之前是離線狀態，發送恢復通知
    if _peer_was_offline:
        send_telegram(
            f"[小虹秘書] @curtisworker_bot 已恢復上線\n"
            f"時間: {now_taipei()}"
        )
        _peer_was_offline = False

    return {"ok": True, "received_at": _worker_last_heartbeat["timestamp"]}


@app.get("/api/heartbeat/secretary")
async def get_secretary_heartbeat():
    """讓 @curtisworker_bot 查詢小虹秘書的心跳"""
    return {
        "service": "xiaohong-secretary",
        "status": "alive",
        "epoch": time.time(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "uptime_sec": int(time.time() - _secretary_start_time),
    }


@app.get("/api/heartbeat/status")
async def heartbeat_status():
    """查詢雙方心跳狀態"""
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
        },
        "config": {
            "check_interval": CHECK_INTERVAL,
            "stale_threshold": STALE_THRESHOLD,
            "alert_cooldown": ALERT_COOLDOWN,
        },
    }


# ── 工具函式 ──────────────────────────────────────────────────────────

def now_taipei() -> str:
    return datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d %H:%M:%S")


def send_telegram(text: str):
    if not BOT_TOKEN or not CHAT_ID:
        print(f"[{now_taipei()}] No bot config, skip send")
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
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


def send_heartbeat_to_worker():
    """POST 心跳到 worker bot"""
    if not WORKER_HEARTBEAT_URL:
        return
    try:
        data = json.dumps({
            "service": "xiaohong-secretary",
            "epoch": time.time(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "alive",
        }).encode()
        req = urllib.request.Request(
            WORKER_HEARTBEAT_URL,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10):
            pass
    except Exception as e:
        print(f"[{now_taipei()}] Send heartbeat to worker failed: {e}")


def check_worker():
    """檢查 worker bot 心跳"""
    global _last_alert_time, _peer_was_offline

    if _worker_last_heartbeat["epoch"] == 0:
        # worker 從未回報 — 可能還沒部署
        now = time.time()
        # 啟動後 5 分鐘才開始告警，給 worker 時間連線
        if now - _secretary_start_time < 300:
            return
        if now - _last_alert_time > ALERT_COOLDOWN and not _peer_was_offline:
            send_telegram(
                f"[小虹秘書] @curtisworker_bot 尚未回報心跳\n"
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
            send_telegram(
                f"[小虹秘書] @curtisworker_bot 可能離線！\n"
                f"最後心跳: {last_seen} ({age_min:.0f} 分鐘前)\n"
                f"閾值: {STALE_THRESHOLD // 60} 分鐘\n"
                f"時間: {now_taipei()}"
            )
            _last_alert_time = now
            _peer_was_offline = True


def send_startup_message():
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    load1, load5, load15 = psutil.getloadavg()

    import platform
    msg = (
        f"<b>[小虹秘書] 上線通知</b>\n"
        f"時間: {now_taipei()}\n"
        f"主機: {platform.node()}\n\n"
        f"<b>系統狀態:</b>\n"
        f"  CPU: {cpu}% | Load: {load1:.1f}/{load5:.1f}/{load15:.1f}\n"
        f"  RAM: {mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB ({mem.percent}%)\n"
        f"  Disk: {disk.used/(1024**3):.1f}/{disk.total/(1024**3):.1f} GB ({disk.percent}%)\n\n"
        f"<b>心跳 API:</b>\n"
        f"  Worker POST: http://VM_IP:8765/api/heartbeat/worker\n"
        f"  Secretary GET: http://VM_IP:8765/api/heartbeat/secretary\n"
        f"  狀態: http://VM_IP:8765/api/heartbeat/status"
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

    msg = (
        f"<b>[小虹秘書] 每日健檢報告</b>\n"
        f"{now.strftime('%Y-%m-%d %H:%M')}\n\n"
        f"<b>系統:</b>\n"
        f"  CPU: {cpu}% | Load: {load1:.1f}/{load5:.1f}/{load15:.1f}\n"
        f"  RAM: {mem.percent}% ({mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB)\n"
        f"  Disk: {disk.percent}% ({disk.used/(1024**3):.1f}/{disk.total/(1024**3):.1f} GB)\n\n"
        f"<b>Services:</b>\n" + "\n".join(svc_lines) + "\n\n"
        f"<b>Timers:</b>\n" + "\n".join(tmr_lines) + "\n\n"
        f"<b>Worker Bot:</b> {peer_status}"
    )
    send_telegram(msg)


# ── 背景監控迴圈 ──────────────────────────────────────────────────────

def monitor_loop():
    """背景執行的監控迴圈"""
    # 等 FastAPI 啟動
    time.sleep(3)

    send_startup_message()

    last_daily_report_date = ""

    while True:
        try:
            send_heartbeat_to_worker()
            check_worker()

            now = datetime.now(TZ_TAIPEI)
            today = now.strftime("%Y-%m-%d")
            if now.hour == 8 and now.minute < 3 and today != last_daily_report_date:
                run_daily_health_report()
                last_daily_report_date = today

        except Exception as e:
            print(f"[{now_taipei()}] Monitor error: {e}")

        time.sleep(CHECK_INTERVAL)


# ── 啟動 ──────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    t = threading.Thread(target=monitor_loop, daemon=True)
    t.start()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8766, log_level="warning")
