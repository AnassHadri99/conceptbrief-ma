import sys
from playwright.sync_api import sync_playwright
out=sys.argv[1]; tab=int(sys.argv[2]) if len(sys.argv)>2 else 0; target=sys.argv[3] if len(sys.argv)>3 else "fr"; gloss=sys.argv[4] if len(sys.argv)>4 else "on"
W,H=(int(x) for x in (sys.argv[5] if len(sys.argv)>5 else "1600x1000").split("x"))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":W,"height":H},device_scale_factor=2)
    pg.goto("http://127.0.0.1:8000/")
    pg.add_style_tag(content="*{animation:none!important;transition:none!important} .panel{backdrop-filter:none!important}")
    pg.wait_for_selector("body[data-ready='1']",timeout=600000)
    def wait():
        pg.wait_for_timeout(300); pg.wait_for_function("()=>!document.querySelector('#app').classList.contains('loading')",timeout=600000); pg.wait_for_timeout(1200)
    pg.locator("#run").click(); wait()   # warm run: timing without model loading
    if tab: pg.locator(".tab").nth(tab).click(); wait()
    if target=="en": pg.locator("#target button[data-v=en]").click(); wait()
    if gloss=="off": pg.locator("#gloss").click(); wait()
    pg.screenshot(path=out)
    base=out[:-4]
    for name,sel in [("in","#inPanel"),("space",".stage .panel:nth-child(2)"),("brief",".panel.out"),("kpis","#kpis")]:
        pg.locator(sel).screenshot(path=f"{base}_{name}.png")
    print(pg.locator("#brief").inner_text()[:600])
    b.close()
