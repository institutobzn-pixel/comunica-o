"""Gera os PNGs do Reels v2: telas cheias (1080x1920) e etiquetas de nome recortadas no tamanho exato.
Uso: python3 render_overlays_v2.py <pasta_ov>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = (aqui.parent.parent / "marca").as_uri()
h = (aqui / "overlays.html").read_text().replace("__M__", M); f = OUT / "_ov.html"; f.write_text(h)
CHEIAS = ["titulo2", "f1", "f2", "f3", "titulo", "dia1", "dia2", "dia3", "parabens", "fim"]
TAGS = ["tag_marisa_p", "tag_aluna", "tag_juliana", "tag_roberto", "tag_diretora", "tag_vitoria"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    erros = []; pg.on("pageerror", lambda e: erros.append(str(e)))
    for n in CHEIAS + TAGS:
        pg.goto(f.as_uri() + "#" + n); pg.reload(); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        if n in TAGS:
            pg.locator("#t .tag").screenshot(path=str(OUT / f"{n}.png"), omit_background=True)
        else:
            pg.screenshot(path=str(OUT / f"{n}.png"), omit_background=True)
    b.close()
if erros: raise SystemExit(erros)
f.unlink(); print("ok")
