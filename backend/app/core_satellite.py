"""T33: illustrative core-satellite portfolios (Shepherd Capital Markets, Not Shanghao).

The holdings, initial weights, rebalancing bands and lookback window live in config/indicators.yaml under
core_satellite. All portfolios are hypothetical buy-and-hold price indices starting at 100 on the first common
trading day of a rolling window. The creator's example also rebalances quarterly; this module deliberately does not
simulate rebalancing, because the transcript does not specify whether a breach resets one holding or every holding
(open question Q78). The weight series show when the un-rebalanced portfolio drifts outside his bands.
"""
from __future__ import annotations

import logging
import math
import os
from contextvars import ContextVar
from datetime import date, timedelta
from pathlib import Path

log = logging.getLogger("core_satellite")

# Service sets this for the duration of a calculation when it uses a custom CONFIG_DIR.
config_dir_override: ContextVar = ContextVar("core_satellite_config_dir", default=None)

# Output weight series, in the order: core, then satellites. The dashboard charts these four slots.
WEIGHT_OUTPUTS = ["cs_weight_core", "cs_weight_sat1", "cs_weight_sat2", "cs_weight_sat3"]
OUTPUTS = [
    "cs_portfolio", "cs_concentrated", "cs_core_only",
    *WEIGHT_OUTPUTS,
    "cs_portfolio_dd", "cs_concentrated_dd", "cs_core_only_dd",
]

_cache: dict = {}


class ConfigError(ValueError):
    """The core-satellite configuration is missing, undecided or invalid."""


def _path() -> Path:
    """Resolve the config directory: active Service, CONFIG_DIR, then the repository checkout."""
    override = config_dir_override.get()
    if override:
        return Path(override) / "indicators.yaml"
    env = os.environ.get("CONFIG_DIR")
    if env:
        return Path(env) / "indicators.yaml"
    return Path(__file__).resolve().parents[2] / "config" / "indicators.yaml"


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def validate(cfg) -> dict:
    """Validate the editable mapping and fail with a clear message instead of guessing a rule."""
    def fail(msg):
        raise ConfigError("config/indicators.yaml core_satellite: " + msg)

    if not isinstance(cfg, dict):
        fail("missing mapping")
    if cfg.get("mode") != "buy_and_hold":
        fail("mode must be 'buy_and_hold'; other rebalancing rules are undecided (Q78)")
    days = cfg.get("lookback_days")
    if not isinstance(days, int) or isinstance(days, bool) or days <= 0:
        fail("lookback_days must be a positive integer")
    core, sats = cfg.get("core"), cfg.get("satellites")
    if not isinstance(core, dict) or not isinstance(sats, list) or len(sats) != len(WEIGHT_OUTPUTS) - 1:
        fail("define one core and exactly three satellites (the dashboard charts four weight slots)")
    seen = set()
    holdings = [core] + sats
    for h in holdings:
        if not isinstance(h, dict) or not isinstance(h.get("series"), str) or not h["series"]:
            fail("every holding needs a series id")
        if h["series"] in seen:
            fail("duplicate series " + h["series"])
        seen.add(h["series"])
        w, lo, hi = h.get("weight"), h.get("lower"), h.get("upper")
        if not all(_number(x) for x in (w, lo, hi)):
            fail(h["series"] + ": weight, lower and upper must be numbers")
        if not (0 <= lo <= w <= hi <= 100) or w <= 0:
            fail(h["series"] + ": require 0 <= lower <= weight <= upper <= 100 and weight > 0")
    if not math.isclose(sum(h["weight"] for h in holdings), 100.0, abs_tol=1e-6):
        fail("weights must sum to 100")
    return cfg


def _parse_stdlib(text: str) -> dict:
    """Read only the core_satellite block without PyYAML (standalone alert checker).

    Expected layout: top-level core_satellite:, two-space settings, a two-space core: mapping with four-space
    fields, and a two-space satellites: list whose items start with four spaces and a dash.
    """
    from .yamlmini import _scalar, _strip_comment

    cfg = None
    section = None
    current = None
    active = False
    for raw in text.splitlines():
        line = _strip_comment(raw).rstrip()
        if not line.strip():
            continue
        if not line.startswith(" "):
            active = line == "core_satellite:"
            if active:
                cfg = {}
            continue
        if not active:
            continue
        indent = len(line) - len(line.lstrip(" "))
        body = line.strip()
        if indent == 4 and body.startswith("- ") and section == "satellites":
            current = {}
            cfg["satellites"].append(current)
            body = body[2:]
        elif indent == 6 and section == "satellites" and current is not None:
            pass
        elif indent == 4 and section == "core" and current is not None:
            pass
        elif indent == 2:
            if ":" not in body:
                raise ConfigError("config/indicators.yaml core_satellite: invalid line: " + raw)
            k, v = body.split(":", 1)
            k, v = k.strip(), v.strip()
            if k == "core" and not v:
                cfg[k] = current = {}
                section = k
            elif k == "satellites" and not v:
                cfg[k] = []
                current = None
                section = k
            else:
                cfg[k] = _scalar(v)
                section = None
                current = None
            continue
        else:
            raise ConfigError("config/indicators.yaml core_satellite: invalid line: " + raw)
        if ":" not in body or current is None:
            raise ConfigError("config/indicators.yaml core_satellite: invalid line: " + raw)
        k, v = body.split(":", 1)
        current[k.strip()] = _scalar(v.strip())
    return {"core_satellite": cfg}


