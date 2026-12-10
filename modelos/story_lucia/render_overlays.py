import sys, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
h = ((aqui / "overlays.html").read_text().replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri())
     .replace("__LI__", (M / "logo-branca.png").as_uri()).replace("__LIA__", (M / "logo-azul.png").as_uri()))
f = OUT / "_o.html"; f.write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready")
    for n in ["logo", "nome", "p_ano", "p_atend", "p_2027", "p_espaco", "fim", "fim2"]:
        pg.evaluate(f"render('{n}')"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(250)
        pg.screenshot(path=str(OUT / f"{n}.png"), omit_background=(not n.startswith("fim")))
    b.close()
f.unlink(); print("overlays ok")
