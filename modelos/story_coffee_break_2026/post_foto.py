"""Post com foto — Coffee break do Curso de Camareiras. Gera feed 1080x1350 e story 1080x1920.
A foto entra sem filtro, sem correção de cor e sem IA, só recortada. Uso: python3 post_foto.py <foto> <pasta_saida> [agora]  (agora = texto menor "E agora está acontecendo o nosso Coffee break")"""
import sys, pathlib
from playwright.sync_api import sync_playwright
FOTO, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
AGORA = len(sys.argv) > 3 and sys.argv[3] == "agora"; PREF = "post-coffee-break-agora-16-12" if AGORA else "post-coffee-break-16-12"
aqui = pathlib.Path(__file__).resolve().parent; MARCA = aqui.parent.parent / "marca"
CSS = """@font-face{font-family:"InterD";font-weight:800;src:url("file:///usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")}
@font-face{font-family:"Inter";font-weight:600;src:url("file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf")}
@font-face{font-family:"PF";font-style:italic;font-weight:400 900;src:url("%s") format("woff2")}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:%dpx;overflow:hidden;background:url("%s") center/cover no-repeat;position:relative}
.g{position:absolute;left:0;right:0;top:0;height:%dpx;background:linear-gradient(180deg,rgba(0,8,24,.45),rgba(0,8,24,0))}
.logo{position:absolute;top:%dpx;left:60px;height:86px;filter:drop-shadow(0 3px 12px rgba(0,0,0,.45))}
.t{position:absolute;left:0;right:0;top:%dpx;text-align:center}
.box{display:inline-block;background:rgba(13,34,102,.94);border-radius:30px;padding:36px 70px 42px;box-shadow:0 18px 50px rgba(0,0,0,.35);color:#fff}
.pill{display:inline-block;background:rgba(255,255,255,.96);color:#0d2266;border-radius:999px;padding:16px 36px;font:800 38px InterD;box-shadow:0 12px 34px rgba(0,0,0,.25);margin-top:30px}"""
HTML_TITULO = """<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body><div class="g"></div>
<div class="t"><div class="box"><div style="font:600 28px Inter;letter-spacing:.22em;text-transform:uppercase;color:#7ac9ff">Hoje no Instituto BZN</div>
<div style="font-family:PF;font-style:italic;font-weight:600;font-size:112px;line-height:1.02;margin-top:14px">Coffee break</div></div><br>
<span class="pill">Curso de Camareiras</span></div></body></html>"""
HTML_AGORA = """<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body><div class="g"></div>
<div class="t"><div class="box" style="border-radius:24px;padding:24px 46px 28px"><div style="font:600 26px Inter;letter-spacing:.06em;color:#cfe4ff">E agora está acontecendo o nosso</div>
<div style="font-family:PF;font-style:italic;font-weight:600;font-size:76px;line-height:1.05;margin-top:6px">Coffee break</div></div></div></body></html>"""
HTML = HTML_AGORA if AGORA else HTML_TITULO
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for nome, h, gh, ly, ty in [("feed", 1350, 420, 56, 170), ("story", 1920, 520, 200, 420)]:
        css = CSS % ((MARCA / "PlayfairDisplay-Italic.woff2").as_uri(), h, FOTO.as_uri(), gh, ly, ty)
        f = OUT / "_p.html"; f.write_text(HTML % css)
        pg = b.new_page(viewport={"width": 1080, "height": h}); pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f"coffee-break-{nome}.png")); pg.close(); f.unlink()
    b.close()
for n in ["feed", "story"]:
    from PIL import Image
    Image.open(OUT / f"coffee-break-{n}.png").convert("RGB").save(OUT / f"{PREF}-{n}.jpg", quality=95, subsampling=0)
    (OUT / f"coffee-break-{n}.png").unlink()
print("ok")
