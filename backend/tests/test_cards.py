"""config/cards.yaml: every dashboard card is explained, no threshold is invented, citations are well-formed."""
import re
from pathlib import Path

from app import cards as cards_mod
from app.panels import PANELS, all_chart_series  # noqa: F401
from app.transcripts import load_videos

CONFIG = Path(__file__).resolve().parents[2] / "config"
# Episodes that exist in the Drive transcript folder but not yet in videos.csv (no YouTube id known): see open question Q14.
DRIVE_ONLY: set = set()   # all Drive episodes now have a YouTube id in videos.csv (Q14)


def _cfg():
    return cards_mod.load_cards_file(CONFIG / "cards.yaml")


def _chart_ids():
    return {c["id"] for p in PANELS for c in p["charts"]}


def test_every_card_has_valid_explanation():
    videos = load_videos(CONFIG / "videos.csv")
    errs = cards_mod.validate(_cfg(), _chart_ids(), {v["date"] for v in videos.values()}, DRIVE_ONLY)
    assert errs == []


def test_null_threshold_is_tbd_and_stated_one_is_not():
    videos = load_videos(CONFIG / "videos.csv")
    api = cards_mod.prepare(_cfg(), videos)
    assert api["cards"]["sofr"]["threshold_status"] == "tbd"                       # not discussed -> TBD
    assert api["cards"]["us10y"]["threshold_status"] == "stated"
    assert {t["status"] for t in api["cards"]["us10y"]["thresholds"]} == {"stated"}
    assert api["cards"]["us30y"]["thresholds"][0]["status"] == "tbd"


def test_citation_links_deep_link_when_episode_known():
    videos = load_videos(CONFIG / "videos.csv")
    api = cards_mod.prepare(_cfg(), videos)
    c = api["cards"]["us10y"]["citations"][1]                                       # 2026-05-19 episode
    assert c["video_id"] == "O5vCeOdh4P0" and re.match(r"^https://youtu\.be/O5vCeOdh4P0\?t=\d+$", c["url"])
    dec = [c for c in api["cards"]["unrate"]["citations"] if c.get("date") == "2026-12-08" and not c.get("external")]
    assert dec and all(c["video_id"] == "yiQsFK031T0" for c in dec)                 # Q14: id now known -> deep link


def test_validate_catches_missing_and_invented_entries():
    videos = load_videos(CONFIG / "videos.csv")
    cfg = _cfg()
    del cfg["cards"]["us10y"]
    cfg["cards"]["ghost"] = {"coverage": "covered", "measures": "x", "how_to_read": "x", "his_view": "x",
                             "thresholds": [{"name": "t", "value": 5}], "citations": [], "open_questions": ["Q99"]}
    errs = "\n".join(cards_mod.validate(cfg, _chart_ids(), {v["date"] for v in videos.values()}, DRIVE_ONLY))
    assert "chart 'us10y' has no entry" in errs and "matches no chart" in errs
    assert "unknown open question Q99" in errs and "needs at least one citation" in errs and "needs as_of" in errs


def test_no_secrets_or_lan_ip_in_cards_file():
    text = (CONFIG / "cards.yaml").read_text(encoding="utf-8")
    assert "192.168." not in text and not re.search(r"api[_-]?key\s*[:=]\s*\w{10,}", text, re.I)


def test_panels_api_includes_explain(tmp_path):
    from app.service import Service
    from app.settings import Settings
    env = {"CONFIG_DIR": str(CONFIG), "DATA_DIR": str(tmp_path), "TRANSCRIPTS_DIR": str(tmp_path / "t"), "SCHEDULER": "0"}
    svc = Service(Settings(env))
    charts = {c["id"]: c for p in svc.panels() for c in p["charts"]}
    assert set(charts) == _chart_ids()
    assert all(c["explain"] and c["explain"]["his_view"] for c in charts.values())
    assert "oil_rates" in charts and "term_premium" in charts
