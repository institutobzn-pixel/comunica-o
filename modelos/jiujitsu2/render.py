"""Carrossel da graduação (v2): fotos do usuário SEM edição (só redimensionadas), texto elegante. 
Uso: python3 render.py <pasta_fotos> <saida_dir>"""
import sys, json, pathlib, shutil
from PIL import Image
from playwright.sync_api import sync_playwright
F, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
PREP = OUT / "_prep"; PREP.mkdir(exist_ok=True); fotos = {}
def prep(nome, src, W, H, py=.5):
    im = Image.open(src).convert("RGB"); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, round((im.height - H) * py); im.crop((x0, y0, x0 + W, y0 + H)).save(PREP / f"{nome}.png")
    return (PREP / f"{nome}.png").as_uri()
fotos["capa"] = prep("capa", F / "30.jpg", 1080, 1350)
for k in (38, 39, 41, 40, 32, 27, 28): fotos[k] = prep(str(k), F / f"{k}.jpg", 960, 960)
for k in (34, 35, 36, 37): fotos[k] = prep(str(k), F / f"{k}.jpg", 468, 468)
h = ((aqui / "carrossel.html").read_text().replace("__FOTOS__", json.dumps({str(k): v for k, v in fotos.items()}))
     .replace("__LOGO_INST__", (M / "logo-branca.png").as_uri()).replace("__LOGO_INST_AZUL__", (M / "logo-azul.png").as_uri()).replace("__LOGO_BZN__", (M / "logo-bzn-team.png").as_uri()))
pg_file = OUT / "_c.html"; pg_file.write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto(pg_file.as_uri()); pg.evaluate("document.fonts.ready")
    for n in range(1, 11):
        pg.evaluate(f"render({n})"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / f"slide-{n:02d}.png")); print("slide", n)
    b.close()
pg_file.unlink(); shutil.rmtree(PREP)
