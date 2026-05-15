"""Claude OAuth credentials 同步 helper (跨平台版)

從 Google Drive 拉取加密的 credentials.json，解壓後寫入 ~/.claude/.credentials.json。
"""

import hashlib
import json
import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

logger = logging.getLogger("claude_oauth_sync")

def _find_rclone() -> str:
    """找到 rclone 執行檔"""
    import glob
    p = shutil.which("rclone")
    if p:
        return p
    # winget 安裝路徑
    pattern = os.path.expandvars(
        r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Rclone*\rclone*\rclone.exe"
    )
    matches = glob.glob(pattern)
    if matches:
        return matches[0]
    return "rclone"


RCLONE_CMD = _find_rclone()
RCLONE_REMOTE = "gdrive"
REMOTE_PATH = f"{RCLONE_REMOTE}:claudeworkspace/oauth/crend.zip"
PASSWORD = "claudeoauth"
TARGET_DIR = Path.home() / ".claude"
TARGET_FILE = TARGET_DIR / ".credentials.json"
LOG_FILE = TARGET_DIR / "oauth_sync.log"


def _log(msg: str):
    from datetime import datetime
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    logger.info(msg)
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass



def pull_credentials_now() -> tuple[bool, str]:
    """從 GDrive 拉取最新 credentials，回傳 (成功, 訊息)"""
    tmp_dir = Path(tempfile.gettempdir()) / "claude_oauth_sync"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    zip_path = tmp_dir / "crend.zip"

    # 1. MD5 比對，決定是否需要下載
    need_download = True
    if zip_path.exists():
        try:
            r = subprocess.run(
                [RCLONE_CMD, "hashsum", "md5", REMOTE_PATH],
                capture_output=True, text=True, timeout=30,
            )
            if r.returncode == 0:
                remote_hash = r.stdout.strip().split()[0]
                local_hash = hashlib.md5(zip_path.read_bytes()).hexdigest()
                if remote_hash == local_hash:
                    need_download = False
        except Exception:
            pass

    # 2. 下載
    if need_download:
        try:
            r = subprocess.run(
                [RCLONE_CMD, "copyto", REMOTE_PATH, str(zip_path),
                 "--retries", "3", "--low-level-retries", "5"],
                capture_output=True, text=True, timeout=60,
            )
            if r.returncode != 0:
                msg = f"rclone fail: {r.stderr[:200]}"
                _log(f"FAIL {msg}")
                return False, msg
        except Exception as e:
            _log(f"FAIL rclone error: {e}")
            return False, str(e)

    # 3. 解壓（使用 pyzipper 支援 AES-256）
    try:
        import pyzipper
        with pyzipper.AESZipFile(str(zip_path), 'r') as z:
            z.setpassword(PASSWORD.encode())
            names = z.namelist()
            cred_name = next((n for n in names if "credentials.json" in n), None)
            if not cred_name:
                _log("FAIL no credentials.json in zip")
                return False, "no credentials.json in zip"
            extracted_data = z.read(cred_name)
    except Exception as e:
        _log(f"FAIL unzip: {e}")
        return False, f"unzip error: {e}"

    # 4. 比對
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    if TARGET_FILE.exists() and TARGET_FILE.read_bytes() == extracted_data:
        _log("OK identical")
        return True, "identical"

    # 5. 更新
    new_file = TARGET_FILE.with_suffix(".new")
    new_file.write_bytes(extracted_data)
    new_file.replace(TARGET_FILE)
    _log(f"OK updated {TARGET_FILE}")
    return True, "updated"
