"""Fotos da Entrega de Certificados (18/12/2026) para os stories: as 3 imagens que a equipe mandou (2 fotos cada, já em formato de story),
só com o texto "Entrega de Certificados" sobre a emenda entre as fotos. Sem filtro, sem IA, tamanho original.
Uso: python3 fotos_texto.py <pasta_fotos> <pasta_saida>"""
import sys, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
F, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
M = pathlib.Path(__file__).resolve().parent.parent.parent / "marca"
FOTOS = ["169FFD35-E273-41A4-A503-48AE4C6C7A41", "C7B88A76-1C90-47C5-9760-65A0571D7C7A", "DEC2EBA6-13C5-4DFC-92CE-7511CE719165"]
CORTE = 1147   # emenda entre a foto de cima e a de baixo
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:PF;font-style:italic;font-weight:400 900;src:url("{(M / 'PlayfairDisplay-Italic.woff2').as_uri()}") format("woff2")}}
*{{margin:0;padding:0}} html,body{{width:1290px;height:200px;background:transparent}}
div{{position:absolute;left:0;right:0;top:0;height:200px;display:flex;align-items:center;justify-content:center}}
span{{background:rgba(13,34,102,.95);color:#fff;border-radius:999px;padding:14px 64px 22px;font-family:PF;font-style:italic;font-weight:600;font-size:76px;box-shadow:0 12px 34px rgba(0,0,0,.35)}}
</style></head><body><div><span>Entrega de Certificados</span></div></body></html>"""
tmp = OUT / "_t.html"; tmp.write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1290, "height": 200})
    pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / "_t.png"), omit_background=True); b.close()
txt = Image.open(OUT / "_t.png").convert("RGBA")
for i, n in enumerate(FOTOS, 1):
    im = Image.open(F / f"{n}.jpeg").convert("RGBA")
    im.alpha_composite(txt, (0, CORTE - 100))
    im.convert("RGB").save(OUT / f"entrega-certificados-18-12-{i}.jpg", quality=95, subsampling=0)
tmp.unlink(); (OUT / "_t.png").unlink(); print("ok")
