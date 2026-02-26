"""ProgressBar with ETA, throughput, and iterable wrapping."""

from __future__ import annotations

import sys
import time
from typing import Iterable, Iterator, TypeVar

from cli_dash.utils import (
    clear_line,
    format_duration,
    format_number,
    get_terminal_size,
)

T = TypeVar("T")

# Default bar characters
_FILL = "\u2588"   # full block
_EMPTY = "\u2591"  # light shade


class ProgressBar:
    """A configurable terminal progress bar with ETA and throughput.

    Parameters
    ----------
    total : int
        Total number of items.
    width : int
        Character width of the bar portion (default 40).
    fill_char / empty_char : str
        Characters used for the filled / empty sections.
    show_percent : bool
        Display percentage next to the bar.
    show_eta : bool
        Display estimated time remaining.
    show_throughput : bool
        Display items per second.
    unit : str
        Label for throughput (e.g. "it", "img", "B").
    smoothing : float
        Exponential smoothing factor for ETA (0-1, higher = more recent).
    file
        Output stream (default ``sys.stderr``).
    """

    def __init__(
        self,
        total: int,
        *,
        width: int = 40,
        fill_char: str = _FILL,
        empty_char: str = _EMPTY,
        show_percent: bool = True,
        show_eta: bool = True,
        show_throughput: bool = True,
        unit: str = "it",
        smoothing: float = 0.3,
        file=None,
    ) -> None:
        self.total = total
        self.width = width
        self.fill_char = fill_char
        self.empty_char = empty_char
        self.show_percent = show_percent
        self.show_eta = show_eta
        self.show_throughput = show_throughput
        self.unit = unit
        self.smoothing = smoothing
        self.file = file or sys.stderr

        self._completed: int = 0
        self._start_time: float = time.monotonic()
        self._last_time: float = self._start_time
        self._smoothed_rate: float | None = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def completed(self) -> int:
        return self._completed

    @property
    def elapsed(self) -> float:
        return time.monotonic() - self._start_time

    def update(self, n: int = 1) -> None:
        """Advance the progress bar by *n* items and redraw."""
        now = time.monotonic()
        dt = now - self._last_time
        if dt > 0 and n > 0:
            instant_rate = n / dt
            if self._smoothed_rate is None:
                self._smoothed_rate = instant_rate
            else:
                alpha = self.smoothing
                self._smoothed_rate = alpha * instant_rate + (1 - alpha) * self._smoothed_rate
        self._last_time = now
        self._completed = min(self._completed + n, self.total)
        self._render()

    def iterate(self, iterable: Iterable[T]) -> Iterator[T]:
        """Wrap an iterable, advancing the bar on each iteration."""
        for item in iterable:
            yield item
            self.update(1)

    def finish(self) -> None:
        """Mark the bar as complete and print a final newline."""
        self._completed = self.total
        self._render()
        self.file.write("\n")
        self.file.flush()

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def _render(self) -> None:
        cols, _ = get_terminal_size()
        line = self._format_bar(cols)
        self.file.write(clear_line() + line)
        self.file.flush()

    def _format_bar(self, max_width: int) -> str:
        frac = self._completed / self.total if self.total > 0 else 0.0
        filled = int(self.width * frac)
        bar = self.fill_char * filled + self.empty_char * (self.width - filled)

        parts: list[str] = []

        # Counter
        parts.append(f"{format_number(self._completed)}/{format_number(self.total)}")

        # Bar
        parts.append(f"|{bar}|")

        # Percentage
        if self.show_percent:
            parts.append(f"{frac * 100:5.1f}%")

        # Throughput
        if self.show_throughput and self._smoothed_rate is not None:
            parts.append(f"{format_number(self._smoothed_rate)} {self.unit}/s")

        # ETA
        if self.show_eta:
            remaining = self.total - self._completed
            if self._smoothed_rate and self._smoothed_rate > 0:
                eta_secs = remaining / self._smoothed_rate
                parts.append(f"ETA {format_duration(eta_secs)}")
            else:
                parts.append("ETA --")

        # Elapsed
        parts.append(f"[{format_duration(self.elapsed)}]")

        line = " ".join(parts)
        if len(line) > max_width:
            line = line[:max_width]
        return line


# ------------------------------------------------------------------
# Convenience wrapper
# ------------------------------------------------------------------

def track(
    iterable: Iterable[T],
    total: int | None = None,
    **kwargs,
) -> Iterator[T]:
    """Wrap *iterable* with a progress bar, yielding items as they come.

    If *total* is ``None``, ``len(iterable)`` is tried first.

    Extra *kwargs* are forwarded to :class:`ProgressBar`.
    """
    if total is None:
        total = len(iterable)  # type: ignore[arg-type]
    bar = ProgressBar(total, **kwargs)
    try:
        for item in bar.iterate(iterable):
            yield item
    finally:
        bar.finish()
