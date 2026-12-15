"""Card explanations: loads config/cards.yaml (the single editable file of per-card metadata) and prepares it for the API.

Nothing here is hardcoded about any indicator; all text, thresholds and citations live in the YAML. The module only

* resolves each citation's episode date to a YouTube id via config/videos.csv (so the UI can deep-link with ?t=<sec>);
* turns a threshold with `value: null` into an explicit "TBD" status (the UI must say "threshold TBD", never guess);
* validates the file (used by tests and logged at start-up).

Citation timestamps are hh:mm:ss positions in the .srt transcript files of the Drive folder; they are approximate.
"""
from __future__ import annotations

from pathlib import Path

import yaml

COVERAGE = ("covered", "partial", "not_covered")


def _hms_to_sec(at: str) -> int | None:
    try:
        h, m, s = (int(x) for x in at.split(":"))
        return h * 3600 + m * 60 + s
    except (ValueError, AttributeError):
        return None


def load_cards_file(path: Path) -> dict:
    """Raw parsed YAML ({} when the file does not exist, so the app still starts without it)."""
    if not Path(path).exists():
        return {}
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}


def prepare(cfg: dict, videos: dict) -> dict:
    """API shape: cards keyed by chart id with threshold status + resolved citation links; open questions; proposals."""
    by_date = {v["date"]: v["id"] for v in videos.values()}
    out_cards = {}
    for cid, c in (cfg.get("cards") or {}).items():
        thr = []
        for t in c.get("thresholds") or []:
            thr.append({**t, "status": "stated" if t.get("value") is not None else "tbd"})
        cites = []
        for ct in c.get("citations") or []:
            vid = by_date.get(ct.get("date"))
            sec = _hms_to_sec(ct.get("at"))
            cites.append({**ct, "video_id": vid,
                          "url": (f"https://youtu.be/{vid}" + (f"?t={sec}" if sec is not None else "")) if vid else None})
        stated = [t for t in thr if t["status"] == "stated"]
        out_cards[cid] = {**c, "thresholds": thr, "citations": cites,
                          "threshold_status": "stated" if stated else "tbd",
                          "open_questions": list(c.get("open_questions") or [])}
    return {"as_of": cfg.get("as_of"), "transcripts": cfg.get("transcripts"), "cards": out_cards,
            "open_questions": cfg.get("open_questions") or {}, "proposals": cfg.get("proposals") or []}


def validate(cfg: dict, chart_ids: set, video_dates: set, drive_only_dates: set = frozenset()) -> list:
    """Return a list of problems (empty = OK). Used by tests so a stale or invented entry fails loudly."""
    errs = []
    cards = cfg.get("cards") or {}
    oq = cfg.get("open_questions") or {}
    for cid in sorted(chart_ids - set(cards)):
        errs.append(f"chart '{cid}' has no entry in cards.yaml")
    for cid in sorted(set(cards) - chart_ids):
        errs.append(f"cards.yaml entry '{cid}' matches no chart in panels.py")
    for cid, c in cards.items():
        if c.get("coverage") not in COVERAGE:
            errs.append(f"{cid}: coverage must be one of {COVERAGE}")
        for k in ("measures", "how_to_read", "his_view"):
            if not c.get(k):
                errs.append(f"{cid}: missing '{k}'")
        if c.get("coverage") == "not_covered" and c.get("citations"):
            errs.append(f"{cid}: not_covered cards must not carry citations")
        if c.get("coverage") in ("covered", "partial") and not c.get("citations"):
            errs.append(f"{cid}: {c.get('coverage')} card needs at least one citation")
        for ct in c.get("citations") or []:
            if ct.get("date") not in video_dates | set(drive_only_dates):
                errs.append(f"{cid}: citation date {ct.get('date')} is not in videos.csv")
            if _hms_to_sec(ct.get("at")) is None:
                errs.append(f"{cid}: bad timestamp {ct.get('at')!r}")
            for k in ("file", "en"):
                if not ct.get(k):
                    errs.append(f"{cid}: citation missing '{k}'")
        for q in c.get("open_questions") or []:
            if q not in oq:
                errs.append(f"{cid}: unknown open question {q}")
        if not c.get("thresholds"):
            errs.append(f"{cid}: needs a thresholds list (use value: null for TBD)")
        for t in c.get("thresholds") or []:
            if t.get("value") is not None and not isinstance(t["value"], (int, float)):
                errs.append(f"{cid}: threshold '{t.get('name')}' value must be a number or null")
            if t.get("value") is not None and not t.get("as_of") and c.get("coverage") != "not_covered":
                errs.append(f"{cid}: stated threshold '{t.get('name')}' needs as_of (date he said it)")
    return errs
