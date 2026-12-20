"""Offline browser checks. Run with `python3 tests/browser.py` after `make serve`."""
import os
import shutil
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


BASE = "http://127.0.0.1:8080/"
API = os.getenv("THREADLINE_TEST_API")


def skip_to_content(page, section):
    url = page.url
    page.focus(".skip")
    page.keyboard.press("Enter")
    expect(page.locator(section)).to_be_focused()
    expect(page).to_have_url(url)


def board(page):
    page.goto(BASE)
    expect(page.locator(".card")).to_have_count(7)
    assert not page.evaluate("window.THREADLINE_CASES_FULL !== undefined")
    for query, title in [
        ("I have a recording of 12 people talking over each other. How can I tell who is who?", "Who said what"),
        ("How do I separate voices in a group conversation?", "Who said what"),
        ("Which of the twelve people said each line?", "Who said what"),
        ("How do I keep track of who is talking in a Zoom call?", "Who said what"),
        ("I have 12 people on a call and need names next to their lines", "Who said what"),
        ("My transcript includes words when no one is speaking", "Whisper adds captions"),
    ]:
        page.fill("#query", query)
        page.press("#query", "Enter")
        expect(page.locator(".match h2")).to_contain_text(title)
        expect(page.locator(".match")).to_have_count(1)
    page.click("[data-example*='12']")
    page.click(".match a")
    assert page.locator("#back").bounding_box()["height"] >= 44
    expect(page.locator("article")).to_contain_text("eight or more speakers")
    expect(page.locator("article")).to_contain_text("simultaneous voices")
    expect(page.locator("article a.out")).to_have_count(4)
    page.fill("article textarea", "Check interruptions separately.")
    page.click("article form .primary")
    page.reload()
    expect(page.locator("article textarea")).to_have_value("Check interruptions separately.")
    with page.expect_download() as result:
        page.click("[data-export]")
    text = Path(result.value.path()).read_text()
    assert "Check interruptions separately." in text and "https://openaccess.thecvf.com/" in text
    page.keyboard.press("Escape")
    expect(page.locator("dialog")).not_to_be_visible()
    page.click("nav a[href='#saved']")
    expect(page.locator(".preview")).to_contain_text("Check interruptions")
    skip_to_content(page, "#saved")
    page.click("header [data-add]")
    page.fill("#draft input", "Simulation costs")
    page.fill("#draft textarea[name=problem]", "My computer simulation costs too much")
    page.click("#draft button")
    expect(page.locator("#results")).to_contain_text("Parallel work")
    expect(page.locator("#results")).not_to_contain_text("solar output")
    page.click("[data-example*='batteries']")
    expect(page.locator("#results")).to_contain_text("Electric Car")
    expect(page.locator("#results")).not_to_contain_text("Carbon Capture")
    for query in [
        "I want to know why my cat won't sleep",
        "Which person owns this car?",
        "Why is my online checkout so slow?",
        "My data pipeline has a memory leak",
    ]:
        page.fill("#query", query)
        page.press("#query", "Enter")
        expect(page.locator("#results")).to_contain_text("No defensible connection")
    page.click("nav a[href='#saved']")
    page.reload()
    page.click("#collection a[href^='#draft=']")
    expect(page.locator("article")).to_contain_text("My computer simulation")
    page.on("dialog", lambda prompt: prompt.accept())
    page.click("[data-delete]")
    expect(page.locator("#collection a[href^='#draft=']")).to_have_count(0)


def archive(page):
    page.click("nav a[href='#cases']")
    expect(page.locator("#records > p")).to_have_text("10,987 distinct cases · 11,004 matching records")
    skip_to_content(page, "#cases")
    page.fill("#search", "energy storage")
    expect(page.locator("#records > p")).to_have_text("254 distinct cases · 256 matching records")
    page.fill("#search", "aquifer thermal energy storage early pilots")
    expect(page.locator("#records > p")).to_have_text("1 distinct case · 2 matching records")
    page.click(".record h3 a")
    page.locator("summary", has_text="Other records").click()
    expect(page.locator("article a[href*='copernicus.org']")).to_have_count(1)
    expect(page.locator("article a[href*='wikipedia.org']")).to_have_count(1)
    page.click("#back")
    expect(page.locator("dialog")).not_to_be_visible()
    page.fill("#search", "")
    page.select_option("select[name=from]", "Computing & AI")
    page.select_option("select[name=to]", "Manufacturing")
    expect(page.locator("#records > p")).to_have_text("1,838 distinct cases · 1,841 matching records")
    page.select_option("select[name=status]", "stalled")
    expect(page.locator("#records > p")).to_have_text("981 distinct cases · 982 matching records")
    page.click("[data-more]")
    expect(page.locator(".record")).to_have_count(48)
    link = page.locator(".record h3 a").first
    link.focus()
    link.press("Enter")
    expect(page.locator("#close")).to_be_focused()
    page.keyboard.press("Escape")
    expect(link).to_be_focused()
    page.click(".tabs a[href='#feed']")
    expect(page.locator("#records > p")).to_have_text("47 papers")
    page.fill("#search", "2606.11140v1")
    expect(page.locator(".record")).to_have_count(1)
    page.click(".record a")
    expect(page.locator("article .related")).to_have_count(5)
    page.locator("article .related").first.click()
    page.go_back()
    expect(page.locator("article .related")).to_have_count(5)
    page.click("#close")
    expect(page.locator("dialog")).not_to_be_visible()
    page.goto(BASE + "#case=wave")
    expect(page.locator("article a[href*='corpowerocean.com']")).to_have_count(1)
    expect(page.locator("article")).not_to_contain_text("](https://")


def retry(page):
    page.route("**/data-cases.js", lambda route: route.abort(), times=1)
    page.goto(BASE + "#case=zwentendorf")
    page.click("article [data-retry]")
    expect(page.locator("#detail-title")).to_contain_text("Zwentendorf")
    page.keyboard.press("Escape")
    expect(page.locator("dialog")).not_to_be_visible()


def main():
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("google-chrome"))
        for width in (1366, 390):
            page = browser.new_page(viewport={"width": width, "height": 844})
            page.on("pageerror", lambda error: errors.append(str(error)))
            board(page)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            archive(page)
            page.close()
            print(f"Board, notes, export, private problems, archive and navigation OK at {width}px")
        page = browser.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        retry(page)
        print("Missing full archive and deep-link retry OK")
        if API:
            page.add_init_script(f"window.THREADLINE_API_BASE={API!r}")
            page.goto(BASE)
            page.wait_for_function("full && cases.length === 11004")
            archive(page)
            print("Paginated API archive OK")
        assert not errors, errors


if __name__ == "__main__":
    main()
