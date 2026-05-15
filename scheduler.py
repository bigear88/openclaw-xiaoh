#!/usr/bin/env python3
"""小虹秘書 — Windows 統合排程器

取代 Ubuntu VM 上的 systemd timers / cron，用 APScheduler 在 Windows 上執行所有定時任務。

排程任務：
  1. credentials_sync    — 每 5 分鐘，從 GDrive 拉取 Claude OAuth token
  2. token_refresh       — 每 4 小時，同步 token 到 gateway + auth-profiles
  3. auth_health_check   — 每 6 小時，檢查所有授權 (Claude/Gmail/GDrive/Notion/GitHub)
  4. bot_health_check    — 每 8 小時，檢查 @CurtisOpenClaw_bot 是否正常
  5. response_monitor    — 每 1 小時，掃描 OpenClaw 回應日誌
  6. telegram_digest     — 每日 10:00 UTC+8，Telegram 頻道整理
  7. secretary_heartbeat — 每 2 分鐘，發送心跳到 BOT日誌頻道
  8. daily_health_report — 每日 08:00 UTC+8，發送每日健檢報告

啟動：python scheduler.py
停止：Ctrl+C
"""

import json
import logging
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ── 路徑設定 ──────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent.resolve()
SCRIPTS_DIR = BASE_DIR / "scripts"
AGENTS_DIR = BASE_DIR / "agents"

# 環境變數（從 config 載入）
ENV_FILE = BASE_DIR / "env.json"

# ── Logging ───────────────────────────────────────────────────────────

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(LOG_DIR / "scheduler.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("scheduler")

# ── 設定載入 ──────────────────────────────────────────────────────────

TZ_TAIPEI = timezone(timedelta(hours=8))


def load_env() -> dict:
    """載入環境變數設定"""
    if ENV_FILE.exists():
        with open(ENV_FILE) as f:
            return json.load(f)
    return {}


ENV = load_env()


def get_env(key: str, default: str = "") -> str:
    return ENV.get(key, os.environ.get(key, default))


BOT_TOKEN = get_env("TELEGRAM_BOT_TOKEN")
CHAT_ID = get_env("TELEGRAM_CHAT_ID")
LOG_CHANNEL_ID = int(get_env("LOG_CHANNEL_ID", "-1003723094830"))

# ── Telegram 工具 ────────────────────────────────────────────────────


def send_telegram(text: str, chat_id: str = ""):
    """發送 Telegram 訊息"""
    if not BOT_TOKEN:
        return
    target = chat_id or CHAT_ID
    if not target:
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    for parse_mode in ("HTML", None):
        params = {"chat_id": target, "text": text}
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
            logger.error(f"Telegram error: {e}")
            return
        except Exception as e:
            logger.error(f"Telegram error: {e}")
            return


def send_to_log_channel(text: str):
    """發送到 BOT日誌頻道"""
    send_telegram(text, chat_id=str(LOG_CHANNEL_ID))


def now_taipei() -> str:
    return datetime.now(TZ_TAIPEI).strftime("%Y-%m-%d %H:%M:%S")


# ── 排程任務 ──────────────────────────────────────────────────────────


def run_script(name: str, script_path: Path, env_extra: dict = None):
    """執行 Python 腳本"""
    logger.info(f"[{name}] 開始")
    env = {**os.environ, **ENV}
    if env_extra:
        env.update(env_extra)

    try:
        r = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True, text=True, timeout=300,
            env=env, cwd=str(BASE_DIR),
        )
        if r.returncode == 0:
            logger.info(f"[{name}] 完成")
        else:
            logger.warning(f"[{name}] 失敗 (rc={r.returncode}): {r.stderr[-200:]}")
        if r.stdout.strip():
            logger.info(f"[{name}] {r.stdout.strip()[-200:]}")
    except subprocess.TimeoutExpired:
        logger.error(f"[{name}] Timeout")
    except Exception as e:
        logger.error(f"[{name}] Error: {e}")


def task_credentials_sync():
    """從 GDrive 拉取 Claude OAuth credentials"""
    pull_script = Path.home() / "scripts" / "ubuntu_pull_crend.sh"
    # Windows 版：用 rclone + 7z 直接拉
    try:
        from scripts.claude_oauth_sync import pull_credentials_now
        ok, msg = pull_credentials_now()
        logger.info(f"[credentials_sync] {'OK' if ok else 'FAIL'}: {msg[:100]}")
    except Exception as e:
        logger.error(f"[credentials_sync] {e}")


def task_token_refresh():
    """同步 Anthropic token 到 gateway"""
    run_script("token_refresh", SCRIPTS_DIR / "refresh_anthropic_token.py")


def task_auth_health_check():
    """檢查所有授權"""
    run_script("auth_health_check", SCRIPTS_DIR / "auth_health_check.py")


def task_bot_health_check():
    """檢查 @CurtisOpenClaw_bot"""
    run_script("bot_health_check", SCRIPTS_DIR / "bot_health_check.py")


