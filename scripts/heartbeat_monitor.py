#!/usr/bin/env python3
"""小虹秘書 — 互相監督心跳監控

互相監測機制：
  @curtisworker_bot ──寫──→ heartbeat_worker.txt    ──讀──→ 小虹秘書檢查
  小虹秘書           ──寫──→ heartbeat_secretary.txt ──讀──→ @curtisworker_bot 檢查
  任一方心跳超過 10 分鐘 → 對方通知 Curtis

功能：
  1. 啟動時發送「上線」訊息
  2. 每 2 分鐘寫入自己的心跳檔 heartbeat_secretary.txt
  3. 每 2 分鐘檢查 heartbeat_worker.txt，超過 10 分鐘未更新則告警
  4. 告警後 30 分鐘 cooldown，避免重複通知
"""

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ── 設定 ──────────────────────────────────────────────────────────────

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

HEARTBEAT_DIR = Path(os.environ.get("HEARTBEAT_DIR", "/home/curtis/openclaw-xiaoh/data"))
HEARTBEAT_SELF = HEARTBEAT_DIR / "heartbeat_secretary.txt"
HEARTBEAT_PEER = HEARTBEAT_DIR / "heartbeat_worker.txt"

CHECK_INTERVAL = 120       # 每 2 分鐘檢查一次
STALE_THRESHOLD = 600      # 10 分鐘未更新視為離線
ALERT_COOLDOWN = 1800      # 告警後 30 分鐘內不重複

TZ_TAIPEI = timezone(timedelta(hours=8))

# ── 狀態 ──────────────────────────────────────────────────────────────

_last_alert_time = 0.0
_peer_was_offline = False


# ── 工具函式 ──────────────────────────────────────────────────────────

def now_taipei() -> str:
    return datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d %H:%M:%S")


def send_telegram(text: str):
    """透過 Bot API 發送訊息，HTML fallback 到純文字"""
    if not BOT_TOKEN or not CHAT_ID:
        print(f"[{now_taipei()}] No bot token/chat_id, skip send")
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
            print(f"[{now_taipei()}] Telegram send error: {e}")
            return
        except Exception as e:
            print(f"[{now_taipei()}] Telegram send error: {e}")
            return


def write_heartbeat():
    """寫入自己的心跳檔"""
    HEARTBEAT_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()
    data = {
        "service": "xiaohong-secretary",
        "timestamp": ts,
        "epoch": time.time(),
        "status": "alive",
    }
    HEARTBEAT_SELF.write_text(json.dumps(data, indent=2))


def read_peer_heartbeat() -> dict | None:
    """讀取對方的心跳檔"""
    if not HEARTBEAT_PEER.exists():
        return None
    try:
        return json.loads(HEARTBEAT_PEER.read_text())
    except Exception:
        return None


def check_peer():
    """檢查 worker bot 的心跳，超時則告警"""
    global _last_alert_time, _peer_was_offline

    peer = read_peer_heartbeat()

    if peer is None:
        # 檔案不存在 — worker 可能還沒啟動過
        if not _peer_was_offline:
            now = time.time()
            if now - _last_alert_time > ALERT_COOLDOWN:
                send_telegram(
                    f"[小虹秘書] @curtisworker_bot 心跳檔不存在，可能尚未啟動\n"
                    f"時間: {now_taipei()}"
                )
                _last_alert_time = now
                _peer_was_offline = True
        return

    peer_epoch = peer.get("epoch", 0)
    age = time.time() - peer_epoch
    age_min = age / 60

    if age > STALE_THRESHOLD:
        # 超過 10 分鐘 → 告警
        now = time.time()
        if now - _last_alert_time > ALERT_COOLDOWN:
            last_seen = datetime.fromtimestamp(peer_epoch, TZ_TAIPEI).strftime("%H:%M:%S")
            send_telegram(
                f"[小虹秘書] @curtisworker_bot 可能離線！\n"
                f"最後心跳: {last_seen} ({age_min:.0f} 分鐘前)\n"
                f"閾值: {STALE_THRESHOLD // 60} 分鐘\n"
                f"時間: {now_taipei()}"
            )
            _last_alert_time = now
            _peer_was_offline = True
    else:
        # worker 正常
        if _peer_was_offline:
            send_telegram(
                f"[小虹秘書] @curtisworker_bot 已恢復上線\n"
                f"心跳延遲: {age_min:.1f} 分鐘\n"
                f"時間: {now_taipei()}"
            )
            _peer_was_offline = False


