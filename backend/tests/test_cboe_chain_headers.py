"""Cboe delayed SPX chain: URL + browser-like headers (cdn.cboe.com -> cdn-api.cboe.com, Cloudflare 403 without Referer)."""
from app.sources import cboe
from conftest import fx


class Recorder:
    """Fake get with the same signature as app.http.get; records every call."""

    def __init__(self):
        self.calls = []

    def __call__(self, url, headers=None, timeout=40, retries=2, backoff=2.0):
        self.calls.append({"url": url, "headers": headers, "timeout": timeout})
        if "_SPX.json" in url:
            return fx("spx_chain_slim.json")
        return fx("skew_history.csv" if "SKEW" in url else "vix_history.csv")


def test_gex_fetch_uses_cdn_api_url_and_browser_headers():
    rec = Recorder()
    out = cboe.fetch_gex(rec)
    assert len(rec.calls) == 1
    call = rec.calls[0]
    assert call["url"] == "https://cdn-api.cboe.com/api/global/delayed_quotes/options/_SPX.json"
    h = call["headers"]
    assert h is not None
    assert "Chrome/" in h["User-Agent"] and "Mozilla/5.0" in h["User-Agent"]
    assert h["Referer"] == "https://www.cboe.com/"   # the header Cloudflare actually requires
    assert h["Origin"] == "https://www.cboe.com"
    assert h["Accept"] == "application/json"
    assert call["timeout"] >= 90
    assert "gex_spx_est" in out and "spx_put_call_oi" in out


def test_vol_csv_fetches_unchanged_and_send_no_extra_headers():
    rec = Recorder()
    cboe.fetch_vol(rec)
    assert [c["url"] for c in rec.calls] == [
        "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv",
        "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv",
        "https://cdn.cboe.com/api/global/us_indices/daily_prices/SKEW_History.csv",
    ]
    assert all(c["headers"] is None for c in rec.calls)


def test_http_get_passes_custom_headers_through(monkeypatch):
    """The shared helper must forward caller headers (overriding the default UA) and keep defaults otherwise."""
    import urllib.request
    from app import http

    seen = {}

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return b"ok"

    def fake_urlopen(req, timeout=None):
        seen["headers"] = {k.lower(): v for k, v in req.header_items()}
        seen["url"] = req.full_url
        return Resp()

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    assert http.get(cboe.SPX_CHAIN_URL, headers=cboe.SPX_CHAIN_HEADERS, timeout=90) == b"ok"
    assert seen["url"] == cboe.SPX_CHAIN_URL
    assert seen["headers"]["referer"] == "https://www.cboe.com/"
    assert seen["headers"]["origin"] == "https://www.cboe.com"
    assert seen["headers"]["accept"] == "application/json"
    assert "Chrome/" in seen["headers"]["user-agent"]
    http.get("https://example.invalid/x")
    assert seen["headers"]["user-agent"] == http.UA
    assert "referer" not in seen["headers"]
