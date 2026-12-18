"""docs/core-*.md are generated from config/cards.yaml + docs/core_points.yaml and must stay in sync; README links resolve."""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _gen():
    spec = importlib.util.spec_from_file_location("gen_core_docs", ROOT / "tools" / "gen_core_docs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_core_docs_are_up_to_date():
    assert _gen().main(check=True) == 0, "run: python tools/gen_core_docs.py"


def test_readme_links_every_core_doc_and_all_links_resolve():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    docs = sorted(p.name for p in (ROOT / "docs").glob("core-*.md"))
    assert len(docs) >= 8
    for d in docs:
        assert f"docs/{d}" in text, d
    for target in re.findall(r"\]\((?!https?:)([^)#]+)", text):
        assert (ROOT / target).exists(), target


def test_docs_are_public_safe_and_bilingual():
    for p in list((ROOT / "docs").glob("*.md")) + [ROOT / "README.md"]:
        t = p.read_text(encoding="utf-8")
        assert "192.168." not in t and not re.search(r"(?i)api[_-]?key\s*[:=]\s*\w{10,}", t), p.name
    for p in (ROOT / "docs").glob("core-*.md"):
        t = p.read_text(encoding="utf-8")
        assert re.search(r"[\u4e00-\u9fff]", t), p.name
        # Every core doc must cite a source. Shanghao / ClearValue citations carry a youtu.be link;
        # Shepherd-only docs cite .srt transcripts marked "no public link" (the unrelated Shanghao
        # quote that used to supply a youtu.be link to those docs was removed on 2026-12-18).
        assert "youtu.be/" in t or (".srt" in t and "no public link" in t), p.name
