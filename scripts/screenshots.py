"""Screenshots of the running site for the README.

    python scripts/screenshots.py http://localhost:8000 docs/screenshots

Needs Playwright (pip install playwright && playwright install chromium) and the site running with
docker compose, which loads the sample concerts and creates the admin user (admin / admin).
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

base, out = sys.argv[1].rstrip("/"), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 800})

    page.goto(f"{base}/", wait_until="networkidle")
    page.screenshot(path=out / "home.png")

    page.goto(f"{base}/songs/", wait_until="networkidle")
    page.screenshot(path=out / "songs.png")
    page.locator("[data-bs-toggle=modal]").first.click()
    page.locator(".modal.show .modal-body").wait_for()
    page.wait_for_timeout(600)  # the fade-in
    page.screenshot(path=out / "songs-lyrics.png")

    page.goto(f"{base}/photos/", wait_until="networkidle")
    page.screenshot(path=out / "photos.png")

    page.goto(f"{base}/login/", wait_until="networkidle")
    page.fill("input[name=username]", "admin")
    page.fill("input[name=password]", "admin")
    page.click("input[type=submit]")
    page.wait_for_url(f"{base}/")
    page.goto(f"{base}/concert/", wait_until="networkidle")
    page.screenshot(path=out / "concerts.png")

    page.goto(f"{base}/concert-detail/2", wait_until="networkidle")
    page.screenshot(path=out / "concert-rsvp.png")

    browser.close()

print("screenshots in", out)
