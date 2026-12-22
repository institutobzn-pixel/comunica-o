"""Post de Natal 2026 (versão cristã) do Instituto BZN — feed 1080x1350 e story 1080x1920.
Presépio desenhado em traço (estrela de Belém, estábulo, manjedoura) e Isaías 9:6. Sem IA e sem pessoas.
Uso: python3 render_cristao.py <pasta_saida>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
FORMATOS = {"feed": dict(H=1350, SY=20, T1=600, T2=815, T3=1010, T4=1200),
            "story": dict(H=1920, SY=220, T1=860, T2=1090, T3=1310, T4=1600)}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for nome, v in FORMATOS.items():
        h = (aqui / "post_cristao.html").read_text().replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri()).replace("__LI__", (M / "logo-branca.png").as_uri())
        for k, x in v.items(): h = h.replace(f"__{k}__", str(x))
        f = OUT / "_p.html"; f.write_text(h)
        pg = b.new_page(viewport={"width": 1080, "height": v["H"]}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        if errs: raise SystemExit(errs)
        pg.screenshot(path=str(OUT / f"_{nome}.png")); pg.close(); f.unlink()
    b.close()
from PIL import Image
for nome in FORMATOS:
    Image.open(OUT / f"_{nome}.png").convert("RGB").save(OUT / f"post-natal-2026-cristao-{nome}.jpg", quality=95, subsampling=0); (OUT / f"_{nome}.png").unlink()
print("ok")
