"""Cartão de Boas Festas para os VOLUNTÁRIOS (Natal 2026 + Ano Novo 2027), para enviar no WhatsApp e no status.
Cores e letra do Instituto (azul-marinho do logo #0B2058, fonte Inter como no logo) com dourado; foto real do Unsplash (sem IA, sem pessoas); Números 6:24.
Saídas: cartão 1080x1350 e status 1080x1920. Uso: python3 render.py <pasta_saida>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
FOTO = aqui.parent / "post_festas_foto_2026" / "fotos" / "natal-bola-dourada-unsplash.jpg"
F = {"cartao": dict(H=1350, POS="78% 35%", LH=120, TL=64, TB=700), "status": dict(H=1920, POS="80% 38%", LH=140, TL=220, TB=1200)}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for nome, v in F.items():
        h = (aqui / "card.html").read_text().replace("__FOTO__", FOTO.as_uri()).replace("__LI__", (M / "logo-branca.png").as_uri())
        for k, x in v.items(): h = h.replace(f"__{k}__", str(x))
        f = OUT / "_p.html"; f.write_text(h)
        pg = b.new_page(viewport={"width": 1080, "height": v["H"]}); pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "_p.png")); pg.close(); f.unlink()
        Image.open(OUT / "_p.png").convert("RGB").save(OUT / f"boas-festas-2026-voluntarios-{nome}.jpg", quality=95, subsampling=0)
    (OUT / "_p.png").unlink(); b.close()
print("ok")
