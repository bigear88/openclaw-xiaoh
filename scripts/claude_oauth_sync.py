"""Claude OAuth credentials 同步 helper

從 Google Drive 拉取最新加密的 credentials.json 到 ~/.claude/.credentials.json
供其他腳本在 Anthropic 401/403 時呼叫。
"""

import logging
import os
import subprocess

PULL_SCRIPT = os.path.expanduser("~/scripts/ubuntu_pull_crend.sh")

logger = logging.getLogger("claude_oauth_sync")


def pull_credentials_now() -> tuple[bool, str]:
    """執行 pull 腳本，回傳 (成功, 輸出摘要)"""
    if not os.path.exists(PULL_SCRIPT):
        return False, f"Pull script not found: {PULL_SCRIPT}"
    try:
        p = subprocess.run(
            ["bash", PULL_SCRIPT],
            capture_output=True, text=True, timeout=60,
        )
        output = (p.stdout + p.stderr).strip()
        return (p.returncode == 0, output[-500:])
    except subprocess.TimeoutExpired:
        return False, "pull timeout (60s)"
    except Exception as e:
        return False, str(e)
