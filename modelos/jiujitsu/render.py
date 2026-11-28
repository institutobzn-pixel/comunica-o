"""Renderiza o carrossel da graduação (10 slides 1080x1350). Uso: python3 render.py <pasta_fotos_hd> <saida_dir>"""
import sys, json, pathlib
from playwright.sync_api import sync_playwright
HD, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
from PIL import Image, ImageFilter
# cada foto já no tamanho exato em que aparece no slide (Lanczos + nitidez final): o navegador não reamostra
USO = {16: (1080, 1350, .5, .3), 17: (1080, 1350, .55, .4), 19: (1080, 1350, .45, .4), 10: (1080, 1350, .5, .45), 8: (1080, 1350, .5, .4),
       20: (1080, 1350, .5, .55), 5: (1080, 1350, .5, .5), 6: (1080, 1350, .5, .45), 9: (457, 397, .5, .45), 13: (457, 397, .5, .45),
       14: (457, 397, .5, .45), 15: (457, 397, .5, .45)}
# fotos melhoradas enviadas pelo usuário (usadas como vieram, sem mexer); as demais saem da pasta HD
NOVAS = pathlib.Path(sys.argv[4]).resolve() if len(sys.argv) > 4 else None
TROCA = {9: "22.jpg", 6: "23.jpg", 8: "25.jpg", 5: "26.jpg"}
PREP = OUT / "_prep"; PREP.mkdir(exist_ok=True); fotos = {}
def cobre(im, W, H, px, py):
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = round((im.width - W) * px), round((im.height - H) * py); return im.crop((x0, y0, x0 + W, y0 + H))
for k, (W, H, px, py) in USO.items():
    src = NOVAS / TROCA[k] if NOVAS and k in TROCA else HD / f"{k}.png"
    im = Image.open(src).convert("RGB")
    if W == 1080 and H == 1350 and im.width / im.height > 1.05:
        # foto larga: inteira na largura (ninguém cortado), fundo com a própria foto desfocada
        fundo = cobre(im, W, H, .5, .5).filter(ImageFilter.GaussianBlur(40)); fundo = Image.blend(fundo, Image.new("RGB", (W, H), (6, 14, 34)), .45)
        fh = round(W * im.height / im.width); f = im.resize((W, fh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.0, percent=50, threshold=2))
        m = Image.new("L", (W, fh), 255); px_ = m.load(); fade = 140
        for y in range(fh - fade, fh):
            v = int(255 * (fh - y) / fade)
            for x in range(W): px_[x, y] = v
        y0 = 70; fundo.paste(f, (0, y0), m); im = fundo
    else:
        im = cobre(im, W, H, px, py)
        if src.parent == HD: im = im.filter(ImageFilter.UnsharpMask(radius=1.1, percent=70, threshold=2))
    f = PREP / f"{k}.png"; im.save(f); fotos[k] = f.as_uri()
h = ((aqui / "carrossel.html").read_text().replace("__FOTOS__", json.dumps(fotos)).replace("__FUNDO__", (M / "fundo-story.png").as_uri())
     .replace("__LOGO_INST__", (M / "logo-branca.png").as_uri()).replace("__LOGO_INST_AZUL__", (M / "logo-azul.png").as_uri()).replace("__LOGO_BZN__", (M / "logo-bzn-team.png").as_uri()))
pg_file = OUT / "_carrossel.html"; pg_file.write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1350})
    pg.goto(pg_file.as_uri()); pg.evaluate("document.fonts.ready")
    for n in (int(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "todos" else range(1, 11))):
        pg.evaluate(f"render({n})"); pg.wait_for_load_state("networkidle"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / f"slide-{n:02d}.png")); print("slide", n)
    b.close()
pg_file.unlink()
import shutil; shutil.rmtree(PREP)
