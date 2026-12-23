"""Posts de Natal 2026 e Ano Novo 2027 — versões alegres (cores vivas, enfeites desenhados, sem IA, sem pessoas, sem confete).
Feed 1080x1350 e story 1080x1920. Uso: python3 render.py <pasta_saida>"""
import sys, pathlib, json
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
BOLAS_F = [[90, 120, 34, "r"], [215, 230, 40, "g"], [340, 90, 28, "a"], [740, 90, 28, "b"], [865, 220, 40, "r"], [990, 130, 34, "g"]]
BOLAS_S = [[90, 260, 38, "r"], [220, 400, 44, "g"], [345, 220, 30, "a"], [735, 220, 30, "b"], [860, 390, 44, "r"], [990, 270, 38, "g"]]
SERP_F = [["M-20 230 C 80 90, 170 290, 260 110 S 330 10, 360 -20", 0], ["M760 -20 C 820 110, 920 40, 970 150 S 1040 280, 1110 230", 2],
          ["M-30 760 C 60 700, 120 820, 40 880", 1], ["M1110 700 C 1010 660, 1000 780, 1080 820", 3]]
SERP_S = [["M-20 380 C 90 220, 190 440, 280 240 S 350 90, 380 -20", 0], ["M760 -20 C 830 170, 930 70, 980 230 S 1050 380, 1110 330", 2],
          ["M-30 1110 C 70 1040, 130 1180, 40 1250", 1], ["M1110 1060 C 1000 1020, 990 1150, 1080 1200", 3]]
EST_F = [[120, 330, 22, 1], [960, 330, 26, 0], [470, 60, 16, 3], [1000, 520, 14, 2], [70, 560, 14, 3]]
EST_S = [[60, 600, 24, 1], [1022, 600, 26, 0], [470, 150, 18, 3], [1000, 840, 16, 2], [70, 880, 16, 3]]
TRAB = {
  "natal": {"feed": dict(H=1350, BH=300, T1=470, T2=760, SC=1.0, SY=280, BOLAS=BOLAS_F),
            "story": dict(H=1920, BH=420, T1=780, T2=1110, SC=1.2, SY=520, BOLAS=BOLAS_S)},
  "ano_novo": {"feed": dict(H=1350, BH=300, FA=300, T0=110, T1=170, T2=500, T3=680, SERP=SERP_F, EST=EST_F),
               "story": dict(H=1920, BH=420, FA=340, T0=300, T1=370, T2=760, T3=960, SERP=SERP_S, EST=EST_S)}}
css = (aqui / "base.css").read_text()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
    for arte, fmts in TRAB.items():
        for nome, v in fmts.items():
            h = (aqui / f"{arte}.html").read_text().replace("__CSS__", css)
            h = h.replace("__PF__", (M / "PlayfairDisplay-Italic.woff2").as_uri()).replace("__LI__", (M / "logo-branca.png").as_uri())
            for k, x in v.items(): h = h.replace(f"__{k}__", json.dumps(x) if isinstance(x, list) else str(x))
            f = OUT / "_p.html"; f.write_text(h)
            pg = b.new_page(viewport={"width": 1080, "height": v["H"]}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
            if errs: raise SystemExit(errs)
            pg.screenshot(path=str(OUT / "_p.png")); pg.close(); f.unlink()
            Image.open(OUT / "_p.png").convert("RGB").save(OUT / f"post-{arte.replace('_', '-')}-alegre-{nome}.jpg", quality=95, subsampling=0)
    (OUT / "_p.png").unlink(); b.close()
print("ok")
