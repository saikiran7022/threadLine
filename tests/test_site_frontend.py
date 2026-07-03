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
from contextlib import contextmanager
from pathlib import Path

import pytest

import pipeline.build_site as build_site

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
        {
            # Non-enum, hostile `status` value: caseStatusMeta()'s fallback
            # branch returns it raw (`l: String(st || "unknown")`), so the
            # card badge / drawer header must escape it themselves.
            "id": "xss-status",
            "title": "Status XSS Case",
            "era": "1990s",
            "status": '<img src=x onerror="window.__xss_status=1">',
            "score": 45,
            "from": "Energy",
            "unlocks": ["Transport"],
            "blurb": "a normal blurb",
            "blocker": "a normal blocker",
            "blockerType": "Normal",
            "then": "then",
            "unlock": "unlock",
            "now": "now",
            "diff": [],
            "impact": [],
            "source_url": "https://example.com/status-source",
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


def test_case_status_label_escapes_hostile_status_value(page):
    # caseStatusMeta() falls back to `l: String(st || "unknown")` for any
    # non-enum status, so the card badge and drawer header must escape that
    # label themselves (they can't rely on caseStatusMeta() to have done it).
    cards_html = page.eval_on_selector("#cards", "el => el.innerHTML")
    assert '<img src=x onerror="window.__xss_status=1">' not in cards_html
    assert "&lt;img src=x onerror=" in cards_html

    page.evaluate("window.openCase('xss-status')")
    page.wait_for_selector("#drawer.show")
    drawer_html = page.eval_on_selector("#drawer", "el => el.innerHTML")
    assert '<img src=x onerror="window.__xss_status=1">' not in drawer_html
    assert "&lt;img src=x onerror=" in drawer_html

    assert page.evaluate("() => window.__xss_status") is None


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


def test_row_encoded_cases_are_decoded_via_meta_case_fields(tmp_path):
    """Since schema_version 2, data.js's real `cases` array (as written by
    pipeline.build_site.run()) is row-encoded: each case is a positional
    array of values in payload['meta']['caseFields'] column order, not an
    object with named keys (see CASE_ROW_FIELDS in pipeline/build_site.py —
    this saves ~19% of data.js's bytes on the real corpus). Hand-author a
    minimal row-encoded payload here — using a column order that is
    deliberately NOT the same as CORE_CASE_FIELDS's declaration order, and
    including an explicit `null` for an absent field — to prove index.html's
    decode step keys strictly off `TL.meta.caseFields` rather than any
    hardcoded order, and that a `null` value falls back exactly like an
    omitted key would (see normalizeCase()'s `||` fallbacks)."""
    dst_html = tmp_path / "index.html"
    shutil.copyfile(INDEX_HTML, dst_html)
    case_fields = ["id", "title", "status", "score", "from", "unlocks", "blurb", "blockerType"]
    row_payload = {
        "meta": {"schema_version": 2, "detailChunks": 0, "caseFields": case_fields},
        "fields": ["Energy"],
        "cases": [
            ["row-1", "Row Case", "motion", 77, "Energy", ["Transport"], None, "Test blocker"],
        ],
        "signals": [],
        "caps": {},
    }
    (tmp_path / "data.js").write_text(
        "window.THREADLINE_DATA = " + json.dumps(row_payload) + ";"
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM_PATH, args=["--no-sandbox"])
        try:
            pg = browser.new_page()
            errors = []
            pg.on("pageerror", lambda exc: errors.append(str(exc)))
            pg.goto((tmp_path / "index.html").as_uri())
            pg.wait_for_selector("#cards .card")

            decoded = pg.evaluate("CASES.find(c => c.id === 'row-1')")
            assert decoded["title"] == "Row Case"
            assert decoded["score"] == 77
            assert decoded["from"] == "Energy"
            assert decoded["unlocks"] == ["Transport"]
            # `blurb` was `null` in the row -> normalizeCase() must fall back
            # exactly as it would for a genuinely absent key.
            assert decoded["blurb"] == ""

            cards_html = pg.eval_on_selector("#cards", "el => el.innerHTML")
            assert "Row Case" in cards_html
            assert errors == []
        finally:
            browser.close()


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


def test_normalize_case_coerces_and_clamps_hostile_or_non_numeric_score(page):
    # A non-numeric score containing a double-quote would, pre-fix, break out
    # of the `style="width:${c.score}%"` attribute in the card/drawer
    # scorebars and inject an arbitrary attribute/handler. normalizeCase()
    # must coerce it to a safe, clamped finite number instead.
    hostile = page.evaluate(
        "window.normalizeCase({id:'y', title:'t', status:'motion', "
        "score:'0\" onmouseover=\"window.__xss_score=1\"', from:'Energy', unlocks:[]})"
    )
    assert isinstance(hostile["score"], (int, float))
    assert hostile["score"] == 0

    non_numeric = page.evaluate(
        "window.normalizeCase({id:'z', title:'t', status:'motion', "
        "score:'not-a-number', from:'Energy', unlocks:[]})"
    )
    assert non_numeric["score"] == 0

    out_of_range = page.evaluate(
        "window.normalizeCase({id:'w', title:'t', status:'motion', "
        "score:250, from:'Energy', unlocks:[]})"
    )
    assert out_of_range["score"] == 100

    negative = page.evaluate(
        "window.normalizeCase({id:'v', title:'t', status:'motion', "
        "score:-50, from:'Energy', unlocks:[]})"
    )
    assert negative["score"] == 0

    numeric_string = page.evaluate(
        "window.normalizeCase({id:'u', title:'t', status:'motion', "
        "score:'72', from:'Energy', unlocks:[]})"
    )
    assert numeric_string["score"] == 72

    # Fallback to impactScore must still be coerced/clamped too.
    impact_fallback = page.evaluate(
        "window.normalizeCase({id:'t2', title:'t', status:'motion', "
        "impactScore:'150', from:'Energy', unlocks:[]})"
    )
    assert impact_fallback["score"] == 100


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


def test_drawer_has_dialog_semantics_and_traps_focus(page):
    # #drawer must announce itself as a modal dialog, move focus inside on
    # open, keep Tab/Shift+Tab cycling within its own focusable descendants
    # while open, and give focus back to the opener on close.
    drawer = page.query_selector("#drawer")
    assert drawer.get_attribute("role") == "dialog"
    assert drawer.get_attribute("aria-modal") == "true"

    first_card = page.query_selector("#cards .card")
    first_card.focus()
    page.keyboard.press("Enter")
    page.wait_for_selector("#drawer.show")

    # Focus must have moved into the drawer (onto its close button), not
    # stayed on the trigger card nor fallen back to <body>.
    active_class = page.evaluate("document.activeElement.className")
    active_tag = page.evaluate("document.activeElement.tagName")
    assert active_tag == "BUTTON"
    assert "close" in active_class

    # Shift+Tab from the first focusable element must wrap to the last one
    # rather than escaping into the page behind the overlay.
    page.keyboard.press("Shift+Tab")
    focusables_count = page.evaluate(
        "document.querySelectorAll('#drawer a[href], #drawer button:not([disabled]), "
        "#drawer [tabindex]:not([tabindex=\"-1\"])').length"
    )
    assert focusables_count >= 1
    still_inside = page.evaluate("document.getElementById('drawer').contains(document.activeElement)")
    assert still_inside is True

    # Escape closes the drawer and returns focus to whatever opened it.
    page.keyboard.press("Escape")
    page.wait_for_selector("#drawer:not(.show)")
    assert page.evaluate("document.activeElement") is not None
    is_first_card_focused = page.evaluate(
        "document.activeElement === document.querySelector('#cards .card')"
    )
    assert is_first_card_focused is True


# ================= lazy detail-chunk load path (real pipeline.build_site) =================
#
# FIXTURE_DATA above gives every case a full inline schema with no `_chunk`
# key, so needsDetailChunk() is always false there and openCase() never
# exercises ensureDetailChunk() — the <script src="data-detail-N.js">
# injection, the _loadedDetailChunks/_pendingDetailCallbacks bookkeeping, or
# the Object.assign(c, details); c._hay = caseHay(c) merge-and-re-render path
# this round's core/detail payload split depends on. The tests below build a
# *real* data.js + data-detail-N.js pair via pipeline.build_site.run() (never
# hand-written) and drive it through Playwright.

# Deliberately longer than build_site.BLOCKER_SNIPPET_LEN (100 chars) so the
# distinctive token below falls outside the `blockerSnippet` copied into the
# core bundle — it can only be found once the real detail chunk has loaded
# and been merged in.
_PAD = "x" * 110


def _detail_case(case_id, token):
    return {
        "id": case_id,
        "title": f"Detail Case {case_id}",
        "era": "1980s",
        "status": "stalled",
        "score": 40,
        "from": "Energy",
        "unlocks": ["Transport"],
        "blurb": f"blurb for {case_id}",
        "blocker": f"{_PAD} {token} rest of blocker text",
        "blockerType": "Test blocker",
        "then": f"then {case_id}",
        "unlock": f"unlock {case_id}",
        "now": f"now {case_id}",
        "diff": [],
        "impact": [],
        "source_url": "https://example.com/" + case_id,
        "source_page": 1,
    }


def _build_real_site(dest_dir, cases):
    """Run the real pipeline.build_site.run() against synthetic data/*.json
    fixtures and drop a copy of index.html alongside the generated data.js +
    data-detail-N.js chunk files, all inside `dest_dir`."""
    data_dir = dest_dir / "data"
    data_dir.mkdir(parents=True)
    (data_dir / "cases.json").write_text(json.dumps(cases))
    (data_dir / "fields.json").write_text(json.dumps(["Energy", "Transport"]))
    (data_dir / "signals.json").write_text(json.dumps([]))
    (data_dir / "capabilities.json").write_text(json.dumps({}))
    build_site.run(data_dir=data_dir, site_dir=dest_dir)
    shutil.copyfile(INDEX_HTML, dest_dir / "index.html")


@contextmanager
def _browser_page(site_dir):
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM_PATH, args=["--no-sandbox"])
        try:
            pg = browser.new_page()
            pg.goto((site_dir / "index.html").as_uri())
            pg.wait_for_selector("#cards .card")
            yield pg
        finally:
            browser.close()


