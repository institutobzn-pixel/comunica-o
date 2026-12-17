"""Story "vitrine" do Brechó Santo Achado (17/12/2026): só as peças, sem pessoas.
Fundo claro, vídeo numa moldura branca com sombra, nome do tipo de peça em etiqueta, final em preto.
Vídeo sem filtro, sem correção de cor e sem IA; som original baixinho.
Uso: python3 montar_vitrine.py <video.mp4> <pasta_trabalho> <saida.mp4>"""
import sys, subprocess, pathlib
V, W, OUT = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]; W.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; MARCA = aqui.parent.parent / "marca"; FONTS = "/usr/share/fonts/opentype/inter"
CENAS = [(0.2, 4.4, "Roupas"), (12.3, 4.4, "Calças"), (18.4, 4.2, "Calças"), (29.2, 2.8, "Acessórios"), (46.3, 4.5, "Roupas")]   # só peças
XF = 0.5; PRETO = 1.3
FX, FY, FW, FH, CY = 110, 440, 860, 1146, 240
ini = []; t = 0
for c in CENAS: ini.append(t); t += c[1] - XF
T_FIM = t + XF; DUR = T_FIM + PRETO
CSS = f"""@font-face{{font-family:"InterD";font-weight:800;src:url("file://{FONTS}/InterDisplay-ExtraBold.otf")}}
@font-face{{font-family:"Inter";font-weight:600;src:url("file://{FONTS}/Inter-SemiBold.otf")}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400 900;src:url("{(MARCA / 'PlayfairDisplay-Italic.woff2').as_uri()}") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:transparent}}"""
fundo = f"""<div style="position:absolute;inset:0;background:radial-gradient(900px 600px at 50% 0%,#ffffff,transparent 70%),linear-gradient(180deg,#f7f3ec 0%,#efe7da 100%)"></div>
<img src="{(MARCA / 'logo-azul.png').as_uri()}" style="position:absolute;top:150px;left:90px;height:66px">
<div style="position:absolute;top:166px;right:90px;color:#1f4fd8;font:600 24px Inter;letter-spacing:.2em">HOJE NO INSTITUTO BZN</div>
<div style="position:absolute;top:262px;left:0;right:0;text-align:center;color:#0d2266;font:italic 700 98px/1 PF">Brechó Santo Achado</div>
<div style="position:absolute;left:{FX - 16}px;top:{FY - 16}px;width:{FW + 32}px;height:{FH + 32}px;border-radius:34px;background:#fff;box-shadow:0 30px 70px rgba(60,40,10,.22)"></div>
<div style="position:absolute;top:{FY + FH + 110}px;left:0;right:0;text-align:center;color:#0d2266;font:600 40px Inter">Venha conferir as peças!</div>
<div style="position:absolute;top:{FY + FH + 180}px;left:0;right:0;text-align:center;color:#1f4fd8;font:600 30px Inter">@institutobzn</div>"""
ARTES = {"fundo": fundo, "mascara": f'<div style="position:absolute;left:0;top:0;width:{FW}px;height:{FH}px;border-radius:22px;background:#fff"></div>'}
grupos = []   # etiquetas: junta cenas seguidas com o mesmo nome
for i, c in enumerate(CENAS):
    if grupos and grupos[-1][2] == c[2]: grupos[-1][1] = i
    else: grupos.append([i, i, c[2]])
for g, (a, b, nome) in enumerate(grupos):
    ARTES[f"et{g}"] = f'<div style="position:absolute;left:0;right:0;top:{FY + FH - 40}px;text-align:center"><span style="display:inline-block;background:#0d2266;color:#fff;font:800 50px InterD;border-radius:999px;padding:18px 54px;box-shadow:0 14px 34px rgba(13,34,102,.35)">{nome}</span></div>'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for n, h in ARTES.items():
        f = W / "_a.html"; f.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>")
        pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        pg.screenshot(path=str(W / f"{n}.png"), omit_background=(n != "fundo"))
    b.close()
ins = []; fg = []
for i, (a, d, _) in enumerate(CENAS):
    ins += ["-ss", f"{a}", "-t", f"{d}", "-i", V]
    fg.append(f"[{i}:v]crop=1080:{round(1080 * FH / FW)}:0:{CY},scale={FW}:{FH}:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{i}]")
    fg.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
k = len(CENAS); cur = "[v0]"
for i in range(1, k):
    fg.append(f"{cur}[v{i}]xfade=transition=fade:duration={XF}:offset={ini[i]:.3f}[x{i}]"); cur = f"[x{i}]"
j = k
ins += ["-loop", "1", "-t", f"{DUR:.2f}", "-i", str(W / "fundo.png"), "-loop", "1", "-t", f"{DUR:.2f}", "-i", str(W / "mascara.png")]
fg.append(f"[{j + 1}:v]format=gray,crop={FW}:{FH}:0:0[m]")
fg.append(f"{cur}format=rgba,tpad=stop_mode=clone:stop_duration=2[cv];[cv][m]alphamerge[cm]")
fg.append(f"[{j}:v]scale=1080:1920,setsar=1,format=rgba[bg];[bg][cm]overlay={FX}:{FY}:shortest=1[b0]"); cur = "[b0]"; j += 2
for g, (a, b, _) in enumerate(grupos):
    t0 = ini[a] + (0.3 if a == 0 else XF * 0.5); t1 = (ini[b + 1] + XF * 0.5) if b + 1 < k else T_FIM - 0.2; d = t1 - t0
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", str(W / f"et{g}.png")]
    fg.append(f"[{j}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={d - 0.25:.3f}:d=0.25:alpha=1,setpts=PTS+{t0:.3f}/TB[o{j}]")
    fg.append(f"{cur}[o{j}]overlay=eof_action=pass[y{j}]"); cur = f"[y{j}]"; j += 1
fg.append(f"{cur}fade=t=in:d=0.4,fade=t=out:st={T_FIM - 0.8:.3f}:d=0.8,trim=0:{DUR:.3f},format=yuv420p[vout]")
ca = "[a0]"
for i in range(1, k):
    fg.append(f"{ca}[a{i}]acrossfade=d={XF}[c{i}]"); ca = f"[c{i}]"
fg.append(f"{ca}afade=t=in:d=0.3,afade=t=out:st={T_FIM - 1.0:.3f}:d=1.0,apad,atrim=0:{DUR:.3f},loudnorm=I=-20:TP=-2:LRA=11[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, round(DUR, 2), "s")
