"""Story — Parabéns ao voluntário Cezar Canarim (17/12/2026). 1080x1920.
Usa o export do Canva da equipe (sem filtro e sem IA): a música segue inteira; nos dois cortes secos entram fusões suaves.
Textos sem cobrir o rosto e final em preto.
Uso: python3 montar.py <video.mp4> <pasta_overlays> <saida.mp4>"""
import sys, subprocess
V, OV, OUT = sys.argv[1:4]
CENAS = [(0, 17.0), (17.0, 12.0), (29.0, 5.0)]   # cantando com o bolo, turma comemorando + Cezar, foto no painel do Instituto
XF = 0.5; FIM = 1.4                               # fusão nos cortes; escurece no final
ini = []; t = 0
for a, d in CENAS: ini.append(t); t += d - XF
DUR = t + XF
TXT = [("titulo", 0.4, 7.6), ("obrigado", ini[1] + 6.0, 5.0), ("feliz", ini[2] + 0.4, CENAS[2][1] - 0.4)]
ins = []; fg = []
for i, (a, d) in enumerate(CENAS):
    ins += ["-ss", f"{a}", "-t", f"{d}", "-i", V]
    fg.append(f"[{i}:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{i}]")
    fg.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
cur = "[v0]"; ca = "[a0]"
for i in range(1, len(CENAS)):
    fg.append(f"{cur}[v{i}]xfade=transition=fade:duration={XF}:offset={ini[i]:.3f}[x{i}]"); cur = f"[x{i}]"
    fg.append(f"{ca}[a{i}]acrossfade=d={XF}[c{i}]"); ca = f"[c{i}]"
j = len(CENAS)
for nome, t0, d in TXT:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"{OV}/{nome}.png"]
    fg.append(f"[{j}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={d - 0.4:.3f}:d=0.4:alpha=1,setpts=PTS+{t0:.3f}/TB[o{j}]")
    fg.append(f"{cur}[o{j}]overlay=eof_action=pass[y{j}]"); cur = f"[y{j}]"; j += 1
fg.append(f"{cur}fade=t=out:st={DUR - FIM:.3f}:d={FIM},trim=0:{DUR:.3f},format=yuv420p[vout]")
fg.append(f"{ca}afade=t=out:st={DUR - FIM - 0.3:.3f}:d={FIM + 0.3},atrim=0:{DUR:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, round(DUR, 2), "s")
