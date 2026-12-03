"""Reels do curso Gestão Financeira para Empreendedores (~24 s, 1080x1920; só a fala da professora, sem música, para pôr a música no Instagram).
Uso: python3 montar.py <pasta_trabalho com src/ e ov/> <saida.mp4>"""
import sys, os, subprocess, wave, numpy as np
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.chdir(W); os.makedirs("seg", exist_ok=True)
def run(a): subprocess.run(a, check=True)
COR = "eq=contrast=1.06:saturation=1.12:gamma=0.97,unsharp=5:5:0.4"
# (clipe, início, fim, overlay, fala do próprio clipe [(ini,fim)], legendas [(ini,fim,texto)])
SEG = [
 ("1490", 0.3, 3.6, "hook", None, []),
 ("1133", 0.0, 3.8, "curso", None, []),
 ("1132", 0.0, 3.4, "nome", None, []),
 ("1495", 0.0, 4.0, None, None, []),          # fala da professora começa aqui e segue nas próximas cenas
 ("1492", 0.5, 4.6, "p_turma", None, []),
 ("1505", 0.0, 4.35, "p_reserva", None, []),
 ("1136", 0.5, 3.3, "p_plan", None, []),
 ("1134", 0.0, 2.8, "p_decisao", None, []),
 ("1137", 0.0, 2.6, "p_org", None, []),
 ("1493", 1.0, 3.8, None, None, []),
 ("FIM", 0, 4.2, "fim", None, []),
]
FALA = ("1495", 0.0, 12.45); FALA_SEG = 3
LEG = [(0.0, 2.3, "Então, quanto mais se deixa o dinheiro,"), (2.86, 5.22, "mais juros eles vão te pagar."),
       (6.22, 8.34, "Mas, para reserva de emergência,"), (8.74, 12.3, "a gente vai fazer algo para reservar no próximo dia.")]
t = 0.0; partes = []; falas = []; amb = []; legs = []; ovs = []
for k, (f, a, b, ov, fl, lg) in enumerate(SEG):
    d = round(b - a, 3); o = f"seg/s{k:02d}.mp4"
    if f == "FIM":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", "ov/fim.png", "-vf", "fps=30,format=yuv420p,fade=in:st=0:d=0.35", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", f"src/{f}.mov", "-vf",
             f"fps=30,{COR},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,format=yuv420p", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
        amb.append((f, a, b, t))
    if fl:
        for fa, fb in fl: falas.append((f, fa, fb, t + fa - a))
        for la, lb, txt in lg: legs.append((t + la - a, t + lb - a, txt))
    if ov: ovs.append((ov, t, t + d))
    partes.append(o); t += d
END = round(t, 3); print("duração", END)
t_fala = round(sum(b - a for _, a, b, *_ in SEG[:FALA_SEG]), 3)
falas = [(FALA[0], FALA[1], FALA[2], t_fala)]; legs = [(t_fala + a, t_fala + b, txt) for a, b, txt in LEG]
open("seg/l.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in partes))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/l.txt", "-c", "copy", "seg/base.mp4"])
SR = 48000
def audio(f, af):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"src/{f}.mov", "-ac", "1", "-ar", str(SR), "-af", af, "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)
def coloca(buf, x, tt):
    n = int(.03 * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); s = int(tt * SR); buf[s:s + len(x)] += x[:len(buf) - s]
vz = np.zeros(int((END + 1) * SR), np.float32); am = np.zeros_like(vz)
for f, a, b, tt in falas: coloca(vz, audio(f, "highpass=f=90,afftdn=nf=-28")[int(a * SR):int(b * SR)], tt)
for f, a, b, tt in amb:
    if any(f == g for g, *_ in falas): continue
    coloca(am, audio(f, "highpass=f=120,lowpass=f=6000")[int(a * SR):int(b * SR)], tt)
vz = vz / (np.abs(vz).max() + 1e-6) * 0.9; am = am / (np.abs(am).max() + 1e-6) * 0.12   # ambiente bem baixinho
for nome, arr in (("voz", vz), ("amb", am)):
    o = wave.open(f"seg/{nome}.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((arr * 32767).astype(np.int16).tobytes()); o.close()
def ts(x): return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
open("seg/leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter Display SemiBold,56,&H00FFFFFF,&H00FFFFFF,&H5A2A1408,&H00000000,0,0,0,0,100,100,0,0,3,16,0,2,100,100,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},L,,0,0,0,,{{\\fad(120,100)}}{txt}\n" for a, b, txt in legs))
ins = ["-i", "seg/base.mp4"]; fg = []; cur = "[0:v]"; i = 1
for nome, a, b in ovs:
    ins += ["-loop", "1", "-t", f"{b - a:.3f}", "-i", f"ov/{nome}.png"]; fo = 0.01 if nome == "fim" else 0.3
    fg.append(f"[{i}:v]format=rgba,fade=in:st=0:d={fo}:alpha=1,fade=out:st={max(0, b - a - 0.25):.3f}:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
    fg.append(f"{cur}[o{i}]overlay=eof_action=pass[v{i}]"); cur = f"[v{i}]"; i += 1
fim_t = [a for n, a, b in ovs if n == "fim"][0]
ins += ["-loop", "1", "-i", "ov/logos.png"]; fg.append(f"{cur}[{i}:v]overlay=enable='lt(t,{fim_t:.3f})'[vl]"); cur = "[vl]"; i += 1
fg.append(f"{cur}ass=seg/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.3,fade=out:st={END - 0.4:.3f}:d=0.4,trim=0:{END},format=yuv420p[vout]")
iv = i; ins += ["-i", "seg/voz.wav"]
fg.append(f"[{iv}:a]aformat=channel_layouts=stereo,acompressor=threshold=-22dB:ratio=3:attack=5:release=150:makeup=3,equalizer=f=3000:t=q:w=1.2:g=2,alimiter=limit=0.89,atrim=0:{END}[aout]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", str(END),
     "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT + ".tmp.mp4"])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".tmp.mp4", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
os.remove(OUT + ".tmp.mp4"); print("ok", OUT)
