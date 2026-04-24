import time
from functools import wraps
from typing import Callable, TypeVar, Optional

from colorama import Fore, Style

from images_core.infrastructure.logging.perf_config import (
    ENABLE_PRINT_PERF,
    ENABLE_FILE_LOG_PERF,
    ENABLE_PERF,
    PERF_LOG_DIR
)

from images_core.infrastructure.logging.perf_writer import (
    create_log_file,
    write_log
)

T = TypeVar("T")


# =========================================================
# INIT LOG FILE (PERF DIR INJECTED)
# =========================================================
LOG_FILE = create_log_file(PERF_LOG_DIR)

# =========================================================
# DECORATOR
# =========================================================
def measure_perf(label: str, step: str, enabled: Optional[bool] = None):
    def decorator(func: Callable):

        @wraps(func)
        def wrapper(*args, **kwargs):
            # priorité au paramètre local
            is_enabled = ENABLE_PERF if enabled is None else enabled

            if not is_enabled:
                return func(*args, **kwargs)

            return measure(label, step, lambda: func(*args, **kwargs))

        return wrapper

    return decorator
# =========================================================
# MEASURE
# =========================================================
def measure(label: str, step: str, func: Callable[[], T]) -> T:
    if not ENABLE_PERF:
        return func()

    start = time.perf_counter()

    try:
        result = func()

    except Exception as e:
        end = time.perf_counter()
        duration_ms = (end - start) * 1000

        line = format_text(step, label, duration_ms, False, str(e))

        if ENABLE_PRINT_PERF:
            print(line)

        if ENABLE_FILE_LOG_PERF:
            write_log(LOG_FILE, line)

        raise  # ✅ relance EXACTEMENT la même exception

    end = time.perf_counter()
    duration_ms = (end - start) * 1000

    line = format_text(step, label, duration_ms, True, "")

    if ENABLE_PRINT_PERF:
        print(line)

    if ENABLE_FILE_LOG_PERF:
        write_log(LOG_FILE, line)

    return result

# =========================================================
# FORMATTER
# =========================================================
def format_text(step: str, label: str, duration: float, success: bool, error: str) -> str:
    step_f = format_info(step.capitalize())
    perf = format_info("PERF")

    arrow = f"{Fore.LIGHTGREEN_EX}→{Style.RESET_ALL}"
    value = f"{Fore.LIGHTWHITE_EX}{duration:.2f}{Style.RESET_ALL} ms"

    status = (
        f"{Fore.LIGHTGREEN_EX}OK{Style.RESET_ALL}"
        if success
        else f"{Fore.RED} FAIL → {Style.RESET_ALL} {error}"
    )

    return f"{perf} {step_f} {label} {arrow} {value} {status}"


# =========================================================
# STYLE
# =========================================================
def format_info(text: str) -> str:
    value = f"{Fore.LIGHTYELLOW_EX}{text}{Style.RESET_ALL}"
    return f"{Fore.LIGHTGREEN_EX}[{Style.RESET_ALL} {value} {Fore.LIGHTGREEN_EX}]{Style.RESET_ALL}"