"""Post de Ano Novo 2027 do Instituto BZN — feed 1080x1350 e story 1080x1920. Fogos desenhados em traço, "2027" dourado e Lamentações 3:22-23.
Sem IA e sem pessoas. Uso: python3 render.py <pasta_saida>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
FORMATOS = {"feed": dict(H=1350, T0=150, T1=470, T2=700, T3=930, T4=1190, FOGOS=[[200, 150, 120, 22, 0], [880, 120, 95, 18, 2], [975, 420, 60, 14, 1], [105, 430, 55, 14, 1]]),
            "story": dict(H=1920, T0=420, T1=760, T2=1010, T3=1250, T4=1600, FOGOS=[[220, 300, 140, 24, 0], [860, 230, 110, 20, 2], [980, 700, 60, 14, 1], [100, 720, 55, 14, 1]])}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for nome, v in FORMATOS.items():
        h = (aqui / "post.html").read_text().replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri()).replace("__LI__", (M / "logo-branca.png").as_uri())
        for k, x in v.items(): h = h.replace(f"__{k}__", str(x))
        f = OUT / "_p.html"; f.write_text(h)
        pg = b.new_page(viewport={"width": 1080, "height": v["H"]}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        if errs: raise SystemExit(errs)
        pg.screenshot(path=str(OUT / f"_{nome}.png")); pg.close(); f.unlink()
        Image.open(OUT / f"_{nome}.png").convert("RGB").save(OUT / f"post-ano-novo-2027-{nome}.jpg", quality=95, subsampling=0); (OUT / f"_{nome}.png").unlink()
    b.close()
print("ok")