def send_startup_message():
    """啟動時發送上線通知"""
    import platform
    import psutil

    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    load1, load5, load15 = psutil.getloadavg()

    msg = (
        f"<b>[小虹秘書] 上線通知</b>\n"
        f"時間: {now_taipei()}\n"
        f"主機: {platform.node()}\n\n"
        f"<b>系統狀態:</b>\n"
        f"  CPU: {cpu}% | Load: {load1:.1f}/{load5:.1f}/{load15:.1f}\n"
        f"  RAM: {mem.used / (1024**3):.1f}/{mem.total / (1024**3):.1f} GB ({mem.percent}%)\n"
        f"  Disk: {disk.used / (1024**3):.1f}/{disk.total / (1024**3):.1f} GB ({disk.percent}%)\n\n"
        f"<b>監控項目:</b>\n"
        f"  心跳寫入: {HEARTBEAT_SELF}\n"
        f"  監測對象: {HEARTBEAT_PEER}\n"
        f"  檢查間隔: {CHECK_INTERVAL}s | 超時閾值: {STALE_THRESHOLD // 60}min"
    )
    send_telegram(msg)


def run_daily_health_report():
    """每日健檢報告（每天 08:00 UTC+8 發送）"""
    import subprocess
    import psutil

    now = datetime.now(TZ_TAIPEI)
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    load1, load5, load15 = psutil.getloadavg()

    # 檢查各 service 狀態
    services = [
        "openclaw-gateway",
        "xiaohong-monitor",
        "xiaohong-dashboard",
        "xiaohong-browser-monitor",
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
            svc_lines.append(f"  [{icon}] {svc}: {status}")
        except Exception:
            svc_lines.append(f"  [?] {svc}: unknown")

    # 檢查 timers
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
            tmr_lines.append(f"  [{icon}] {tmr}.timer: {status}")
        except Exception:
            tmr_lines.append(f"  [?] {tmr}.timer: unknown")

    # 心跳狀態
    peer = read_peer_heartbeat()
    if peer:
        age = time.time() - peer.get("epoch", 0)
        peer_status = f"正常 ({age/60:.0f}m ago)" if age < STALE_THRESHOLD else f"離線 ({age/60:.0f}m ago)"
    else:
        peer_status = "未偵測到"

    msg = (
        f"<b>[小虹秘書] 每日健檢報告</b>\n"
        f"{now.strftime('%Y-%m-%d %H:%M')}\n\n"
        f"<b>系統資源:</b>\n"
        f"  CPU: {cpu}% | Load: {load1:.1f}/{load5:.1f}/{load15:.1f}\n"
        f"  RAM: {mem.percent}% ({mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB)\n"
        f"  Disk: {disk.percent}% ({disk.used/(1024**3):.1f}/{disk.total/(1024**3):.1f} GB)\n\n"
        f"<b>Services:</b>\n" + "\n".join(svc_lines) + "\n\n"
        f"<b>Timers:</b>\n" + "\n".join(tmr_lines) + "\n\n"
        f"<b>Worker Bot:</b> {peer_status}"
    )
    send_telegram(msg)


# ── 主迴圈 ─────────────────────────────────────────────────────────────

def main():
    print(f"[{now_taipei()}] Heartbeat monitor starting...")

    # 啟動通知
    send_startup_message()

    # 初始心跳
    write_heartbeat()

    last_daily_report_date = ""

    while True:
        try:
            # 寫入心跳
            write_heartbeat()

            # 檢查對方
            check_peer()

            # 每日健檢報告 (08:00 UTC+8)
            now = datetime.now(TZ_TAIPEI)
            today = now.strftime("%Y-%m-%d")
            if now.hour == 8 and now.minute < 3 and today != last_daily_report_date:
                run_daily_health_report()
                last_daily_report_date = today

        except Exception as e:
            print(f"[{now_taipei()}] Error: {e}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
