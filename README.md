# cli-dash

AI-assisted prototype &middot; Use a Python virtual environment for setup.

Beautiful ASCII progress bars and real-time terminal dashboards for Python scripts -- zero dependencies.

## Features

- **ProgressBar** -- configurable width, bar characters, percentage, ETA with exponential smoothing, throughput display
- **Dashboard** -- multiple panels rendered in rows with threaded background updates at configurable FPS
- **Widgets** -- Counter, Timer, Sparkline, StatusText, Gauge
- **track()** -- one-liner iterable wrapper (like `tqdm` but with no dependencies)
- **Zero dependencies** -- pure Python stdlib only
- **Terminal resize handling** -- adapts to window changes via SIGWINCH

## Installation

```bash
git clone https://github.com/KyleBuildsAI/cli-dash-public.git
cd cli-dash-public
pip install .
```

## Quick Start

### Progress Bar

```python
from cli_dash import ProgressBar

bar = ProgressBar(total=1000, width=30, unit="file")
for item in work_items:
    process(item)
    bar.update(1)
bar.finish()
```

### track() Wrapper

```python
from cli_dash import track

for item in track(range(500), unit="img"):
    process(item)
```

### Dashboard

```python
from cli_dash import Dashboard, Counter, Timer, Gauge, Sparkline, StatusText

requests = Counter("Requests")
timer = Timer("Uptime")
cpu = Gauge("CPU", bar_width=25)
rps = Sparkline("RPS", maxlen=30)
status = StatusText("Phase", "starting")

dash = Dashboard(
    rows=[
        [requests, timer],
        [cpu, status],
        [rps],
    ],
    fps=10,
)

with dash:
    for i in range(1000):
        requests.increment()
        cpu.set(get_cpu_usage())
        rps.push(current_rps())
        status.set("processing" if i < 900 else "finalizing")
        time.sleep(0.05)
```

## Widgets

| Widget | Description |
|---|---|
| `ProgressBar` | Configurable bar with ETA, throughput, percentage |
| `Counter` | Numeric counter with increment/decrement |
| `Timer` | Elapsed time display with start/stop/reset |
| `Sparkline` | Rolling ASCII sparkline chart (last N values) |
| `StatusText` | Simple key-value text display |
| `Gauge` | Single value 0-100 rendered as an ASCII bar |

## Utilities

The `cli_dash.utils` module provides:

- `format_duration(seconds)` -- e.g. `"3m24s"`, `"1h05m"`
- `format_bytes(n)` -- e.g. `"1.5 GiB"`, `"842.0 KiB"`
- `format_number(value)` -- e.g. `"1.2K"`, `"3.4M"`
- `get_terminal_size()` -- safe wrapper around `os.get_terminal_size()`
- ANSI escape helpers: `clear_line()`, `move_up()`, `hide_cursor()`, `show_cursor()`

## Demo

Run the built-in demo:

```bash
python -m cli_dash
```

## Requirements

- Python >= 3.9
- No external dependencies

## License

MIT
