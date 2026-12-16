"""Post com foto — Coffee break do Curso de Camareiras. Gera feed 1080x1350 e story 1080x1920.
A foto entra sem filtro, sem correção de cor e sem IA, só recortada. Uso: python3 post_foto.py <foto> <pasta_saida>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
FOTO, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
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
HTML = """<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body><div class="g"></div>
<div class="t"><div class="box"><div style="font:600 28px Inter;letter-spacing:.22em;text-transform:uppercase;color:#7ac9ff">Hoje no Instituto BZN</div>
<div style="font-family:PF;font-style:italic;font-weight:600;font-size:112px;line-height:1.02;margin-top:14px">Coffee break</div></div><br>
<span class="pill">Curso de Camareiras</span></div></body></html>"""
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
    Image.open(OUT / f"coffee-break-{n}.png").convert("RGB").save(OUT / f"post-coffee-break-16-12-{n}.jpg", quality=95, subsampling=0)
    (OUT / f"coffee-break-{n}.png").unlink()
print("ok")
