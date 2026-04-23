from datetime import datetime
from pathlib import Path
import re

from images_core.infrastructure.logging.perf_config import MAX_LOG_FILES_PERF


# =========================================================
# CLEAN OLD LOGS
# =========================================================
def cleanup_logs(log_dir: Path):
    logs = sorted(
        log_dir.glob("perf_logs_*.log"),
        key=lambda f: f.stat().st_mtime
    )

    if len(logs) <= MAX_LOG_FILES_PERF:
        return

    for old_file in logs[:-MAX_LOG_FILES_PERF]:
        try:
            old_file.unlink()
        except Exception:
            pass


# =========================================================
# CREATE FILE
# =========================================================
def create_log_file(log_dir: Path) -> Path:
    log_dir.mkdir(parents=True, exist_ok=True)

    cleanup_logs(log_dir)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_file = log_dir / f"perf_logs_{timestamp}.log"

    with open(log_file, "w", encoding="utf-8") as f:
        f.write(f"==== PERF RUN {timestamp} ====\n")

    return log_file


# =========================================================
# WRITE LOG
# =========================================================
def write_log(log_file: Path, message: str):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    clean_message = strip_ansi(message)

    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{timestamp} {clean_message}\n")


# =========================================================
# ANSI CLEANER
# =========================================================
def strip_ansi(text: str) -> str:
    ansi_escape = re.compile(r"\x1B\[[0-?]*[ -/]*[@-~]")
    return ansi_escape.sub("", text)