def task_response_monitor():
    """掃描 OpenClaw 回應日誌"""
    run_script("response_monitor", SCRIPTS_DIR / "response_monitor.py")


def task_telegram_digest():
    """每日 Telegram 頻道整理"""
    env_extra = {
        "TELEGRAM_API_ID": get_env("TELEGRAM_API_ID"),
        "TELEGRAM_API_HASH": get_env("TELEGRAM_API_HASH"),
        "TELEGRAM_SESSION_NAME": get_env("TELEGRAM_SESSION_NAME", "xiaohong_user"),
        "TELETHON_SESSION_DIR": str(BASE_DIR),
        "NOTION_TELEGRAM_DB_ID": get_env("NOTION_TELEGRAM_DB_ID"),
        "GOOGLE_TOKEN_PATH": get_env("GOOGLE_TOKEN_PATH"),
        "GOOGLE_CREDENTIALS_PATH": get_env("GOOGLE_CREDENTIALS_PATH"),
        "GOOGLE_DRIVE_EPAPER_FOLDER_ID": get_env("GOOGLE_DRIVE_EPAPER_FOLDER_ID"),
    }
    run_script("telegram_digest", AGENTS_DIR / "telegram_channel" / "agent.py", env_extra)


def task_secretary_heartbeat():
    """發送小虹秘書心跳到日誌頻道"""
    epoch = int(time.time())
    now = now_taipei()
    text = f"heartbeat|curtisopenclaw|{now}|epoch={epoch}"
    send_to_log_channel(text)


def task_daily_health_report():
    """每日健檢報告"""
    import platform
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")

        msg = (
            f"<b>[小虹秘書] 每日健檢報告</b>\n"
            f"{now_taipei()}\n"
            f"平台: Windows ({platform.node()})\n\n"
            f"<b>系統:</b>\n"
            f"  CPU: {cpu}%\n"
            f"  RAM: {mem.percent}% ({mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB)\n"
            f"  Disk C: {disk.percent}% ({disk.used/(1024**3):.1f}/{disk.total/(1024**3):.1f} GB)\n\n"
            f"<b>排程器:</b> 運行中"
        )
        send_telegram(msg)
    except ImportError:
        send_telegram(f"<b>[小虹秘書] 每日健檢報告</b>\n{now_taipei()}\n排程器運行中 (psutil 未安裝)")


# ── 主排程器 ──────────────────────────────────────────────────────────


def main():
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
        from apscheduler.triggers.interval import IntervalTrigger
        from apscheduler.triggers.cron import CronTrigger
    except ImportError:
        logger.error("請安裝 APScheduler: pip install apscheduler")
        sys.exit(1)

    scheduler = BlockingScheduler(timezone="Asia/Taipei")

    # 1. credentials sync — 每 5 分鐘
    scheduler.add_job(task_credentials_sync, IntervalTrigger(minutes=5),
                      id="credentials_sync", name="Credentials Sync")

    # 2. token refresh — 每 4 小時
    scheduler.add_job(task_token_refresh, IntervalTrigger(hours=4),
                      id="token_refresh", name="Token Refresh")

    # 3. auth health check — 每 6 小時
    scheduler.add_job(task_auth_health_check, IntervalTrigger(hours=6),
                      id="auth_health_check", name="Auth Health Check")

    # 4. bot health check — 每 8 小時
    scheduler.add_job(task_bot_health_check, IntervalTrigger(hours=8),
                      id="bot_health_check", name="Bot Health Check")

    # 5. response monitor — 每 1 小時
    scheduler.add_job(task_response_monitor, IntervalTrigger(hours=1),
                      id="response_monitor", name="Response Monitor")

    # 6. telegram digest — 每日 10:00 UTC+8
    scheduler.add_job(task_telegram_digest, CronTrigger(hour=10, minute=0),
                      id="telegram_digest", name="Telegram Digest")

    # 7. secretary heartbeat — 每 2 分鐘
    scheduler.add_job(task_secretary_heartbeat, IntervalTrigger(minutes=2),
                      id="secretary_heartbeat", name="Secretary Heartbeat")

    # 8. daily health report — 每日 08:00 UTC+8
    scheduler.add_job(task_daily_health_report, CronTrigger(hour=8, minute=0),
                      id="daily_health_report", name="Daily Health Report")

    # 啟動通知
    send_telegram(
        f"<b>[小虹秘書] 排程器啟動</b>\n"
        f"時間: {now_taipei()}\n"
        f"平台: Windows\n"
        f"任務: {len(scheduler.get_jobs())} 個"
    )
    task_secretary_heartbeat()  # 立即發一次心跳

    logger.info(f"排程器啟動，共 {len(scheduler.get_jobs())} 個任務")
    for job in scheduler.get_jobs():
        logger.info(f"  {job.name}: {job.trigger}")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("排程器停止")
        send_telegram(f"[小虹秘書] 排程器已停止\n時間: {now_taipei()}")


if __name__ == "__main__":
    main()
