"""Post de Natal 2026 do Instituto BZN — feed 1080x1350 e story 1080x1920. Arte desenhada (árvore de luzes), sem IA e sem pessoas.
Uso: python3 render.py <pasta_saida>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
FORMATOS = {"feed": dict(H=1350, TT=150, TB=600, HW=250, T1=670, T2=900, T3=1190),
            "story": dict(H=1920, TT=330, TB=900, HW=310, T1=980, T2=1220, T3=1580)}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for nome, v in FORMATOS.items():
        h = (aqui / "post.html").read_text().replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri()).replace("__LI__", (M / "logo-branca.png").as_uri())
        for k, x in v.items(): h = h.replace(f"__{k}__", str(x))
        f = OUT / "_p.html"; f.write_text(h)
        pg = b.new_page(viewport={"width": 1080, "height": v["H"]}); pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / f"post-natal-2026-{nome}.png")); pg.close(); f.unlink()
    b.close()
print("ok")