def test_lazy_detail_chunk_loads_merges_and_dedupes_script_tag(tmp_path):
    # Only two cases -> both land in chunk 0 (DETAIL_CHUNK_SIZE=500), so this
    # also covers "two cases sharing a chunk only injects the script once".
    cases = [_detail_case("det-a", "ZZQTOKENA"), _detail_case("det-b", "ZZQTOKENB")]
    _build_real_site(tmp_path, cases)
    assert (tmp_path / "data-detail-0.js").exists()

    with _browser_page(tmp_path) as page:
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))

        # Sanity: the core bundle really doesn't carry the full blocker text
        # (only a <=100-char snippet), so the token can't be found yet.
        core_case = page.evaluate("CASES.find(c => c.id === 'det-a')")
        assert "ZZQTOKENA" not in (core_case.get("blocker") or "")
        assert core_case.get("_chunk") == 0

        page.evaluate("window.openCase('det-a')")
        page.wait_for_selector("#drawer.show")
        # (a) detail text appears in the drawer only once the chunk has
        # loaded and been merged in — wait for the merge flag rather than
        # racing the <script> tag's load event.
        page.wait_for_function("CASES.find(c => c.id === 'det-a')._detailLoaded === true")
        drawer_html = page.eval_on_selector("#drawer", "el => el.innerHTML")
        assert "ZZQTOKENA" in drawer_html

        # (b) _hay is recomputed to include the merged blocker text, so a
        # subsequent search matches it.
        hay = page.evaluate("CASES.find(c => c.id === 'det-a')._hay")
        assert "zzqtokena" in hay
        page.fill("#search", "zzqtokena")
        page.wait_for_timeout(300)  # search debounce is 180ms
        cards_html = page.eval_on_selector("#cards", "el => el.innerHTML")
        assert "Detail Case det-a" in cards_html

        # (c) opening a second case that shares the same chunk must not
        # inject a second <script src="data-detail-0.js"> tag.
        page.evaluate("window.openCase('det-b')")
        page.wait_for_function("CASES.find(c => c.id === 'det-b')._detailLoaded === true")
        drawer_html_b = page.eval_on_selector("#drawer", "el => el.innerHTML")
        assert "ZZQTOKENB" in drawer_html_b
        script_count = page.evaluate(
            "document.querySelectorAll('script[src=\"data-detail-0.js\"]').length"
        )
        assert script_count == 1

        assert errors == []


def test_lazy_detail_chunk_missing_file_degrades_gracefully(tmp_path):
    cases = [_detail_case("det-missing", "ZZQTOKENMISSING")]
    _build_real_site(tmp_path, cases)
    chunk_path = tmp_path / "data-detail-0.js"
    assert chunk_path.exists()
    chunk_path.unlink()  # simulate a missing/404 detail chunk

    with _browser_page(tmp_path) as page:
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))

        page.evaluate("window.openCase('det-missing')")
        page.wait_for_selector("#drawer.show")
        # ensureDetailChunk()'s script.onerror handler must still fire the
        # pending callback so the case gets marked loaded (no permanent
        # "Loading…" hang) even though the file never arrived.
        page.wait_for_function("CASES.find(c => c.id === 'det-missing')._detailLoaded === true")
        drawer_html = page.eval_on_selector("#drawer", "el => el.innerHTML")
        assert "Detail Case det-missing" in drawer_html
        assert errors == []
