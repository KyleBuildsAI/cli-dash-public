"""Dashboard: multi-panel real-time terminal display with threaded rendering."""

from __future__ import annotations

import signal
import sys
import threading
import time
from typing import Sequence

from cli_dash.utils import (
    clear_line,
    get_terminal_size,
    hide_cursor,
    move_up,
    show_cursor,
)
from cli_dash.widgets import _BaseWidget


class Dashboard:
    """A terminal dashboard that renders rows of widgets at a configurable FPS.

    Parameters
    ----------
    rows : list[list[widget]]
        A 2-D layout. Each inner list is one row; widgets in the same row are
        rendered side-by-side, sharing the available terminal width equally.
    fps : float
        Target refresh rate (frames per second). Default ``10``.
    file
        Output stream (default ``sys.stderr``).

    Usage::

        from cli_dash import Dashboard, Counter, Timer, Gauge

        counter = Counter("Requests")
        timer = Timer("Uptime")
        gauge = Gauge("CPU", bar_width=25)

        dash = Dashboard(rows=[[counter, timer], [gauge]], fps=8)
        dash.start()
        try:
            for i in range(1000):
                counter.increment()
                gauge.set(i % 100)
                time.sleep(0.05)
        finally:
            dash.stop()
    """

    def __init__(
        self,
        rows: Sequence[Sequence[_BaseWidget]],
        *,
        fps: float = 10.0,
        file=None,
    ) -> None:
        self.rows = rows
        self.fps = max(0.5, fps)
        self.file = file or sys.stderr

        self._running = False
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self._lines_printed = 0
        self._cols = 80
        self._handle_resize()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Start the background rendering thread."""
        if self._running:
            return
        self._running = True
        self._install_resize_handler()
        self.file.write(hide_cursor())
        self.file.flush()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the background rendering thread and restore the cursor."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None
        self._render_once()  # final frame
        self.file.write("\n" + show_cursor())
        self.file.flush()

    def __enter__(self) -> "Dashboard":
        self.start()
        return self

    def __exit__(self, *exc) -> None:
        self.stop()

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def _loop(self) -> None:
        interval = 1.0 / self.fps
        while self._running:
            self._render_once()
            time.sleep(interval)

    def _render_once(self) -> None:
        with self._lock:
            cols = self._cols
            lines: list[str] = []

            # Build separator
            sep = "\u2500" * cols

            lines.append(sep)
            for row_widgets in self.rows:
                if not row_widgets:
                    continue
                n = len(row_widgets)
                # Divide width among widgets, accounting for separators
                cell_width = max(10, (cols - (n - 1)) // n)
                parts = []
                for widget in row_widgets:
                    parts.append(widget.render(cell_width))
                lines.append(" ".join(parts))
            lines.append(sep)

            # Move cursor back to overwrite previous frame
            buf: list[str] = []
            if self._lines_printed > 0:
                buf.append(move_up(self._lines_printed))

            for line in lines:
                buf.append(clear_line() + line[:cols])
                buf.append("\n")

            # Remove trailing newline so the cursor sits on the last line
            if buf and buf[-1] == "\n":
                buf.pop()

            self._lines_printed = len(lines)
            self.file.write("".join(buf))
            self.file.flush()

    # ------------------------------------------------------------------
    # Terminal resize
    # ------------------------------------------------------------------

    def _handle_resize(self) -> None:
        self._cols, _ = get_terminal_size()

    def _install_resize_handler(self) -> None:
        try:
            original = signal.getsignal(signal.SIGWINCH)

            def _on_resize(signum, frame):
                self._handle_resize()
                if callable(original) and original not in (
                    signal.SIG_DFL,
                    signal.SIG_IGN,
                ):
                    original(signum, frame)

            signal.signal(signal.SIGWINCH, _on_resize)
        except (OSError, AttributeError, ValueError):
            # SIGWINCH not available (Windows) or not main thread
            pass
