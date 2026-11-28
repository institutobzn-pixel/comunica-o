"""Renderiza o carrossel da graduação (10 slides 1080x1350). Uso: python3 render.py <pasta_fotos_hd> <saida_dir>"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright
HD, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
fotos = {int(p.stem): p.as_uri() for p in HD.glob("*.png") if p.stem.isdigit()}
h = ((aqui / "carrossel.html").read_text().replace("__FOTOS__", json.dumps(fotos)).replace("__FUNDO__", (M / "fundo-story.png").as_uri())
     .replace("__LOGO_INST__", (M / "logo-branca.png").as_uri()).replace("__LOGO_INST_AZUL__", (M / "logo-azul.png").as_uri()).replace("__LOGO_BZN__", (M / "logo-bzn-team.png").as_uri()))
pg_file = OUT / "_carrossel.html"; pg_file.write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto(pg_file.as_uri()); pg.evaluate("document.fonts.ready")
    for n in (int(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else range(1, 11))):
        pg.evaluate(f"render({n})"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f"slide-{n:02d}.png")); print("slide", n)
    b.close()
pg_file.unlink()
