"""Reels do curso Gestão Financeira para Empreendedores (v3: transições suaves, depoimentos inteiros): fala da professora + depoimentos de alunos com nome
e legenda + foto da turma no final. SEM música (a música entra no Instagram).
Uso: python3 montar_v2.py <pasta_trabalho com src/ e ov/> <saida.mp4>"""
import sys, os, json, subprocess, wave, numpy as np
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.chdir(W); os.makedirs("seg3", exist_ok=True)
def run(a): subprocess.run(a, check=True)
COR = "eq=contrast=1.06:saturation=1.12:gamma=0.97"
EXT = {"dep1": "mp4", "dep2": "mp4"}
def arq(f): return f"src/{f}.{EXT.get(f, 'mov')}"
# fala da professora (clipe 1495) e suas legendas, em tempo do clipe
PROF = ("1495", 0.0, 12.45)
PROF_LEG = [(0.0, 2.3, "Então, quanto mais se deixa o dinheiro,"), (2.86, 5.22, "mais juros eles vão te pagar."),
            (6.22, 8.34, "Mas, para reserva de emergência,"), (8.74, 12.3, "a gente vai fazer algo para reservar no próximo dia.")]
# (clipe, início, fim, overlay, usa o próprio áudio?, zoom)  — overlay "+" = continua o overlay anterior
X = 0.6   # duração das transições suaves (fusão cruzada)
# (clipe, início, fim, overlay, usa o próprio áudio?, segundos do overlay [None = cena inteira])
E = [
    ("1490", 0.3, 3.9, "hook", False, None),
    ("1133", 0.0, 4.2, "curso", False, None),
    ("1132", 0.0, 3.8, "nome", False, None),
    ("1495", 0.0, 4.4, None, False, None),        # começa a fala da professora (segue por cima das 2 cenas seguintes)
    ("1492", 0.5, 5.0, "p_turma", False, None),
    ("1505", 0.0, 5.6, "p_reserva", False, None),
    ("dep1", 0.3, 21.36, "nome_martin", True, 5.5),  # Martin fala até "...cresci bastante." (pedido da equipe)
    ("1136", 0.5, 4.4, "p_plan", False, None, 1.0),   # passagem tranquila (fusão mais longa)
    ("dep2", 0.0, 32.3, "nome_marcia", True, 5.5),  # depoimento inteiro
    ("FOTO", 0, 5.6, "foto", False, None),
    ("FIM", 0, 4.4, "fim", False, None),
]
FIX = {"Jusceli,": "Jusseli,", "Juscelia,": "Jusseli,", "Jusceli": "Jusseli", "Juscelia": "Jusseli"}
PAL = json.load(open("palavras_dep.json"))
t = 0.0; partes = []; ovs = []; audios = []; legs = []
XS = [e[6] if len(e) > 6 else X for e in E]   # duração da transição que ENTRA em cada cena
starts = []
for k, (f, a, b, ov, aud, odur, *_r) in enumerate(E):
    z = 1.0
    d = round(b - a, 3); o = f"seg3/s{k:02d}.mp4"
    if f == "FIM":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", "ov/fim.png", "-vf", "fps=30,format=yuv420p,fade=in:st=0:d=0.35", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
    elif f == "FOTO":
        n = int(d * 30)
        fc = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
              f"[0:v]scale=2160:-2:flags=lanczos,zoompan=z='1+0.05*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1440:fps=30,{COR}[fg];"
              f"[bg][fg]overlay=0:300,format=yuv420p,fade=in:st=0:d=0.3[v]")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", "src/foto_turma.jpg", "-filter_complex", fc, "-map", "[v]", "-t", str(d), "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
    else:
        dep = f.startswith("dep")
        q = "hqdn3d=1.5:1.5:4:4,unsharp=5:5:0.7" if dep else "unsharp=5:5:0.35"
        zf = "" if z == 1.0 else f",crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.3"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", arq(f), "-vf",
             f"fps=30,{COR}{zf},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{q},format=yuv420p", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
    starts.append(t)
    if ov: ovs.append([ov, t + (0 if k == 0 else XS[k] * 0.5), t + (odur if odur else d - X * 0.5)])
    if f == PROF[0] and k == 3:
        audios.append((PROF[0], PROF[1], PROF[2], t))
        legs += [(t + la, t + lb, tx) for la, lb, tx in PROF_LEG]
    if aud:
        audios.append((f, a, b, t))
        ws = [w for w in PAL[f] if a - 0.05 <= w["s"] < b]
        grupo = []; n0 = len(legs)
        for i, w in enumerate(ws):
            grupo.append(w); txt = " ".join(FIX.get(x["w"].strip(), x["w"].strip()) for x in grupo)
            fimfrase = w["w"].strip()[-1:] in ",.!?" or len(txt) > 30 or i == len(ws) - 1
            if fimfrase:
                s0 = t + max(0, grupo[0]["s"] - a); s1 = t + min(d, (ws[i + 1]["s"] if i + 1 < len(ws) else w["e"] + 0.3) - a)
                legs.append((s0, s1, txt)); grupo = []
        k2 = n0 + 1
        while k2 < len(legs):   # palavra solta ("cheguei.") junta com a frase anterior
            if len(legs[k2][2]) <= 9:
                a0, _, t0 = legs[k2 - 1]; _, b1, t1 = legs[k2]; legs[k2 - 1:k2 + 1] = [(a0, b1, t0 + " " + t1)]
            else: k2 += 1
        legs[n0:] = [(a0, b0, tx.replace("da Instituto", "do Instituto")) for a0, b0, tx in legs[n0:]]
        if legs[n0:] and legs[-1][2][-1:] not in ".!?":   # frase final do trecho termina com ponto
            a0, b0, tx = legs[-1]; legs[-1] = (a0, b0, tx.rstrip(",") + ".")
    partes.append(o); t += d - (XS[k + 1] if k < len(E) - 1 else 0)
