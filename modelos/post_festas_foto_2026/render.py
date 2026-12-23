"""Posts de Natal 2026 e Ano Novo 2027 com fotos reais (Unsplash, sem IA, sem pessoas; nos fogos, só o tom dourado e azul), nas cores do Instituto: azul e dourado, com o logo em destaque.
Feed 1080x1350 e story 1080x1920. Uso: python3 render.py <pasta_saida>"""
import sys, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
NATAL = ('<div class="sub">NATAL 2026</div><div class="tit ouro" style="margin-top:10px">Feliz Natal</div>'
         '<div class="ver" style="margin-top:18px">“Porque um menino nos nasceu,<br>um filho se nos deu.”</div><div class="ref">ISAÍAS 9:6</div>'
         '<div class="txt">Que o amor de Jesus encha de paz,<br>fé e esperança cada lar.</div>')
ANO = ('<div class="ano ouro">2027</div><div class="tit" style="margin-top:4px;color:#fff;font-size:96px">Feliz Ano Novo</div>'
       '<div class="ver" style="margin-top:18px">“As suas misericórdias não têm fim;<br>renovam-se cada manhã.”</div><div class="ref">LAMENTAÇÕES 3:22-23</div>'
       '<div class="txt">Que 2027 seja um ano de novos começos,<br>fé e muitas conquistas.</div>')
TRAB = {
  "natal": dict(FOTO="natal-bola-dourada-unsplash.jpg", CORPO=NATAL, FILTRO="none",
                feed=dict(H=1350, POS="78% 40%", LH=120, TL=70, TB=720, FT=136, FA=0),
                story=dict(H=1920, POS="80% 40%", LH=140, TL=230, TB=1230, FT=150, FA=0)),
  "ano-novo": dict(FOTO="fogos-ceu-azul-unsplash.jpg", CORPO=ANO, FILTRO="url(#duo)",   # fogos em dourado sobre céu azul
                feed=dict(H=1350, POS="56% 30%", LH=120, TL=70, TB=650, FT=96, FA=220),
                story=dict(H=1920, POS="56% 30%", LH=140, TL=230, TB=1080, FT=96, FA=250))}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for arte, t in TRAB.items():
        for nome in ("feed", "story"):
            v = t[nome]
            h = (aqui / "post.html").read_text().replace("__CORPO__", t["CORPO"]).replace("__FOTO__", (aqui / "fotos" / t["FOTO"]).as_uri()).replace("__FILTRO__", t["FILTRO"])
            h = h.replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri()).replace("__LI__", (M / "logo-branca.png").as_uri())
            for k, x in v.items(): h = h.replace(f"__{k}__", str(x))
            f = OUT / "_p.html"; f.write_text(h)
            pg = b.new_page(viewport={"width": 1080, "height": v["H"]}); pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(500)
            pg.screenshot(path=str(OUT / "_p.png")); pg.close(); f.unlink()
            Image.open(OUT / "_p.png").convert("RGB").save(OUT / f"post-{arte}-foto-{nome}.jpg", quality=95, subsampling=0)
    (OUT / "_p.png").unlink(); b.close()
print("ok")
