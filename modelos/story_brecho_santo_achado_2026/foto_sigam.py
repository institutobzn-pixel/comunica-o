"""Story com foto: "Sigam o Santo Achado" (17/12/2026). A equipe coloca o @ do brechó depois, pelo adesivo de menção do Instagram.
Foto sem filtro, sem correção de cor e sem IA, só recortada para 9:16. Uso: python3 foto_sigam.py <foto> <saida.jpg>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
FOTO, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
aqui = pathlib.Path(__file__).resolve().parent; MARCA = aqui.parent.parent / "marca"; FONTS = "/usr/share/fonts/opentype/inter"
H = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"InterD";font-weight:800;src:url("file://{FONTS}/InterDisplay-ExtraBold.otf")}}
@font-face{{font-family:"Inter";font-weight:600;src:url("file://{FONTS}/Inter-SemiBold.otf")}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400 900;src:url("{(MARCA / 'PlayfairDisplay-Italic.woff2').as_uri()}") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:url("{FOTO.as_uri()}") 62% center/cover no-repeat}}
</style></head><body>
<div style="position:absolute;left:0;right:0;top:0;height:640px;background:linear-gradient(180deg,rgba(0,8,24,.42),rgba(0,8,24,0))"></div>
<img src="{(MARCA / 'logo-branca.png').as_uri()}" style="position:absolute;top:200px;left:60px;height:80px;filter:drop-shadow(0 3px 12px rgba(0,0,0,.45))">
<div style="position:absolute;left:0;right:0;top:305px;text-align:center">
 <div style="display:inline-block;background:rgba(13,34,102,.93);border-radius:28px;padding:26px 60px 34px;box-shadow:0 16px 44px rgba(0,0,0,.32);color:#fff">
  <div style="font:600 30px Inter;letter-spacing:.2em;color:#7ac9ff">SIGAM O</div>
  <div style="font-family:PF;font-style:italic;font-weight:600;font-size:96px;line-height:1.05;margin-top:8px">Santo Achado</div></div></div>
</body></html>"""
f = OUT.with_suffix(".html"); f.write_text(H)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    png = OUT.with_suffix(".png"); pg.screenshot(path=str(png)); b.close()
f.unlink(); Image.open(png).convert("RGB").save(OUT, quality=95, subsampling=0); png.unlink(); print("ok", OUT)