def load_config() -> dict:
    """Load and cache the mapping; the cache is invalidated when the file changes.

    PyYAML is imported lazily so the standalone, standard-library alert checker can still import derived.py.
    """
    path = _path()
    try:
        st = path.stat()
    except OSError as e:
        raise ConfigError(f"core_satellite: cannot read {path}: {e}") from e
    key = (str(path), st.st_mtime_ns, st.st_size)
    if _cache.get("key") == key:
        return _cache["cfg"]
    try:
        import yaml
    except ImportError:
        yaml = None
    try:
        text = path.read_text(encoding="utf-8")
        data = (yaml.safe_load(text) if yaml is not None else _parse_stdlib(text)) or {}
    except OSError as e:
        raise ConfigError(f"core_satellite: cannot read {path}: {e}") from e
    except Exception as e:
        if isinstance(e, ConfigError):
            raise
        raise ConfigError(f"core_satellite: cannot parse {path}: {e}") from e
    cfg = validate(data.get("core_satellite") if isinstance(data, dict) else None)
    _cache.clear()
    _cache.update(key=key, cfg=cfg)
    return cfg


def dependencies() -> list:
    """Base series needed by every T33 output, read from the editable configuration."""
    try:
        cfg = load_config()
    except ConfigError as e:
        log.error("%s", e)
        return []
    return [h["series"] for h in [cfg["core"]] + cfg["satellites"]]


def _drawdowns(points: list) -> list:
    """Percentage decline from the highest value since the start of this simulation (0 or negative)."""
    out, peak = [], None
    for d, v in points:
        peak = v if peak is None else max(peak, v)
        out.append((d, (v / peak - 1.0) * 100.0))
    return out


def simulate(series: dict, cfg: dict) -> dict:
    """Return all T33 series keyed by output id, or empty lists when the required data are unavailable.

    Only dates on which every holding has a price are used; missing prices are never forward-filled.
    The concentrated comparison splits capital equally across the satellites, as in the creator's example.
    """
    validate(cfg)
    holdings = [cfg["core"]] + cfg["satellites"]
    ids = [h["series"] for h in holdings]
    out = {k: [] for k in OUTPUTS}
    if any(not series.get(i) for i in ids):
        return out
    maps = {i: dict(series[i]) for i in ids}
    common = sorted(set.intersection(*(set(maps[i]) for i in ids)))
    if not common:
        return out

    cutoff = (date.fromisoformat(common[-1]) - timedelta(days=cfg["lookback_days"])).isoformat()
    # Require history covering the whole window; do not silently start a shorter portfolio.
    if common[0] > cutoff:
        return out
    days = [d for d in common if d >= cutoff]
    start = days[0]

    for d in days:
        for i in ids:
            v = maps[i][d]
            if not _number(v) or v <= 0:
                raise ValueError(f"core_satellite: invalid price for {i} on {d}: {v!r}")

    for d in days:
        growth = [maps[i][d] / maps[i][start] for i in ids]
        values = [h["weight"] * g for h, g in zip(holdings, growth)]
        total = sum(values)
        out["cs_portfolio"].append((d, total))
        out["cs_concentrated"].append((d, 100.0 * sum(growth[1:]) / (len(growth) - 1)))
        out["cs_core_only"].append((d, 100.0 * growth[0]))
        for k, v in zip(WEIGHT_OUTPUTS, values):
            out[k].append((d, v / total * 100.0))
    for k in ("cs_portfolio", "cs_concentrated", "cs_core_only"):
        out[k + "_dd"] = _drawdowns(out[k])
    return out


def output(series: dict, key: str) -> list:
    """Derived-registry entry point. Configuration and data errors are logged and leave this series empty."""
    try:
        return simulate(series, load_config())[key]
    except (ConfigError, ValueError) as e:
        log.error("%s", e)
        return []
