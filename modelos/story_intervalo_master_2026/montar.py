"""Story — Intervalo para o café no último dia do Curso de Camareiras, no Hotel Master (18/12/2026), com agradecimento ao Hotel Master.
Export 1080p do Canva (sem filtro e sem IA), som ambiente, fusões suaves e final em preto.
Uso: python3 montar.py <video.mp4> <pasta_overlays> <saida.mp4>"""
import sys, subprocess
V, OV, OUT = sys.argv[1:4]
CENAS = [(0.0, 2.4), (6.0, 3.2), (9.5, 3.0), (12.3, 3.0), (19.0, 3.0), (24.6, 3.1)]   # slide, mesa, servindo, comidas, doces e frutas, até a moça que acena
FIM = 3.6; XF = 0.6   # final: tela preta com o agradecimento
ini = []; t = 0
for a, d in CENAS: ini.append(t); t += d - XF
T_FIM = t; DUR = T_FIM + FIM
TXT = [("titulo", 0.3, 4.4), ("obrigado", T_FIM + 0.2, FIM - 0.2)]   # agradecimento no preto, depois da moça que acena
ins = []; fg = []
for i, (a, d) in enumerate(CENAS):
    ins += ["-ss", f"{a}", "-t", f"{d}", "-i", V]
    fg.append(f"[{i}:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{i}]")
    fg.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
k = len(CENAS); ins += ["-f", "lavfi", "-t", f"{FIM + XF}", "-i", "color=c=black:s=1080x1920:r=30"]
fg.append(f"[{k}:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p[v{k}]")
cur = "[v0]"
for i in range(1, k + 1):
    fg.append(f"{cur}[v{i}]xfade=transition=fade:duration={XF}:offset={(ini[i] if i < k else T_FIM) - 0:.3f}[x{i}]"); cur = f"[x{i}]"
j = k + 1
for nome, t0, d in TXT:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"{OV}/{nome}.png"]
    fg.append(f"[{j}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={d - 0.35:.3f}:d=0.35:alpha=1,setpts=PTS+{t0:.3f}/TB[o{j}]")
    fg.append(f"{cur}[o{j}]overlay=eof_action=pass[y{j}]"); cur = f"[y{j}]"; j += 1
fg.append(f"{cur}trim=0:{DUR:.3f},format=yuv420p[vout]")
ca = "[a0]"
for i in range(1, k):
    fg.append(f"{ca}[a{i}]acrossfade=d={XF}[c{i}]"); ca = f"[c{i}]"
fg.append(f"{ca}afade=t=out:st={T_FIM - 0.6:.3f}:d=1.0,apad,atrim=0:{DUR:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, round(DUR, 2), "s")
