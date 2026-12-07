import sys, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
h = ((aqui / "overlays.html").read_text().replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri())
     .replace("__LI__", (M / "logo-branca.png").as_uri()).replace("__LB__", (M / "logo-bzn-team.png").as_uri()))
f = OUT / "_o.html"; f.write_text(h)
NOMES = ["titulo", "nome_marcos", "nome_gabriel", "nome_thalia", "nome_anderson", "grad", "fim1", "fim2", "fim3", "assinatura"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready")
    for n in NOMES:
        pg.evaluate(f"render('{n}')"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(250)
        pg.screenshot(path=str(OUT / f"{n}.png"), omit_background=(n != "assinatura"))
    b.close()
f.unlink(); print("overlays ok")
