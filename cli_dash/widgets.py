"""Dashboard widget classes: Counter, Timer, Sparkline, StatusText, Gauge."""

from __future__ import annotations

import time

from cli_dash.utils import format_duration, format_number

# Sparkline bar characters ordered by height (eighth-blocks)
_SPARK_CHARS = " \u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588"


class _BaseWidget:
    """Common base for all widgets."""

    def __init__(self, label: str = "") -> None:
        self.label = label

    def render(self, width: int) -> str:  # pragma: no cover
        raise NotImplementedError


class Counter(_BaseWidget):
    """Simple numeric counter widget.

    Usage::

        c = Counter("Requests")
        c.increment()
        c.increment(5)
    """

    def __init__(self, label: str = "Counter", initial: int = 0) -> None:
        super().__init__(label)
        self.value: int = initial

    def increment(self, n: int = 1) -> None:
        self.value += n

    def decrement(self, n: int = 1) -> None:
        self.value -= n

    def set(self, value: int) -> None:
        self.value = value

    def render(self, width: int) -> str:
        text = f"{self.label}: {format_number(self.value)}"
        return text[:width].ljust(width)


class Timer(_BaseWidget):
    """Elapsed-time widget that starts on creation (or manually).

    Usage::

        t = Timer("Uptime")
        # ... later ...
        print(t.render(40))  # "Uptime: 3m24s"
    """

    def __init__(self, label: str = "Elapsed", autostart: bool = True) -> None:
        super().__init__(label)
        self._start: float | None = time.monotonic() if autostart else None
        self._stopped: float | None = None

    def start(self) -> None:
        self._start = time.monotonic()
        self._stopped = None

    def stop(self) -> None:
        if self._start is not None and self._stopped is None:
            self._stopped = time.monotonic()

    def reset(self) -> None:
        self._start = time.monotonic()
        self._stopped = None

    @property
    def elapsed(self) -> float:
        if self._start is None:
            return 0.0
        end = self._stopped if self._stopped is not None else time.monotonic()
        return end - self._start

    def render(self, width: int) -> str:
        text = f"{self.label}: {format_duration(self.elapsed)}"
        return text[:width].ljust(width)


class Sparkline(_BaseWidget):
    """Rolling sparkline that displays the last *maxlen* values as ASCII bars.

    Usage::

        spark = Sparkline("CPU", maxlen=20)
        spark.push(42.5)
        spark.push(78.0)
    """

    def __init__(self, label: str = "Spark", maxlen: int = 20) -> None:
        super().__init__(label)
        self.maxlen = maxlen
        self._values: list[float] = []

    def push(self, value: float) -> None:
        self._values.append(value)
        if len(self._values) > self.maxlen:
            self._values = self._values[-self.maxlen:]

    def clear(self) -> None:
        self._values.clear()

    def render(self, width: int) -> str:
        prefix = f"{self.label}: "
        available = width - len(prefix)
        if available < 1 or not self._values:
            return (prefix + "---")[:width].ljust(width)

        vals = self._values[-available:]
        lo = min(vals)
        hi = max(vals)
        span = hi - lo if hi != lo else 1.0
        chars = []
        for v in vals:
            idx = int((v - lo) / span * (len(_SPARK_CHARS) - 1))
            idx = max(0, min(idx, len(_SPARK_CHARS) - 1))
            chars.append(_SPARK_CHARS[idx])

        text = prefix + "".join(chars)
        return text[:width].ljust(width)


class StatusText(_BaseWidget):
    """Simple text status widget.

    Usage::

        st = StatusText("Status", "idle")
        st.set("processing")
    """

    def __init__(self, label: str = "Status", text: str = "") -> None:
        super().__init__(label)
        self.text = text

    def set(self, text: str) -> None:
        self.text = text

    def render(self, width: int) -> str:
        text = f"{self.label}: {self.text}"
        return text[:width].ljust(width)


class Gauge(_BaseWidget):
    """Single-value gauge rendered as an ASCII bar (0-100).

    Usage::

        g = Gauge("Memory", width=30)
        g.set(73.5)
    """

    FILL = "\u2588"
    EMPTY = "\u2591"

    def __init__(
        self,
        label: str = "Gauge",
        bar_width: int = 20,
        value: float = 0.0,
    ) -> None:
        super().__init__(label)
        self.bar_width = bar_width
        self.value = max(0.0, min(100.0, value))

    def set(self, value: float) -> None:
        self.value = max(0.0, min(100.0, value))

    def render(self, width: int) -> str:
        frac = self.value / 100.0
        filled = int(self.bar_width * frac)
        bar = self.FILL * filled + self.EMPTY * (self.bar_width - filled)
        text = f"{self.label}: |{bar}| {self.value:5.1f}%"
        return text[:width].ljust(width)
