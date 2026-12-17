"""Story — Última palestra do 2º dia do Curso de Camareiras no Instituto BZN (17/12/2026): Trabalho em equipe e Inteligência emocional, com Laura Lentz (RH).
Vídeo export 1080p do Canva (sem filtro e sem IA), fusões suaves, textos e final em preto.
Uso: python3 montar.py <video.mp4> <pasta_overlays> <saida.mp4>"""
import sys, subprocess
V, OV, OUT = sys.argv[1:4]
CENAS = [(0.5, 4.6), (37.2, 3.6), (43.2, 4.0), (52.0, 4.0), (69.6, 4.4), (130.3, 3.8), (88.0, 4.6)]   # Laura e slide, Laura (nome), Laura, segunda palestrante, as duas, Laura, plano aberto
FIM = 1.5; XF = 0.6   # final: só tela preta
ini = []; t = 0
for a, d in CENAS: ini.append(t); t += d - XF
T_FIM = t; DUR = T_FIM + FIM
TXT = [("titulo", 0.3, 3.6), ("nome", ini[1] + 0.4, 2.2), ("tema", ini[3] + 0.3, 3.4), ("amanha", ini[6] + 0.3, 4.6 - 0.3 + 0.9)]   # nome ao lado dela, sem cobrir o corpo; "amanhã" segue até o preto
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
