"""T34: US margin debt and deleveraging (ClearValue, Not Shanghao).

The editable source and calculation mapping is the top-level margin_debt block of config/indicators.yaml.
All derived values are descriptive indicators; none is a trading signal or an automated alert.
"""
from __future__ import annotations

import calendar
import logging
import math
import os
from contextvars import ContextVar
from datetime import date
from pathlib import Path

log = logging.getLogger("margin_debt")
config_dir_override: ContextVar = ContextVar("margin_debt_config_dir", default=None)
_cache: dict = {}

OUTPUTS = [
    "margin_debt_yoy", "margin_equity_yoy", "margin_growth_gap",
    "margin_debt_dd", "margin_debt_credit_ratio",
]
HEADERS = ("debt_header", "cash_credit_header", "margin_credit_header")


class ConfigError(ValueError):
    """The margin-debt configuration is missing, undecided or invalid."""


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def month_index(d: str) -> int:
    """Convert YYYY-MM or YYYY-MM-DD to a consecutive month number."""
    y, m = int(d[:4]), int(d[5:7])
    if not 1 <= m <= 12:
        raise ValueError(f"invalid month: {d!r}")
    return y * 12 + m - 1


def validate(cfg) -> dict:
    """Validate configuration; stop with a clear error rather than assuming a missing rule."""
    def fail(msg):
        raise ConfigError("config/indicators.yaml margin_debt: " + msg)

    if not isinstance(cfg, dict):
        fail("missing mapping")
    for k in ("url", "month_header", *HEADERS, "debt_series", "credit_series", "equity_series",
              "separate_credit_from", "peak_basis"):
        if not isinstance(cfg.get(k), str) or not cfg[k].strip():
            fail(f"{k} must be set")
    if not cfg["url"].startswith("https://"):
        fail("url must be an https URL")
    if len({cfg[k] for k in ("debt_series", "credit_series", "equity_series")}) != 3:
        fail("debt_series, credit_series and equity_series must be distinct")
    if cfg["debt_series"] != "finra_margin_debt" or cfg["credit_series"] != "finra_free_credit":
        fail("debt_series and credit_series must be finra_margin_debt and finra_free_credit")
    if not _number(cfg.get("to_billions")) or cfg["to_billions"] <= 0:
        fail("to_billions must be a positive number")
    lag = cfg.get("comparison_months")
    if not isinstance(lag, int) or isinstance(lag, bool) or lag <= 0:
        fail("comparison_months must be a positive integer")
    if cfg["peak_basis"] != "expanding":
        fail("peak_basis must be 'expanding' (highest value up to each month); other bases are undecided")
    try:
        date.fromisoformat(cfg["separate_credit_from"] + "-01")
    except ValueError:
        fail("separate_credit_from must be YYYY-MM")
    return cfg


def load_config() -> dict:
    """Load and cache configuration from the active Service, CONFIG_DIR or the repository checkout."""
    directory = config_dir_override.get() or os.environ.get("CONFIG_DIR") or Path(__file__).resolve().parents[2] / "config"
    path = Path(directory) / "indicators.yaml"
    try:
        st = path.stat()
        key = (str(path), st.st_mtime_ns, st.st_size)
        if _cache.get("key") == key:
            return _cache["cfg"]
        text = path.read_text(encoding="utf-8")
        try:
            import yaml
        except ImportError:
            yaml = None
        if yaml is not None:
            data = yaml.safe_load(text) or {}
            cfg = data.get("margin_debt")
        else:
            # Standalone alert checker: read only this flat block.
            from .yamlmini import _scalar, _strip_comment
            cfg, active = None, False
            for raw in text.splitlines():
                line = _strip_comment(raw).rstrip()
                if not line.strip():
                    continue
                if not line[0].isspace():
                    active = line == "margin_debt:"
                    if active:
                        cfg = {}
                elif active:
                    k, sep, v = line.strip().partition(":")
                    if not sep:
                        raise ConfigError("config/indicators.yaml margin_debt: invalid line: " + raw)
                    cfg[k] = _scalar(v.strip())
        cfg = validate(cfg)
    except ConfigError:
        raise
    except Exception as e:
        raise ConfigError(f"margin_debt: cannot read {path}: {e}") from e
    _cache.clear()
    _cache.update(key=key, cfg=cfg)
    return cfg


def dependencies(metric: str) -> list:
    """Base series required by one T34 output."""
    try:
        cfg = load_config()
    except ConfigError as e:
        log.error("%s", e)
        return []
    debt, credit, equity = cfg["debt_series"], cfg["credit_series"], cfg["equity_series"]
    return {
        "margin_debt_yoy": [debt],
        "margin_equity_yoy": [debt, equity],
        "margin_growth_gap": [debt, equity],
        "margin_debt_dd": [debt],
        "margin_debt_credit_ratio": [debt, credit],
    }[metric]


def _clean(points, name: str, positive: bool = False) -> dict:
    out = {}
    for d, v in sorted(points or []):
        date.fromisoformat(d)
        if not _number(v) or v < 0 or (positive and v == 0):
            raise ValueError(f"margin_debt: invalid value for {name} on {d}: {v!r}")
        out[d] = float(v)
    return out


def _shift(month: str, lag: int) -> str:
    n = month_index(month) - lag
    return f"{n // 12:04d}-{n % 12 + 1:02d}"


def _change(now: float, before: float) -> float:
    return (now / before - 1.0) * 100.0 if before > 0 else float("nan")


def month_end_closes(points: dict) -> dict:
    """Last close of each completed month; exclude a trailing partial month."""
    out = {}
    if not points:
        return out
    days = sorted(points)
    latest = date.fromisoformat(days[-1])
    latest_complete = latest.day == calendar.monthrange(latest.year, latest.month)[1]
    for d in days:
        m = d[:7]
        if m < days[-1][:7] or latest_complete:
            out[m] = points[d]
    return out


def calculate(series: dict, cfg: dict) -> dict:
    """Calculate all T34 series. Missing months are never interpolated."""
    validate(cfg)
    debt = _clean(series.get(cfg["debt_series"]), cfg["debt_series"])
    credit = _clean(series.get(cfg["credit_series"]), cfg["credit_series"])
    equity = _clean(series.get(cfg["equity_series"]), cfg["equity_series"], positive=True)
    out = {k: [] for k in OUTPUTS}
    by_month = {d[:7]: v for d, v in debt.items()}
    closes = month_end_closes(equity)
    lag = cfg["comparison_months"]
    peak = None

    def add(k, d, v):
        if math.isfinite(v):
            out[k].append((d, v))

    for d, v in debt.items():
        m = d[:7]
        p = _shift(m, lag)
        peak = v if peak is None else max(peak, v)
        if peak > 0:
            add("margin_debt_dd", d, _change(v, peak))
        if d in credit and credit[d] > 0:
            add("margin_debt_credit_ratio", d, v / credit[d])
        dy = _change(v, by_month[p]) if p in by_month else float("nan")
        ey = _change(closes[m], closes[p]) if m in closes and p in closes else float("nan")
        add("margin_debt_yoy", d, dy)
        add("margin_equity_yoy", d, ey)
        add("margin_growth_gap", d, dy - ey)
    return out


def output(series: dict, key: str) -> list:
    """Derived-registry entry point; errors are logged and leave the affected series empty."""
    try:
        return calculate(series, load_config())[key]
    except (ConfigError, ValueError) as e:
        log.error("%s", e)
        return []
