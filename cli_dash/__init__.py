"""cli-dash: Beautiful ASCII progress bars and real-time terminal dashboards."""

__version__ = "0.1.0"

from cli_dash.progress import ProgressBar, track
from cli_dash.dashboard import Dashboard
from cli_dash.widgets import Counter, Timer, Sparkline, StatusText, Gauge

__all__ = [
    "ProgressBar",
    "Dashboard",
    "track",
    "Counter",
    "Timer",
    "Sparkline",
    "StatusText",
    "Gauge",
]
