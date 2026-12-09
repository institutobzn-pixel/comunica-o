"""Renderiza os gráficos animados (título JIU JITSU e final com logos) em sequências PNG -> .mov com alfa."""
import sys, pathlib, subprocess, shutil
from playwright.sync_api import sync_playwright
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; M = aqui.parent.parent / "marca"
h = (aqui / "graficos.html").read_text().replace("__LI__", (M / "logo-branca.png").as_uri()).replace("__LB__", (M / "logo-bzn-team.png").as_uri())
f = OUT / "_g.html"; f.write_text(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
    for nome, dur in (("titulo", 3.6), ("fim", 5.0)):
        d = OUT / nome; shutil.rmtree(d, ignore_errors=True); d.mkdir()
        for i in range(int(dur * 30)):
            pg.evaluate(f"{nome}({i / 30:.4f})"); pg.screenshot(path=str(d / f"{i:04d}.png"), omit_background=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", str(d / "%04d.png"), "-c:v", "png", "-pix_fmt", "rgba", str(OUT / f"{nome}.mov")], check=True)
        shutil.rmtree(d); print(nome, "ok")
    b.close()
f.unlink()
