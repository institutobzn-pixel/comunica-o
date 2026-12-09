"""Story — encerramento da turma de Educação Financeira 2026 (versão 2: um vídeo só, ~21 s, sem som para a música).
Vídeos sem filtro nenhum (qualidade original, só redimensionados para 1080x1920), fusões suaves, título e nome. Sem cartão final.
Uso: python3 montar.py <pasta_trabalho> <saida.mp4>"""
import sys, os, subprocess
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.chdir(W); os.makedirs("seg", exist_ok=True)
def run(a): subprocess.run(a, check=True)
XF = 0.4
# melhores momentos do vídeo de 81 s, na ordem
CLIPES = [("v1", 12.0, 16.0), ("v1", 24.0, 27.5), ("v1", 32.7, 35.8), ("v1", 43.2, 46.5), ("v1", 57.0, 60.5), ("v1", 66.0, 69.0), ("v1", 73.0, 76.0)]
ini = []; t = 0.0
for i, (c, a, b) in enumerate(CLIPES):
    ini.append(t); t += (b - a) - XF
DUR = round(t + XF, 3)
print("duração", DUR)
# cada trecho: só corte + redimensionamento (sem cor, sem nitidez, sem zoom)
for i, (c, a, b) in enumerate(CLIPES):
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f"src/{c}.mp4", "-an",
         "-vf", "scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "12", "-preset", "fast", f"seg/c{i}.mp4"])
ins = []; fg = []; n = len(CLIPES)
for i in range(n): ins += ["-i", f"seg/c{i}.mp4"]; fg.append(f"[{i}:v]settb=AVTB,fps=30[p{i}]")
cur = "[p0]"
for i in range(1, n):
    off = ini[i]
    fg.append(f"{cur}[p{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]"); cur = f"[x{i}]"
# títulos (entram e saem suaves)
def em(i, d): return ini[i] + d
DEST = [("titulo", 0.3, 3.9), ("nome", em(1, 0.3), 3.1), ("p_turma", em(3, 0.3), 2.9), ("p_pratica", em(6, 0.3), 2.6)]
k = n; ins += ["-loop", "1", "-t", f"{DUR:.3f}", "-i", "ov/logo.png"]
fg.append(f"[{k}:v]format=rgba[lg]"); fg.append(f"{cur}[lg]overlay=eof_action=pass[v0]"); cur = "[v0]"; k += 1
for nome, t0, d in DEST:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"ov/{nome}.png"]
    fg.append(f"[{k}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={d - 0.35:.3f}:d=0.35:alpha=1,setpts=PTS+{t0:.3f}/TB[o{k}]")
    fg.append(f"{cur}[o{k}]overlay=eof_action=pass[v{k}]"); cur = f"[v{k}]"; k += 1
fg.append(f"{cur}fade=in:st=0:d=0.3,fade=out:st={DUR - 0.5:.3f}:d=0.5,trim=0:{DUR},format=yuv420p[vout]")
ins += ["-f", "lavfi", "-t", f"{DUR}", "-i", "anullsrc=r=48000:cl=stereo"]
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", f"{k}:a", "-t", f"{DUR}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "9M", "-bufsize", "18M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
     "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT])
print("ok", OUT)
