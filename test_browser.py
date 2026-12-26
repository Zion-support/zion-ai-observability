"""Real Chromium layout and keyboard checks for legacy EN planning guide."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent
BASE = "https://ziontechgroup.com"
LINKS = {"pt-BR": "pt", "es": "es", "fr": "fr", "de": "de"}

def check(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 800}, reduced_motion="reduce")
    requests, errors = [], []
    page.on("request", lambda req: requests.append(req.url) if req.url.startswith(("http://", "https://")) else None)
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.route("**/*", lambda r: r.abort() if r.request.url.startswith(("http://", "https://")) else r.continue_())
    page.goto((ROOT / "index.html").as_uri())
    expect(page.locator("html")).to_have_attribute("lang", "en")
    page.keyboard.press("Tab")
    expect(page.locator(".skip")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.locator("#main")).to_be_focused()
    page.keyboard.press("Tab")
    primary = page.locator(".hero a.button").first
    expect(primary).to_be_focused()
    expect(primary).to_have_attribute("href", "/en/discovery/#dq")
    expect(page.locator(".pilot-check")).to_contain_text("1.5 units per accepted draft (80% acceptance)")
    for lang, locale in LINKS.items():
        link = page.locator(f".network-switch a[hreflang='{lang}']")
        expect(link).to_be_visible()
        expect(link).to_have_attribute("href", f"/{locale}/zion-ai-observability/")
    expect(page.locator(".network-switch a[aria-current='page']")).to_have_attribute("hreflang", "en")
    companions = page.locator(".band .card a")
    expect(companions).to_have_count(6)
    labels = companions.all_text_contents()
    assert len(set(labels)) == 6 and not any(label.strip() == "Visit →" for label in labels), labels
    for name in ("README.md", "NETWORK.md", "ZION_APP_NETWORK.md"):
        doc = (ROOT / name).read_text(encoding="utf-8")
        for locale in ("en", "pt", "es", "fr", "de"):
            assert f"{BASE}/{locale}/zion-ai-observability/#task-example" in doc
            assert f"{BASE}/{locale}/discovery/#dq" in doc
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), f"horizontal overflow at {width}"
    assert not requests, requests
    assert not errors, errors
    page.close()
    print(f"Chromium {width}px: keyboard, locale routes, companion labels, example, offline and layout OK")

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (200, 390, 1366):
        check(browser, width)
    browser.close()
