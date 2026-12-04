"""Browser test of the live site and the embedding examples (needs playwright + Chrome).

python deploy/screenshots.py FUNCTION_URL SITE_URL [STREAMLIT_URL]
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
live, site = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/")


def draw_three(page, canvas):
    box = canvas.bounding_box()
    points = [(90, 65), (125, 48), (170, 55), (188, 85), (170, 118), (130, 137),
              (172, 150), (196, 185), (180, 222), (135, 236), (88, 218)]
    page.mouse.move(box["x"] + points[0][0], box["y"] + points[0][1])
    page.mouse.down()
    for x, y in points[1:]:
        page.mouse.move(box["x"] + x, box["y"] + y, steps=6)
    page.mouse.up()


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 760, "height": 560}, device_scale_factor=2)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))

    page.goto(live + "/")
    draw_three(page, page.locator("#pad"))
    page.wait_for_selector("text=Model time on the server", timeout=60000)
    print("live page      :", page.inner_text("#answer"))
    page.screenshot(path=FIG / "live_page.png")

    page.goto(site + "/iframe.html")
    frame = page.frame_locator("iframe")
    draw_three(page, frame.locator("#pad"))
    frame.locator("text=Model time on the server").wait_for(timeout=60000)
    print("iframe embed   :", frame.locator("#answer").inner_text())
    page.set_viewport_size({"width": 760, "height": 680})
    page.screenshot(path=FIG / "embed_iframe.png")

    page.set_viewport_size({"width": 700, "height": 240})
    page.goto(site + "/widget.html")
    page.set_input_files("#file", ROOT / "samples" / "digit_5.png")
    page.wait_for_selector("text=/Digit \\d/", timeout=60000)
    print("cross-origin   :", page.inner_text("#out"))
    page.screenshot(path=FIG / "embed_widget.png")

    if len(sys.argv) > 3:
        page.set_viewport_size({"width": 760, "height": 560})
        page.goto(sys.argv[3])
        page.set_input_files("input[type=file]", ROOT / "samples" / "digit_8.png", timeout=60000)
        page.wait_for_selector("text=/I read a \\d/", timeout=60000)
        print("streamlit      :", page.get_by_text("I read a").inner_text())
        page.screenshot(path=FIG / "embed_streamlit.png")

    print("page errors    :", errors or "none")
    browser.close()
