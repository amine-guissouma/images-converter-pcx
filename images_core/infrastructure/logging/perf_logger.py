import time
from functools import wraps
from typing import Callable, TypeVar, Optional
import inspect

from colorama import Fore, Style
from enum import Enum
from dataclasses import is_dataclass, asdict
from images_core.infrastructure.debug_print import color_text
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
def measure_perf(label: str, step: str, enabled_param_info: bool=False, enabled: Optional[bool] = None,):
    def decorator(func: Callable):

        @wraps(func)
        def wrapper(*args, **kwargs):
            # priorité au paramètre local
            is_enabled = ENABLE_PERF if enabled is None else enabled

            if not is_enabled:
                return func(*args, **kwargs)

            return measure(label, step, func,enabled_param_info, *args, **kwargs)

        return wrapper

    return decorator
# =========================================================
# MEASURE
# =========================================================
def measure(label: str, step: str, func: Callable[..., T],enabled_param_info:bool=False, *args, **kwargs) -> T:
    if not ENABLE_PERF:
        return func(*args, **kwargs)


    start = time.perf_counter()

    success = True
    error = ""
    try:
        result = func(*args, **kwargs)
        return result

    except Exception as e:
        success = False
        error = f"{type(e).__name__}: {e}"
        raise  #  relance EXACTEMENT la même exception

    finally:

        end = time.perf_counter()
        duration_ms = (end - start) * 1000

        line = format_text(step, label, duration_ms, success, error)

        if ENABLE_PRINT_PERF:
            print(line)
            if enabled_param_info:
                param = format_para_info(func, args, kwargs)
                print(param)

        if ENABLE_FILE_LOG_PERF:
            write_log(LOG_FILE, line)




IGNORE_ATTRS = {
    "__module__",
    "__dict__",
    "__weakref__",
    "__doc__",
}


def format_para_info(func, args: tuple, kwargs: dict, max_depth: int = 2, max_value_length: int = 100) -> str:
    """ Affiche les paramètres sous forme d'arborescence lisible."""

    try:
        lines = [color_text(" no params ", Fore.GREEN)] if len(args)==0 and len(kwargs)==0 else [f"{color_text("params", Fore.GREEN)} :"]

        # ---------------- SIGNATURE ----------------
        try:
            sig = inspect.signature(func)
            param_names = list(sig.parameters.keys())
        except Exception:
            param_names = []

        def truncate(value: str) -> str:
            truncated_ = color_text("...(truncated)", Fore.RED)
            return value[:max_value_length] + truncated_ if len(value) > max_value_length else value

        def is_simple(v):
            return isinstance(v, (str, int, float, bool, type(None)))

        def format_value(v, depth):
            indent = "  │   " * depth

            # -------- ENUM --------
            color = Fore.LIGHTWHITE_EX
            if isinstance(v, Enum):
                return color_text(f"{type(v).__name__}.{v.name}", color)

            # -------- BYTES --------
            if isinstance(v, (bytes, bytearray)):
                return color_text("<bytes>", color)

            # -------- FUNCTION / METHOD --------
            if callable(v):
                try:
                    name = getattr(v, "__name__", type(v).__name__)
                    return color_text(f"<function {name}>", color)

                except Exception:
                    return color_text("<function>", color)

            # -------- SIMPLE --------
            if is_simple(v):
                return color_text(truncate(repr(v)), color)

            # -------- DATACLASS --------
            if is_dataclass(v):

                if depth >= max_depth:
                    return color_text(f"<{type(v).__name__}>", color)

                obj_lines = [color_text(f"<{type(v).__name__}>", color)]
                for i, (name, val) in enumerate(asdict(v).items()):
                    is_last = i < len(v.__dict__) - 1
                    format_object_value(color, depth, indent, is_last, name, obj_lines, val)

                return "\n".join(obj_lines)

            # -------- OBJECT --------
            if hasattr(v, "__dict__"):

                if depth >= max_depth:
                    return color_text(f"<{type(v).__name__} INSTANCE>", color)

                attrs = vars(v)
                obj_lines = [color_text(f"<{type(v).__name__} INSTANCE>", color)]

                for i, (name, val) in enumerate(attrs.items()):
                    is_last = i < len(attrs) - 1
                    format_object_value(color, depth, indent, is_last, name, obj_lines, val)

                return "\n".join(obj_lines)

            return truncate(repr(v))

        def format_object_value(color: str, depth, indent:  str , is_last: bool, name: str,
                                obj_lines: list[str], val):
            prefix = "├──->" if is_last else "└──->"
            val_str = truncate(str(format_value(val, depth + 1)))
            val_str = color_text(val_str, color)
            name = color_text(name, Fore.BLUE)
            obj_lines.append(f"{indent}{prefix} {name} = {val_str}")

        def format_arg_kwarg(format_value: Callable[..., str], i: int, is_last: bool, lines: list[str], name, size: int,val):
            name = color_text(name, Fore.LIGHTBLUE_EX)
            val = format_value(val, 0)

            prefix = "    └──->" if is_last else "    ├──->"

            if "\n" in val:
                lines.append(f"  {prefix} {name} = {val.splitlines()[0]}")
                sub_prefix = f" " if i == size - 1 else f"│"
                for sub in val.splitlines()[1:]:
                    lines.append(f"      {sub_prefix}       {sub}")
                if not i == size - 1 :
                    lines.append(f"      {sub_prefix}")

            else:
                lines.append(f"  {prefix} {name} = {val}")

        # ---------------- ARGS -> NOMS ----------------
        for i, val in enumerate(args):
            name = param_names[i] if i < len(param_names) else f"arg{i}"
            size = len(args)
            is_last = i == len(args) - 1 and len(kwargs) == 0

            format_arg_kwarg(format_value, i, is_last, lines, name, size, val)

        # ---------------- KWARGS ----------------
        for i, (name, val) in enumerate(kwargs.items()):
            size = len(kwargs)
            is_last = i == len(kwargs) - 1

            format_arg_kwarg(format_value, i, is_last, lines, name, size, val)

        total = "\n".join(lines)
        return f"{total}\n"

    except Exception:
        return "params: <unprintable>"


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