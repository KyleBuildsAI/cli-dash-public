"""Utility helpers for terminal rendering and value formatting."""

import os
import sys


# ---------------------------------------------------------------------------
# ANSI escape helpers
# ---------------------------------------------------------------------------

ESC = "\033["

def clear_line() -> str:
    """Return ANSI sequence to clear the current line."""
    return f"{ESC}2K\r"

def move_up(n: int = 1) -> str:
    """Return ANSI sequence to move cursor up *n* lines."""
    return f"{ESC}{n}A" if n > 0 else ""

def move_down(n: int = 1) -> str:
    """Return ANSI sequence to move cursor down *n* lines."""
    return f"{ESC}{n}B" if n > 0 else ""

def move_to_col(col: int = 0) -> str:
    """Return ANSI sequence to move cursor to column *col*."""
    return f"{ESC}{col}G"

def hide_cursor() -> str:
    return f"{ESC}?25l"

def show_cursor() -> str:
    return f"{ESC}?25h"

def save_cursor() -> str:
    return f"{ESC}s"

def restore_cursor() -> str:
    return f"{ESC}u"


# ---------------------------------------------------------------------------
# Terminal size
# ---------------------------------------------------------------------------

def get_terminal_size(fallback: tuple[int, int] = (80, 24)) -> tuple[int, int]:
    """Return (columns, rows) of the terminal, with a safe fallback."""
    try:
        size = os.get_terminal_size(sys.__stdout__.fileno())
        return size.columns, size.lines
    except (AttributeError, ValueError, OSError):
        try:
            size = os.get_terminal_size()
            return size.columns, size.lines
        except (AttributeError, ValueError, OSError):
            return fallback


# ---------------------------------------------------------------------------
# Number / byte / duration formatting
# ---------------------------------------------------------------------------

def format_number(value: float) -> str:
    """Format a number with SI suffixes (1.2K, 3.4M, etc.)."""
    if abs(value) < 1_000:
        return f"{value:,.0f}" if value == int(value) else f"{value:,.1f}"
    for suffix in ("K", "M", "G", "T", "P"):
        value /= 1_000
        if abs(value) < 1_000:
            return f"{value:.1f}{suffix}"
    return f"{value:.1f}E"


def format_bytes(n: float) -> str:
    """Format a byte count into a human-readable string."""
    if abs(n) < 1_024:
        return f"{n:.0f} B"
    for suffix in ("KiB", "MiB", "GiB", "TiB", "PiB"):
        n /= 1_024
        if abs(n) < 1_024:
            return f"{n:.1f} {suffix}"
    return f"{n:.1f} EiB"


def format_duration(seconds: float) -> str:
    """Format seconds into a concise human-readable duration.

    Examples: "0s", "12s", "3m24s", "1h05m", "2d04h".
    """
    if seconds < 0:
        return "-" + format_duration(-seconds)
    if seconds < 60:
        return f"{int(seconds)}s"
    minutes, secs = divmod(int(seconds), 60)
    if minutes < 60:
        return f"{minutes}m{secs:02d}s"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours}h{minutes:02d}m"
    days, hours = divmod(hours, 24)
    return f"{days}d{hours:02d}h"
