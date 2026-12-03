import sys, pathlib
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
h = (aqui / "overlays.html").read_text().replace("__LI__", (M / "logo-branca.png").as_uri()).replace("__LIA__", (M / "logo-azul.png").as_uri()).replace("__LB__", (M / "logo-bzn-team.png").as_uri())
f = OUT / "_o.html"; f.write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready")
    for n in ["logos", "hook", "curso", "nome", "p_turma", "p_reserva", "p_plan", "p_decisao", "p_org", "nome_martin", "nome_marcia", "foto", "fim"]:
        pg.evaluate(f"render('{n}')"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(300)
        pg.screenshot(path=str(OUT / f"{n}.png"), omit_background=(n != "fim")); print(n)
    b.close()
f.unlink()
