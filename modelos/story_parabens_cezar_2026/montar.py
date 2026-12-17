"""Story — Parabéns ao voluntário Cezar Canarim (17/12/2026). 1080x1920.
Usa o export do Canva da equipe (sem filtro e sem IA). Só as cenas do Cezar com o bolo perto do piano; saem as partes da turma em pé.
A música ("Parabéns pra você") segue contínua por baixo das imagens. Fusões suaves, textos sem cobrir o rosto e final em preto.
Uso: python3 montar.py <video.mp4> <pasta_overlays> <saida.mp4>"""
import sys, subprocess
V, OV, OUT = sys.argv[1:4]
CENAS = [(0.0, 8.4), (13.5, 3.4), (22.0, 6.9)]   # piano + Cezar com o bolo; Cezar no piano; Cezar com o bolo
FOTO = (29.1, 4.8); FOTO_DUR = 8.0               # foto no painel do Instituto (imagem parada, segurada até o fim da música)
XF = 0.5; FIM = 1.4
ini = []; t = 0
for a, d in CENAS + [(FOTO[0], FOTO_DUR)]: ini.append(t); t += d - XF
DUR = t + XF
TXT = [("titulo", 0.4, 7.4), ("obrigado", ini[2] + 0.8, 5.2), ("feliz", ini[3] + 0.4, FOTO_DUR - 0.4)]
ins = []; fg = []
for i, (a, d) in enumerate(CENAS):
    ins += ["-ss", f"{a}", "-t", f"{d}", "-i", V]
    fg.append(f"[{i}:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p[v{i}]")
k = len(CENAS)
ins += ["-ss", f"{FOTO[0]}", "-t", f"{FOTO[1]}", "-i", V]
fg.append(f"[{k}:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p,tpad=stop_mode=clone:stop_duration={FOTO_DUR - FOTO[1] + 0.2:.2f},trim=0:{FOTO_DUR}[v{k}]")
ins += ["-t", f"{DUR:.3f}", "-i", V]; ka = k + 1   # áudio contínuo do original
fg.append(f"[{ka}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=out:st={DUR - FIM - 0.2:.3f}:d={FIM + 0.2},loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
cur = "[v0]"
for i in range(1, k + 1):
    fg.append(f"{cur}[v{i}]xfade=transition=fade:duration={XF}:offset={ini[i]:.3f}[x{i}]"); cur = f"[x{i}]"
j = ka + 1
for nome, t0, d in TXT:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"{OV}/{nome}.png"]
    fg.append(f"[{j}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={d - 0.4:.3f}:d=0.4:alpha=1,setpts=PTS+{t0:.3f}/TB[o{j}]")
    fg.append(f"{cur}[o{j}]overlay=eof_action=pass[y{j}]"); cur = f"[y{j}]"; j += 1
fg.append(f"{cur}fade=t=out:st={DUR - FIM:.3f}:d={FIM},trim=0:{DUR:.3f},format=yuv420p[vout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.3f}", OUT], check=True)
print("ok", OUT, round(DUR, 2), "s")
