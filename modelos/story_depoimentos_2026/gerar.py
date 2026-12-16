"""Story de depoimento escrito — Instituto BZN. 1080x1920 JPG.
Nunca inventar falas: o texto vem sempre da equipe, exatamente como a pessoa disse.
Uso: python3 gerar.py "<depoimento>" "<nome>" "<curso ou evento>" <saida.jpg> [foto.jpg]"""
import sys, pathlib, html
from playwright.sync_api import sync_playwright
from PIL import Image
TXT, NOME, CURSO, OUT = sys.argv[1:5]; FOTO = pathlib.Path(sys.argv[5]).resolve().as_uri() if len(sys.argv) > 5 else None
aqui = pathlib.Path(__file__).resolve().parent; MARCA = aqui.parent.parent / "marca"
n = len(TXT); fs = 64 if n < 120 else 54 if n < 220 else 46 if n < 340 else 40
foto = f'<div class="foto" style="background-image:url({FOTO})"></div>' if FOTO else ""
H = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"InterD";font-weight:800;src:url("file:///usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf")}}
@font-face{{font-family:"Inter";font-weight:500;src:url("file:///usr/share/fonts/opentype/inter/Inter-Medium.otf")}}
@font-face{{font-family:"Inter";font-weight:600;src:url("file:///usr/share/fonts/opentype/inter/Inter-SemiBold.otf")}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400 900;src:url("{(MARCA / 'PlayfairDisplay-Italic.woff2').as_uri()}") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;font-family:Inter;
 background:radial-gradient(900px 700px at 85% 8%,rgba(122,201,255,.35),transparent 60%),radial-gradient(800px 800px at 0% 100%,rgba(31,79,216,.55),transparent 60%),linear-gradient(170deg,#1d3aa6 0%,#0d2266 55%,#081845 100%)}}
.logo{{position:absolute;top:200px;left:80px;height:92px}}
.tag{{position:absolute;top:214px;right:80px;color:#7ac9ff;font:600 26px Inter;letter-spacing:.22em;text-transform:uppercase}}
.card{{position:absolute;left:70px;right:70px;top:50%;transform:translateY(-46%);background:#fff;border-radius:44px;padding:120px 76px 76px;box-shadow:0 40px 90px rgba(0,0,0,.35)}}
.aspas{{position:absolute;top:-70px;left:64px;width:150px;height:150px;border-radius:50%;background:#1f4fd8;color:#fff;font:italic 700 200px/1 PF;text-align:center;padding-top:22px;box-shadow:0 16px 40px rgba(31,79,216,.45)}}
.txt{{font:500 {fs}px/1.38 Inter;color:#0d2266;letter-spacing:-.005em}}
.pe{{display:flex;align-items:center;gap:30px;margin-top:64px;padding-top:44px;border-top:3px solid #e3e9f8}}
.foto{{width:150px;height:150px;border-radius:50%;background:center/cover no-repeat;border:6px solid #7ac9ff;flex:none}}
.nome{{font:italic 700 64px/1.05 PF;color:#1f4fd8}}
.curso{{font:600 30px Inter;color:#5a6a99;margin-top:10px}}
.handle{{position:absolute;bottom:250px;left:0;right:0;text-align:center}}
.handle span{{display:inline-block;background:rgba(255,255,255,.12);border:2px solid rgba(255,255,255,.35);color:#fff;font:600 34px Inter;border-radius:999px;padding:18px 44px}}
</style></head><body>
<img class="logo" src="{(MARCA / 'logo-branca.png').as_uri()}"><div class="tag">Depoimento</div>
<div class="card"><div class="aspas">“</div><div class="txt">{html.escape(TXT)}</div>
<div class="pe">{foto}<div><div class="nome">{html.escape(NOME)}</div><div class="curso">{html.escape(CURSO)}</div></div></div></div>
<div class="handle"><span>@institutobzn</span></div></body></html>"""
f = pathlib.Path(OUT).with_suffix(".html"); f.write_text(H)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    png = pathlib.Path(OUT).with_suffix(".png"); pg.screenshot(path=str(png)); b.close()
f.unlink(); Image.open(png).convert("RGB").save(OUT, quality=95, subsampling=0); png.unlink(); print("ok", OUT)
