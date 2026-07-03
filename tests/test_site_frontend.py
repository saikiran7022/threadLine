"""Headless-browser tests for site/index.html's embedded client-side JS.

These exercise the runtime behaviour that pipeline/build_site.py's unit
tests (tests/test_build_site.py) can't reach: escapeHtml()/safeHttpUrl()
XSS-neutralization, normalizeCase() schema fallbacks, and the
makeActivatable() keyboard-activation contract.

The page is loaded via file:// (like a real offline user would open it),
with a small synthetic data.js written to a scratch directory alongside a
copy of index.html — never the real ~20MB data/cases.json or the real
multi-MB site/data.js. Case/signal fixtures below deliberately include a
`javascript:` source_url / signal source (the exact class of bug fixed in
renderCaseDrawer()) plus a mined-schema case missing era/from/score/blurb to
exercise normalizeCase()'s fallbacks.

Playwright + a Chromium binary are required. If either is unavailable (e.g.
a CI image without the browser download), every test in this module is
skipped rather than failed.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
INDEX_HTML = REPO_ROOT / "site" / "index.html"
CHROMIUM_PATH = "/opt/pw-browsers/chromium-1194/chrome-linux/chrome"

sync_playwright = None
try:
    from playwright.sync_api import sync_playwright as _sync_playwright

    sync_playwright = _sync_playwright
except Exception:  # pragma: no cover - playwright not installed
    sync_playwright = None

pytestmark = pytest.mark.skipif(
    sync_playwright is None or not Path(CHROMIUM_PATH).exists(),
    reason="Playwright / Chromium binary not available in this environment",
)


FIXTURE_DATA = {
    "meta": {"schema_version": 2, "detailChunks": 0},
    "fields": ["Energy", "Transport"],
    "cases": [
        {
            # Curated schema, with deliberately hostile text in every
            # escaped field plus a javascript: source_url.
            "id": "xss-1",
            "title": '<img src=x onerror="window.__xss_title=1">',
            "era": 'era & "quotes" <b>1900s</b>',
            "status": "stalled",
            "score": 50,
            "from": "Energy",
            "unlocks": ["Transport"],
            "blurb": "<script>window.__xss_blurb=1</script>",
            "blocker": "<img src=x onerror=\"window.__xss_blocker=1\">",
            "blockerType": "Test blocker",
            "then": "then <script>window.__xss_then=1</script>",
            "unlock": "unlock text",
            "now": "now text",
            "diff": [],
            "impact": [],
            "source_url": "javascript:window.__xss_href=1",
            "source_page": 1,
        },
        {
            # Same shape but a legitimate https source_url — must still
            # render a normal, clickable source link.
            "id": "safe-1",
            "title": "Safe Case",
            "era": "1920s",
            "status": "motion",
            "score": 60,
            "from": "Energy",
            "unlocks": ["Transport"],
            "blurb": "A perfectly normal blurb.",
            "blocker": "A perfectly normal blocker.",
            "blockerType": "Normal",
            "then": "then",
            "unlock": "unlock",
            "now": "now",
            "diff": [],
            "impact": [],
            "source_url": "https://example.com/safe-source",
        },
        {
            # Mined schema only: era/from/score/blurb/blocker all absent,
            # exercising normalizeCase()'s fallback-key handling.
            "id": "fallback-1",
            "title": "Fallback Case",
            "stalled": "1950s",
            "status": "watch",
            "impactScore": 40,
            "field": "Transport",
            "unlocks": ["Energy"],
            "why_stalled": "mined why-stalled text",
            "blockerType": "Mined blocker",
        },
    ],
    "signals": [
        {
            "id": "sig-xss",
            "caseId": "xss-1",
            "channel": "test",
            "date": "2026-01-01",
            "headline": "<b>hostile headline</b>",
            "delta": 1,
            "sources": [{"url": "javascript:window.__xss_signal_href=1"}],
            "taxonomy": {},
            "match_source": "taxonomy",
        },
        {
            "id": "sig-safe",
            "caseId": "safe-1",
            "channel": "test",
            "date": "2026-01-02",
            "headline": "a safe headline",
            "delta": 1,
            "sources": [{"url": "https://example.com/safe-signal"}],
            "taxonomy": {},
            "match_source": "semantic",
        },
    ],
}


@pytest.fixture()
def site_dir(tmp_path):
    """A scratch dir with a copy of index.html + a small synthetic data.js."""
    dst_html = tmp_path / "index.html"
    shutil.copyfile(INDEX_HTML, dst_html)
    data_js = tmp_path / "data.js"
    data_js.write_text("window.THREADLINE_DATA = " + json.dumps(FIXTURE_DATA) + ";")
    return tmp_path


@pytest.fixture()
def page(site_dir):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM_PATH, args=["--no-sandbox"])
        try:
            pg = browser.new_page()
            pg.goto((site_dir / "index.html").as_uri())
            pg.wait_for_selector("#cards .card")
            yield pg
        finally:
            browser.close()


def test_escape_html_neutralizes_hostile_characters(page):
    result = page.evaluate("window.escapeHtml(`<script>&\"'</script>`)")
    assert "<script>" not in result
    assert "&lt;script&gt;" in result
    assert "&amp;" in result
    assert "&quot;" in result
    assert "&#39;" in result


def test_rendered_card_html_escapes_hostile_case_fields(page):
    cards_html = page.eval_on_selector("#cards", "el => el.innerHTML")
    # The raw hostile substrings must never appear unescaped in the DOM.
    assert "<img src=x onerror=" not in cards_html
    assert "<script>window.__xss_blurb=1</script>" not in cards_html
    # ... but their escaped form should be present somewhere in the card markup.
    assert "&lt;img src=x onerror=" in cards_html
    # No injected script/handler actually executed while rendering cards.
    fired = page.evaluate(
        "() => [window.__xss_title, window.__xss_blurb, window.__xss_blocker, window.__xss_then].some(Boolean)"
    )
    assert fired is False


def test_safe_http_url_rejects_dangerous_schemes(page):
    assert page.evaluate("window.safeHttpUrl('javascript:alert(1)')") is None
    assert page.evaluate("window.safeHttpUrl('data:text/html,<script>1</script>')") is None
    assert page.evaluate("window.safeHttpUrl('vbscript:msgbox(1)')") is None
    assert page.evaluate("window.safeHttpUrl(null)") is None
    assert page.evaluate("window.safeHttpUrl('')") is None
    # A legitimate absolute http(s) URL passes through unchanged.
    assert page.evaluate("window.safeHttpUrl('https://example.com/a')") == "https://example.com/a"


def test_case_drawer_omits_javascript_href_and_keeps_safe_href(page):
    # Malicious case: drawer must render with NO case-src anchor at all
    # (the fix omits the <a> rather than emitting a javascript: href).
    page.evaluate("window.openCase('xss-1')")
    page.wait_for_selector("#drawer.show")
    drawer_html = page.eval_on_selector("#drawer", "el => el.innerHTML")
    assert "javascript:" not in drawer_html
    assert "case-src" not in drawer_html
    # The hostile signal source_url embedded in the same drawer (recent
    # signals section) must likewise never surface as a javascript: href —
    # this is the guard renderSignalTrust() already had; confirm no
    # regression now that renderCaseDrawer() also calls safeHttpUrl().
    assert page.evaluate("() => window.__xss_signal_href") is None

    # Legitimate case: a real https source link should render normally.
    page.evaluate("window.openCase('safe-1')")
    page.wait_for_selector("#drawer.show")
    safe_drawer_html = page.eval_on_selector("#drawer", "el => el.innerHTML")
    assert 'href="https://example.com/safe-source"' in safe_drawer_html
    assert "case-src" in safe_drawer_html


def test_normalize_case_fallbacks_produce_renderable_card_without_errors(page):
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))

    normalized = page.evaluate(
        "window.normalizeCase({id:'x', title:'t', stalled:'1970s', status:'motion', "
        "impactScore:33, field:'Energy', unlocks:['Transport'], why_stalled:'reason text'})"
    )
    assert normalized["era"] == "1970s"
    assert normalized["from"] == "Energy"
    assert normalized["score"] == 33
    assert normalized["blurb"] == "reason text"
    assert normalized["blocker"] == "reason text"

    # The fallback-schema fixture case shipped in data.js must also have
    # rendered into a real card with no thrown exceptions.
    cards_html = page.eval_on_selector("#cards", "el => el.innerHTML")
    assert "Fallback Case" in cards_html
    assert "1950s" in cards_html  # era fallback from `stalled`
    assert errors == []


def test_keyboard_activation_opens_drawer_via_enter_and_space(page):
    # makeActivatable()'s contract: tabIndex=0, role=button, Enter/Space
    # trigger the same handler as a click.
    first_card = page.query_selector("#cards .card")
    assert first_card is not None
    assert first_card.get_attribute("role") == "button"
    assert first_card.get_attribute("tabindex") == "0"

    first_card.focus()
    page.keyboard.press("Enter")
    page.wait_for_selector("#drawer.show")
    assert "show" in (page.eval_on_selector("#drawer", "el => el.className") or "")

    page.evaluate("window.closeDrawer()")
    page.wait_for_selector("#drawer:not(.show)")

    first_card.focus()
    page.keyboard.press(" ")
    page.wait_for_selector("#drawer.show")
