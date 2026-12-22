"""Post de Ano Novo 2027, versão profissional (editorial, fundo claro, tipografia fina, faixa azul com Lamentações 3:22-23).
Feed 1080x1350 e story 1080x1920. Sem IA e sem pessoas. Uso: python3 render_pro.py <pasta_saida>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
FORMATOS = {"feed": dict(H=1350, TOP=90, T1=250, FA=330, T2=600, T3=650, T4=790, BH=300),
            "story": dict(H=1920, TOP=230, T1=500, FA=400, T2=920, T3=985, T4=1135, BH=440)}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for nome, v in FORMATOS.items():
        h = (aqui / "post_pro.html").read_text().replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri()).replace("__LIA__", (M / "logo-azul.png").as_uri())
        for k, x in v.items(): h = h.replace(f"__{k}__", str(x))
        f = OUT / "_p.html"; f.write_text(h)
        pg = b.new_page(viewport={"width": 1080, "height": v["H"]}); pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / f"_{nome}.png")); pg.close(); f.unlink()
        Image.open(OUT / f"_{nome}.png").convert("RGB").save(OUT / f"post-ano-novo-2027-pro-{nome}.jpg", quality=95, subsampling=0); (OUT / f"_{nome}.png").unlink()
    b.close()
print("ok")
