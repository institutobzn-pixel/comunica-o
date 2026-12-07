"""Gera a moldura do destaque 'depoimentos alunos – Jiu-Jitsu' (PNG com janela transparente para o vídeo).
Uso: python3 moldura.py <saida.png>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
h = ((aqui / "moldura.html").read_text().replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri())
     .replace("__LI__", (M / "logo-branca.png").as_uri()).replace("__LB__", (M / "logo-bzn-team.png").as_uri()))
f = pathlib.Path(sys.argv[1]).with_suffix(".html"); f.write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
    pg.screenshot(path=sys.argv[1], omit_background=True); b.close()
f.unlink(); print("ok")