END = round(t, 3); print("duração", END)
xin = []; xf = []
for k, p in enumerate(partes): xin += ["-i", p]; xf.append(f"[{k}:v]settb=AVTB,fps=30,format=yuv420p,setsar=1[p{k}]")
cur = "[p0]"
for k in range(1, len(partes)):
    xf.append(f"{cur}[p{k}]xfade=transition=fade:duration={XS[k]}:offset={starts[k]:.3f}[x{k}]"); cur = f"[x{k}]"
run(["ffmpeg", "-v", "error", "-y", *xin, "-filter_complex", ";".join(xf), "-map", cur, "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-r", "30", "seg3/base.mp4"])
SR = 48000; vz = np.zeros(int((END + 1) * SR), np.float32); cache = {}
for f, a, b, tt in audios:
    if f not in cache:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", arq(f), "-ac", "1", "-ar", str(SR), "-af", "highpass=f=90,afftdn=nf=-28,dynaudnorm=f=200:g=11", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        cache[f] = np.frombuffer(r, np.float32)
    x = cache[f][int(a * SR):int(b * SR)].copy(); n = int((.25 if f.startswith("dep") else .03) * SR); n2 = int(.08 * SR); x[:n] *= np.linspace(0, 1, n); x[-n2:] *= np.linspace(1, 0, n2)
    s = int(tt * SR); vz[s:s + len(x)] += x[:len(vz) - s]
vz = vz / (np.abs(vz).max() + 1e-6) * 0.9
o = wave.open("seg3/voz.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((vz * 32767).astype(np.int16).tobytes()); o.close()
def ts(x): return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
open("seg3/leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter Display SemiBold,56,&H00FFFFFF,&H00FFFFFF,&H5A2A1408,&H00000000,0,0,0,0,100,100,0,0,3,16,0,2,100,100,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},L,,0,0,0,,{{\\fad(100,80)}}{txt}\n" for a, b, txt in legs))
ins = ["-i", "seg3/base.mp4"]; fg = []; cur = "[0:v]"; i = 1
for nome, a, b in ovs:
    ins += ["-loop", "1", "-t", f"{b - a:.3f}", "-i", f"ov/{nome}.png"]; fo = 0.01 if nome == "fim" else 0.3
    fg.append(f"[{i}:v]format=rgba,fade=in:st=0:d={fo}:alpha=1,fade=out:st={max(0, b - a - 0.25):.3f}:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
    fg.append(f"{cur}[o{i}]overlay=eof_action=pass[v{i}]"); cur = f"[v{i}]"; i += 1
fim_t = [a for n, a, b in ovs if n == "fim"][0]
ins += ["-loop", "1", "-i", "ov/logos.png"]; fg.append(f"{cur}[{i}:v]overlay=enable='lt(t,{fim_t:.3f})'[vl]"); cur = "[vl]"; i += 1
fg.append(f"{cur}ass=seg3/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.3,fade=out:st={END - 0.4:.3f}:d=0.4,trim=0:{END},format=yuv420p[vout]")
ins += ["-i", "seg3/voz.wav"]
fg.append(f"[{i}:a]aformat=channel_layouts=stereo,acompressor=threshold=-22dB:ratio=3:attack=5:release=150:makeup=3,equalizer=f=3000:t=q:w=1.2:g=2,alimiter=limit=0.89,atrim=0:{END}[aout]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", str(END),
     "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "6M", "-bufsize", "12M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT + ".tmp.mp4"])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".tmp.mp4", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
os.remove(OUT + ".tmp.mp4"); print("ok", OUT); print("legendas:"); [print(round(a, 1), round(b, 1), x) for a, b, x in legs]
