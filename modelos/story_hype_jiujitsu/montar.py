"""Story 'hype' de Jiu-Jitsu no estilo do modelo (campanha esportiva): título JIU JITSU, cortes no ritmo (120 bpm),
cor de cinema (azul profundo + luz quente), flashes nas viradas, câmera lenta e final com as logos.
Usa só os vídeos em Full HD gravados no celular. Uso: python3 montar.py <pasta_trabalho> <saida.mp4> <saida_sem_musica.mp4>"""
import sys, os, subprocess, wave, numpy as np
W = sys.argv[1]; OUT, OUT_SEM = os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
os.chdir(W); os.makedirs("seg", exist_ok=True)
SRC = "/tmp/claude-0/-home-user-comunica-o/b13c12c9-2298-5e04-a0eb-b70d13ae7f51/scratchpad/jjaula/src"
def run(a): subprocess.run(a, check=True)
BEAT = 0.5   # 120 bpm
GRADE = ("eq=contrast=1.16:saturation=1.18:gamma=0.94:brightness=-0.03,"
         "colorbalance=rs=-0.06:gs=-0.02:bs=0.08:rm=0.02:bm=0.02:rh=0.08:gh=0.03:bh=-0.06,"
         "curves=all='0/0 0.18/0.12 0.5/0.48 0.85/0.88 1/0.97',vignette=angle=PI/4.5,noise=alls=4:allf=t")
# (clipe, início, duração no story [batidas], velocidade, zoom, flash no início?)
P = [
    ("1482", 0.0, 8, 0.75, 1.10, False),   # abertura: atleta de costas com a logo (título por cima)
    ("1508", 3.5, 2, 1.0, 1.25, True),     # DROP
    ("1509", 2.1, 2, 1.0, 1.20, False),
    ("1482", 4.1, 2, 1.0, 1.25, False),
    ("1508", 4.6, 2, 1.0, 1.35, False),
    ("1481", 4.0, 2, 1.0, 1.20, False),
    ("1509", 4.4, 2, 1.0, 1.30, False),
    ("1480", 1.2, 2, 1.0, 1.25, False),
    ("1508", 3.9, 2, 1.0, 1.50, False),
    ("1509", 6.4, 6, 0.4, 1.25, True),     # câmera lenta (raspagem)
    ("1508", 5.6, 4, 0.6, 1.20, False),    # o mestre observando
    ("1482", 5.6, 4, 0.55, 1.25, True),    # pegada
    ("1509", 0.0, 2, 1.0, 1.15, False),
    ("1508", 8.1, 2, 1.0, 1.25, False),
    ("1481", 5.2, 2, 1.0, 1.25, False),
    ("1509", 3.0, 2, 1.0, 1.40, False),
    ("1508", 4.2, 2, 1.0, 1.30, False),
    ("1482", 6.2, 2, 1.0, 1.35, False),
    ("1480", 0.5, 4, 0.5, 1.30, True),     # aquecimento em câmera lenta
    ("1481", 0.2, 4, 0.5, 1.25, False),
    ("1482", 0.8, 2, 1.0, 1.30, False),
    ("1509", 1.2, 2, 1.0, 1.20, False),
    ("1508", 6.6, 4, 0.5, 1.30, False),
    ("1482", 3.2, 2, 1.0, 1.35, False),
    ("1509", 7.0, 2, 1.0, 1.30, False),
    ("1481", 3.0, 2, 1.0, 1.25, False),
    ("1509", 5.2, 4, 0.5, 1.30, True),     # câmera lenta final
    ("1508", 0.0, 6, 0.8, 1.05, False),    # painel do Instituto + relógio
]
FIM = 5.0
t = 0.0; partes = []; flashes = []; amb = []
for k, (c, a, nb, vel, z, fl) in enumerate(P):
    d = nb * BEAT; o = f"seg/s{k:02d}.mp4"; lado = d * vel
    zf = f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})/2,"
    ramp = f"setpts={1 / vel:.4f}*(PTS-STARTPTS),minterpolate=fps=30:mi_mode=blend," if vel < 1 else "setpts=PTS-STARTPTS,"
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{lado + 0.15:.3f}", "-i", f"{SRC}/{c}.mov", "-vf",
         f"{ramp}fps=30,{zf}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:0.45,{GRADE},"
         f"tpad=stop_mode=clone:stop_duration=2,format=yuv420p", "-an", "-t", f"{d:.3f}", "-c:v", "libx264", "-crf", "15", "-preset", "fast", o])
    partes.append(o); amb.append((c, a, lado, t, vel))
    if fl: flashes.append(t)
    t += d
T_FIM = t; END = round(t + FIM, 3)
run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x05070d:s=1080x1920:r=30:d={FIM}", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", "seg/fim.mp4"])
partes.append("seg/fim.mp4")
open("seg/l.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in partes))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/l.txt", "-c", "copy", "seg/base.mp4"])
print("duração", END)
# som ambiente real (kimono, tatame) bem baixinho
SR = 48000; am = np.zeros(int((END + 1) * SR), np.float32); cache = {}
for c, a, lado, tt, vel in amb:
    if c not in cache:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{SRC}/{c}.mov", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=120", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        cache[c] = np.frombuffer(r, np.float32)
    x = cache[c][int(a * SR):int((a + lado) * SR)].copy()
    if vel < 1: x = np.interp(np.arange(0, len(x), vel), np.arange(len(x)), x).astype(np.float32)
    n = int(.04 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    s = int(tt * SR); am[s:s + len(x)] += x[:len(am) - s]
am = am / (np.abs(am).max() + 1e-6) * 0.18
o = wave.open("seg/amb.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((am * 32767).astype(np.int16).tobytes()); o.close()
run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "trilha.py"), "seg/trilha.wav", str(END), str(T_FIM)])
# gráficos + flashes
flash = "+".join(f"between(t,{f:.3f},{f + 0.1:.3f})" for f in flashes)
def final(saida, musica):
    fg = [f"[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='{flash}'[f0]",
          "[1:v]setpts=PTS-STARTPTS[ti]", "[f0][ti]overlay=eof_action=pass[f1]",
          f"[2:v]setpts=PTS+{T_FIM:.3f}/TB[fi]", "[f1][fi]overlay=eof_action=pass,"
          f"fade=in:st=0:d=0.3,trim=0:{END},format=yuv420p[vout]"]
    ins = ["-i", "seg/base.mp4", "-i", "g/titulo.mov", "-i", "g/fim.mov", "-i", "seg/amb.wav"]
    if musica:
        ins += ["-i", "seg/trilha.wav"]
        fg.append(f"[3:a]aformat=channel_layouts=stereo[am];[4:a]volume=1.0[mu];[mu][am]amix=inputs=2:normalize=0,alimiter=limit=0.89,atrim=0:{END}[aout]")
    else:
        fg.append(f"[3:a]aformat=channel_layouts=stereo,volume=2.2,alimiter=limit=0.89,atrim=0:{END}[aout]")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", str(END),
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "8M", "-bufsize", "16M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida + ".tmp.mp4"])
    run(["ffmpeg", "-v", "error", "-y", "-i", saida + ".tmp.mp4", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", saida]); os.remove(saida + ".tmp.mp4")
final(OUT, True); final(OUT_SEM, False); print("ok")
