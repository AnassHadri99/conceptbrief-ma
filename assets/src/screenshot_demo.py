import sys, asyncio
from playwright.sync_api import sync_playwright
ex = sys.argv[1] if len(sys.argv)>1 else None
out = sys.argv[2] if len(sys.argv)>2 else "/home/user/shots/app.png"
k = sys.argv[3] if len(sys.argv)>3 else None
gloss_off = len(sys.argv)>4 and sys.argv[4]=="nogloss"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(viewport={"width":1440,"height":900}, device_scale_factor=2)
    pg.goto("http://127.0.0.1:7860/?__theme=dark", wait_until="networkidle")
    pg.wait_for_selector(".kpis", timeout=300000)
    if ex:
        pg.get_by_role("button", name=ex).click()
    if k:
        pg.locator("input[type=number]").first.fill(k); pg.keyboard.press("Enter")
    if gloss_off:
        pg.get_by_label("Glossaire usine (termes darija → français)").uncheck()
    if ex or k or gloss_off:
        old = pg.locator(".kpis").inner_text()
        pg.locator("#go").click()
        pg.wait_for_timeout(1500)
        pg.wait_for_function("() => !document.querySelector('.progress-text') && document.querySelector('.kpis')", timeout=300000)
        pg.wait_for_timeout(1000)
    pg.screenshot(path=out, full_page=True)
    base=out[:-4]
    pg.locator(".brief").screenshot(path=base+"_brief.png")
    pg.locator(".grid2 .panel").nth(0).screenshot(path=base+"_src.png")
    pg.locator(".grid2 .panel").nth(1).screenshot(path=base+"_map.png")
    pg.locator(".kpis").screenshot(path=base+"_kpis.png")
    print(pg.locator(".brief").inner_text())
    b.close()
