"""Demo script for cli-dash -- run with ``python -m cli_dash``."""

from __future__ import annotations

import math
import random
import sys
import time

from cli_dash.dashboard import Dashboard
from cli_dash.progress import ProgressBar, track
from cli_dash.widgets import Counter, Gauge, Sparkline, StatusText, Timer


def demo_progress_bar() -> None:
    """Show a standalone progress bar wrapping a range."""
    print("\n=== ProgressBar Demo ===\n")
    total = 80
    bar = ProgressBar(total, width=30, unit="file")
    for _ in range(total):
        time.sleep(0.03)
        bar.update(1)
    bar.finish()


def demo_track() -> None:
    """Show the ``track()`` convenience wrapper."""
    print("\n=== track() Demo ===\n")
    items = list(range(60))
    for _ in track(items, width=30, unit="img"):
        time.sleep(0.04)


def demo_dashboard() -> None:
    """Show a multi-widget dashboard updating in real time."""
    print("\n=== Dashboard Demo ===\n")
    time.sleep(0.5)

    requests = Counter("Requests", initial=0)
    errors = Counter("Errors", initial=0)
    timer = Timer("Uptime")
    cpu = Gauge("CPU", bar_width=20)
    mem = Gauge("Memory", bar_width=20)
    status = StatusText("Phase", "warming up")
    spark = Sparkline("RPS", maxlen=30)

    dash = Dashboard(
        rows=[
            [requests, errors, timer],
            [cpu, mem],
            [spark, status],
        ],
        fps=10,
    )

    phases = ["warming up", "processing", "indexing", "finalizing"]

    with dash:
        for i in range(200):
            requests.increment(random.randint(1, 5))
            if random.random() < 0.05:
                errors.increment()

            cpu.set(40 + 30 * math.sin(i * 0.08) + random.uniform(-5, 5))
            mem.set(min(95, 30 + i * 0.25 + random.uniform(-2, 2)))

            spark.push(random.uniform(50, 150))
            status.set(phases[min(i // 50, len(phases) - 1)])

            time.sleep(0.05)

    print()


def main() -> None:
    print("cli-dash demo")
    print("=" * 40)
    try:
        demo_progress_bar()
        demo_track()
        demo_dashboard()
    except KeyboardInterrupt:
        print("\n\nInterrupted.")
        sys.exit(0)
    print("\nDone!")


if __name__ == "__main__":
    main()
