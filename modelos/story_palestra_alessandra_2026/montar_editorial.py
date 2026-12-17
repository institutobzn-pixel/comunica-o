"""Story do 2º dia — versão "revista": fundo azul do Instituto, vídeo em moldura arredondada,
linha do tempo do curso (16/12 → 17/12 → 18/12) e um texto embaixo que muda a cada cena.
Vídeo sem filtro, sem correção de cor e sem IA; som original; termina em preto.
Uso: python3 montar_editorial.py <video.mp4> <pasta_trabalho> <saida.mp4>"""
import sys, subprocess, pathlib
V, W, OUT = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]; W.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; MARCA = aqui.parent.parent / "marca"; FONTS = "/usr/share/fonts/opentype/inter"
# (início no vídeo, duração, recorte y, texto embaixo da moldura)
CENAS = [(1.0, 4.6, 300, "Palestra com<br><i>Alessandra Rodrigues</i>, Governanta"),
         (9.0, 5.2, 260, "<i>Alessandra Rodrigues</i><br>Governanta"),
         (21.5, 4.5, 420, "Atendimento, hospitalidade<br>e pertencimento"),
         (40.5, 5.0, 420, "Atendimento, hospitalidade<br>e pertencimento"),
         (49.0, 5.0, 420, "2º dia aqui no<br><i>Instituto BZN</i>"),
         (57.2, 3.6, 420, "Amanhã, 18/12, o curso<br>continua no <i>Hotel Master</i>")]
XF = 0.6; PRETO = 1.4
FX, FY, FW, FH = 90, 470, 900, 1050          # moldura
ini = []; t = 0
for c in CENAS: ini.append(t); t += c[1] - XF
T_FIM = t + XF; DUR = T_FIM + PRETO
CSS = f"""@font-face{{font-family:"InterD";font-weight:800;src:url("file://{FONTS}/InterDisplay-ExtraBold.otf")}}
@font-face{{font-family:"Inter";font-weight:600;src:url("file://{FONTS}/Inter-SemiBold.otf")}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400 900;src:url("{(MARCA / 'PlayfairDisplay-Italic.woff2').as_uri()}") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:transparent}}
.dia{{display:flex;flex-direction:column;align-items:center;gap:6px;color:#9fb4e8;font:600 24px Inter}}
.dia b{{display:block;width:26px;height:26px;border-radius:50%;border:3px solid #9fb4e8}}
.dia.ok b{{background:#9fb4e8}} .dia.hoje{{color:#fff}} .dia.hoje b{{width:34px;height:34px;background:#7ac9ff;border-color:#fff;box-shadow:0 0 0 8px rgba(122,201,255,.25)}}"""
fundo = f"""<div style="position:absolute;inset:0;background:radial-gradient(900px 700px at 90% 5%,rgba(122,201,255,.35),transparent 60%),radial-gradient(800px 800px at 0% 100%,rgba(31,79,216,.55),transparent 60%),linear-gradient(170deg,#1d3aa6 0%,#0d2266 55%,#081845 100%)"></div>
<img src="{(MARCA / 'logo-branca.png').as_uri()}" style="position:absolute;top:150px;left:90px;height:70px">
<div style="position:absolute;top:156px;right:90px;text-align:right;color:#7ac9ff;font:600 24px Inter;letter-spacing:.2em;line-height:1.5">CURSO DE<br>CAMAREIRAS</div>
<div style="position:absolute;top:252px;left:90px;color:#fff;font:italic 700 92px/1 PF">2º dia</div>
<div style="position:absolute;top:262px;right:90px;display:flex;align-items:flex-start;gap:0">
  <div class="dia ok"><b></b>16/12</div><div style="width:70px;height:3px;background:#9fb4e8;margin-top:12px"></div>
  <div class="dia hoje" style="margin-top:-4px"><b></b>17/12</div><div style="width:70px;height:3px;background:rgba(159,180,232,.45);margin-top:12px"></div>
  <div class="dia"><b></b>18/12</div></div>
<div style="position:absolute;top:370px;right:90px;color:#9fb4e8;font:600 22px Inter;text-align:right">16 e 17 no Instituto BZN · 18 no Hotel Master</div>
<div style="position:absolute;left:{FX - 6}px;top:{FY - 6}px;width:{FW + 12}px;height:{FH + 12}px;border-radius:48px;background:rgba(122,201,255,.55)"></div>"""
ARTES = {"fundo": fundo, "mascara": f'<div style="position:absolute;left:0;top:0;width:{FW}px;height:{FH}px;border-radius:42px;background:#fff"></div>'}
for i, c in enumerate(CENAS):
    ARTES[f"txt{i}"] = f'<div style="position:absolute;left:70px;right:70px;top:{FY + FH + 46}px;text-align:center;color:#fff;font:600 44px/1.3 Inter">{c[3].replace("<i>", "<i style=\'font:italic 700 52px PF;color:#cfe4ff\'>")}</div>'
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for n, h in ARTES.items():
        f = W / "_a.html"; f.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>")
        pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        pg.screenshot(path=str(W / f"{n}.png"), omit_background=(n != "fundo"))
    b.close()
ins = []; fg = []
for i, (a, d, cy, _) in enumerate(CENAS):
    ins += ["-ss", f"{a}", "-t", f"{d}", "-i", V]
    fg.append(f"[{i}:v]crop=1080:{round(1080 * FH / FW)}:0:{cy},scale={FW}:{FH}:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{i}]")
    fg.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
k = len(CENAS); cur = "[v0]"
for i in range(1, k):
    fg.append(f"{cur}[v{i}]xfade=transition=fade:duration={XF}:offset={ini[i]:.3f}[x{i}]"); cur = f"[x{i}]"
j = k
ins += ["-loop", "1", "-t", f"{DUR:.2f}", "-i", str(W / "fundo.png"), "-loop", "1", "-t", f"{DUR:.2f}", "-i", str(W / "mascara.png")]
fg.append(f"[{j + 1}:v]format=gray,crop={FW}:{FH}:0:0[m]")
fg.append(f"{cur}format=rgba,tpad=stop_mode=clone:stop_duration=2[cv];[cv][m]alphamerge[cm]")
fg.append(f"[{j}:v]scale=1080:1920,setsar=1,format=rgba[bg];[bg][cm]overlay={FX}:{FY}:shortest=1[b0]"); cur = "[b0]"; j += 2
for i in range(k):
    t0 = ini[i] + (0.25 if i == 0 else XF * 0.5); t1 = (ini[i + 1] + XF * 0.5) if i + 1 < k else T_FIM - 0.2; d = t1 - t0
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", str(W / f"txt{i}.png")]
    fg.append(f"[{j}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={d - 0.3:.3f}:d=0.3:alpha=1,setpts=PTS+{t0:.3f}/TB[o{j}]")
    fg.append(f"{cur}[o{j}]overlay=eof_action=pass[y{j}]"); cur = f"[y{j}]"; j += 1
fg.append(f"{cur}fade=t=in:d=0.4,fade=t=out:st={T_FIM - 0.9:.3f}:d=0.9,trim=0:{DUR:.3f},format=yuv420p[vout]")
ca = "[a0]"
for i in range(1, k):
    fg.append(f"{ca}[a{i}]acrossfade=d={XF}[c{i}]"); ca = f"[c{i}]"
fg.append(f"{ca}afade=t=out:st={T_FIM - 1.0:.3f}:d=1.0,apad,atrim=0:{DUR:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, round(DUR, 2), "s")
