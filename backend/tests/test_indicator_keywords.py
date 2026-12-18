"""Regression tests for keyword regexes in config/indicators.yaml.

Inside YAML double quotes, "\b" is the backspace character (U+0008), not a regex word
boundary. A keyword written as "\bgold\b" therefore loads as "\x08gold\x08" and never
matches real text. Word-boundary keywords must be written with a doubled backslash
("\\bgold\\b"). These tests load the real config file so a regression fails here.
"""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"


def _indicators():
    return yaml.safe_load((CONFIG / "indicators.yaml").read_text(encoding="utf-8"))["indicators"]


def _matches(keywords, text):
    # Same compilation as app.transcripts.TranscriptIndex.
    return any(re.compile(k, re.I).search(text) for k in keywords)


def test_gold_metals_keyword_matches_english_gold():
    kw = _indicators()["gold_metals"]["keywords"]
    assert "\\bgold\\b" in kw
    assert _matches(kw, "gold prices rose")
    assert _matches(kw, "Gold miners rallied")


def test_gold_metals_keyword_keeps_gold_miners_and_silver():
    kw = _indicators()["gold_metals"]["keywords"]
    assert "金矿" in kw
    assert _matches(kw, "金矿股与黄金")
    assert _matches(kw, "silver prices fell")


def test_gold_metals_word_boundary_does_not_match_inside_words():
    kw = _indicators()["gold_metals"]["keywords"]
    gold_rx = re.compile("\\bgold\\b", re.I)
    assert not gold_rx.search("goldilocks economy")


def test_gold_metals_keywords_have_no_control_characters():
    for k in _indicators()["gold_metals"]["keywords"]:
        assert not any(ord(c) < 32 for c in k), repr(k)


def test_no_indicator_keyword_contains_control_characters():
    """Every keyword of every indicator must load without backspace or other control characters."""
    bad = []
    for name, ind in _indicators().items():
        for k in ind.get("keywords", []):
            if any(ord(c) < 32 for c in k):
                bad.append((name, repr(k)))
    assert not bad, bad


import pytest


@pytest.mark.parametrize(
    "indicator,keyword,text,inside_word",
    [
        ("funding", "\\bTGA\\b", "The TGA balance rose", "XTGAX"),
        ("funding", "\\bQE\\b", "The Fed restarted QE", "QED"),
        ("funding", "\\bQT\\b", "QT continues this month", "QTX"),
        ("power_supply", "\\bGW\\b", "added 5 GW of capacity", "GWX"),
    ],
)
def test_acronym_keywords_match_as_whole_words(indicator, keyword, text, inside_word):
    kw = _indicators()[indicator]["keywords"]
    assert keyword in kw
    rx = re.compile(keyword, re.I)
    assert rx.search(text)
    assert not rx.search(inside_word)
    assert _matches(kw, text)
