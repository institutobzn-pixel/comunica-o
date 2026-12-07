"""FILME — 1 ano de Jiu-Jitsu no Instituto BZN (Reels 9:16, ~90 s).
Atos: 1 O começo (treino + Mestre Marcos) · 2 A transformação (Gabriel, Thalia, Anderson) ·
      3 A conquista (graduação) · 4 O grande final (grupo + mensagem + assinatura).
Uso: python3 filme.py <pasta_trabalho com src/, ov/, palavras_todos.json> <saida_com_trilha.mp4> <saida_sem_trilha.mp4>"""
import sys, os, json, subprocess, wave, numpy as np
W = sys.argv[1]; OUT, OUT_SEM = os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
os.chdir(W); os.makedirs("seg", exist_ok=True)
AQUI = os.path.dirname(os.path.abspath(__file__))
def run(a): subprocess.run(a, check=True)
PAL = json.load(open("palavras_todos.json"))
ARQ = {"marcos": "src/n2.mp4", "gabriel": "src/n1.mp4", "thalia": "src/thalia.mp4", "anderson": "src/anderson.mp4",
       "longo": "src/longo.mp4", "roxa": "src/roxa.mp4", "roda": "src/roda.mp4"}
for n in (1480, 1481, 1482, 1508, 1509): ARQ[f"t{n}"] = f"src/t{n}.mov"
GRADE = "eq=contrast=1.07:saturation=1.07:gamma=0.98,curves=all='0/0.015 0.5/0.49 1/0.985',vignette=angle=PI/5.5"
FUMO = "eq=gamma=0.88:contrast=1.15:brightness=-0.02:saturation=1.25,curves=all='0/0 0.25/0.2 0.6/0.58 0.9/0.86 1/0.97'"

# ---------- áudio: achar o silêncio mais próximo (cortes limpos) ----------
SR = 48000; _A = {}
def aud(src):
    if src not in _A:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", ARQ[src], "-ac", "1", "-ar", str(SR), "-af", "highpass=f=80", "-f", "f32le", "-"], capture_output=True, check=True).stdout
        _A[src] = np.frombuffer(r, np.float32)
    return _A[src]
def snap(src, t, janela=0.18):
    a = aud(src); best = (9, t)
    for c in np.arange(t - janela, t + janela, 0.01):
        i = int(c * SR); e = float(np.sqrt((a[max(0, i - 480):i + 480] ** 2).mean()))
        if e < best[0]: best = (e, c)
    return round(best[1], 3)

# ---------- planos (cada um vira um arquivo 1080x1920 30fps) ----------
def plano(o, spec, dur):
    k = spec[0]
    if k == "foto":   # zoom lento SUAVE (subpixel, quadro a quadro) — sem tremer
        import cv2
        _, nome, modo, zdir = spec; n = int(round(dur * 30)) + 1
        img = cv2.imread(f"src/f{nome}.jpg"); h0, w0 = img.shape[:2]
        if modo == "fill":
            alvo = (1080, 1920); s0 = max(1080 / w0, 1920 / h0)
        else:
            alvo = (1080, 1080); s0 = 1080 / w0
            bg = cv2.resize(img, (int(w0 * 1920 / h0), 1920), interpolation=cv2.INTER_AREA)[:, :1080] if w0 * 1920 / h0 >= 1080 else cv2.resize(img, (1080, 1920))
            x0 = (bg.shape[1] - 1080) // 2 if bg.shape[1] > 1080 else 0
            bg = cv2.resize(img, None, fx=max(1080 / w0, 1920 / h0), fy=max(1080 / w0, 1920 / h0), interpolation=cv2.INTER_AREA)
            by, bx = (bg.shape[0] - 1920) // 2, (bg.shape[1] - 1080) // 2
            bg = cv2.GaussianBlur(bg[by:by + 1920, bx:bx + 1080], (0, 0), 30); bg = (bg * 0.55).astype(np.uint8)
        pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                               "-vf", f"{GRADE},format=yuv420p", "-c:v", "libx264", "-crf", "15", "-preset", "fast", o], stdin=subprocess.PIPE)
        for i in range(n):
            p = i / max(1, n - 1); p = p * p * (3 - 2 * p)          # suavização (ease in-out)
            z = 1.0 + 0.06 * p if zdir > 0 else 1.06 - 0.06 * p
            sc = s0 * z; cx, cy = w0 / 2, h0 / 2
            M = np.float32([[sc, 0, alvo[0] / 2 - sc * cx], [0, sc, alvo[1] / 2 - sc * cy]])
            fr = cv2.warpAffine(img, M, alvo, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
            if modo != "fill":
                out = bg.copy(); out[420:1500] = fr; fr = out
            pr.stdin.write(fr.tobytes())
        pr.stdin.close(); pr.wait(); return
    _, src, a, z = spec[:4]; lento = k == "lento"
    pre = FUMO + "," if src in ("roxa", "roda") else ""
    vel = "setpts=2.0*(PTS-STARTPTS)," if lento else ""
    lowres = src in ("marcos", "gabriel", "thalia", "anderson", "roxa", "roda")
    zf = "" if z == 1.0 else f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.25,"
    q = ",hqdn3d=1.5:1.5:4:4,unsharp=5:5:0.75" if lowres else ",unsharp=3:3:0.3"
    lado = dur / 2 if lento else dur
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{lado + 0.2:.3f}", "-i", ARQ[src], "-vf",
         f"{vel}fps=30,{pre}{zf}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920{q},{GRADE},tpad=stop_mode=clone:stop_duration=8,format=yuv420p",
         "-an", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "15", "-preset", "fast", o])

V = lambda src, a, z=1.0: ("vid", src, a, z)
L = lambda src, a: ("lento", src, a, 1.0)
FOTO = lambda n, modo="fill", zd=1: ("foto", n, modo, zd)

# ---------- roteiro ----------
# bloco de voz: falas [(quem, ini, fim)], planos [(spec, duração|None=preenche)], nome, folga depois
B = [
 dict(tipo="montagem", ato=1, planos=[(V("t1508", 3.7), 1.25), (V("t1509", 2.6), 1.15), (V("t1482", 4.6), 1.1), (V("t1480", 1.2), 1.2)], ov=[("titulo", 0.35, 4.55)]),
 dict(tipo="voz", falas=[("marcos", 2.40, 14.45)], nome=("nome_marcos", 0.3, 4.6),
      planos=[(V("marcos", 2.15, 1.18), 5.0), (V("t1480", 0.0), 3.4), (V("t1508", 5.6), None)], folga=0.5),
 dict(tipo="voz", ato=2, falas=[("gabriel", 2.00, 9.95)], nome=("gabriel_n", 0.3, 4.4),
      planos=[(V("gabriel", 1.75, 1.18), 4.6), (V("t1482", 0.2), None)], folga=0.45),
 dict(tipo="voz", falas=[("thalia", 31.55, 35.30), ("thalia", 49.55, 52.98)], nome=("nome_thalia", 0.3, 3.4),
      planos=[(V("thalia", 31.3, 1.12), 3.6), (V("t1481", 3.4), None)], folga=0.45),
 dict(tipo="voz", falas=[("anderson", 8.15, 10.55), ("anderson", 35.15, 41.60)], nome=("nome_anderson", 0.3, 3.4),
      planos=[(V("anderson", 7.9, 1.18), 3.6), (V("t1509", 2.0), 4.4), (V("t1480", 2.6), None)], folga=0.6),
 dict(tipo="voz", ato=3, falas=[("marcos", 19.85, 26.95)], nome=None, ov=[("grad", 0.3, 3.4)],
      planos=[(L("roxa", 0.4), 3.6), (L("roda", 0.5), None)], folga=0.3),
 dict(tipo="montagem", planos=[(L("roda", 2.3), 2.0), (L("roxa", 4.0), 2.0), (L("roxa", 2.6), 2.4)]),
 dict(tipo="voz", falas=[("longo", 94.45, 97.30, False), ("longo", 104.95, 106.85)], nome=None,
      planos=[(L("roda", 4.6), None)], folga=0.35),
 dict(tipo="voz", falas=[("gabriel", 42.55, 46.45)], nome=None,
      planos=[(V("gabriel", 42.3, 1.18), None)], folga=0.3),
 dict(tipo="montagem", planos=[(L("roda", 8.0), 1.5), (V("t1509", 5.5), 1.5)]),
 dict(tipo="voz", ato=4, falas=[("marcos", 42.90, 53.60)], nome=None,
      planos=[(V("marcos", 42.6, 1.18), 3.2), (L("roda", 9.0), 3.6), (V("t1508", 0.0), None)], folga=0.4),
 dict(tipo="montagem", planos=[(FOTO(27, "fit", 1), 6.6)], ov=[("fim1", 0.2, 2.35), ("fim2", 2.35, 4.45), ("fim3", 4.45, 6.6)]),
 dict(tipo="montagem", planos=[("CARTAO", 4.4)], ov=[]),
]
FIX = {"Jiu -Jitsu": "Jiu-Jitsu", "do Instituto do BZN": "do Instituto, do BZN", "o pessoal e.": "o pessoal."}

t = 0.0; planos = []; falas = []; ovs = []; legs = []; atos = {1: 0.0}; amb = []
for bk in B:
    if bk.get("ato"): atos[bk["ato"]] = t
    t0 = t
    if bk["tipo"] == "montagem":
        for spec, d in bk["planos"]: planos.append((spec, d)); t += d
    else:
        segs = [(f[0], f[1], f[2]) if len(f) > 3 and f[3] is False else (f[0], snap(f[0], f[1]), snap(f[0], f[2])) for f in bk["falas"]]
        tt = t0; for_leg = []
        for q, a, b in segs:
            falas.append((q, a, b, tt)); for_leg.append((q, a, b, tt)); tt += (b - a) + 0.12
        total = tt - 0.12 + bk["folga"] - t0
        fixos = sum(d for _, d in bk["planos"] if d); resto = max(1.0, total - fixos)
        for spec, d in bk["planos"]: d = d or resto; planos.append((spec, d)); t += d
        t = t0 + max(total, fixos + 1.0)
        if bk.get("nome"): ovs.append((bk["nome"][0].replace("gabriel_n", "nome_gabriel"), t0 + bk["nome"][1], t0 + bk["nome"][2]))
        # legendas: frases curtas a partir das palavras
        for q, a, b, ts0 in for_leg:
            ws = [w for w in PAL[q] if w["s"] >= a - 0.08 and w["s"] < b - 0.05]
            j = []
            for w in ws:
                if j and w["w"].startswith("-"): j[-1] = dict(j[-1], w=j[-1]["w"] + w["w"], e=w["e"])
                else: j.append(dict(w))
            g = []
            for i, w in enumerate(j):
                g.append(w); txt = " ".join(x["w"] for x in g)
                if w["w"][-1:] in ",.!?" or len(txt) > 30 or i == len(j) - 1:
                    s1 = (j[i + 1]["s"] if i + 1 < len(j) else min(b, w["e"] + 0.3))
                    legs.append([ts0 + max(0, g[0]["s"] - a), ts0 + min(b, s1) - a, txt]); g = []
            if legs and legs[-1][2][-1:] not in ".!?": legs[-1][2] = legs[-1][2].rstrip(",") + "."
    for nome, a_, b_ in bk.get("ov", []): ovs.append((nome, t0 + a_, t0 + b_))
END = round(t, 3); atos["fim"] = END
k = 1
while k < len(legs):   # palavra solta junta com a anterior
    if len(legs[k][2]) <= 9 and legs[k][0] - legs[k - 1][1] < 0.25 and legs[k - 1][2][-1:] not in ".!?":
        legs[k - 1][1] = legs[k][1]; legs[k - 1][2] += " " + legs[k][2]; del legs[k]
    else: k += 1
for L_ in legs:
    for k_, v_ in FIX.items(): L_[2] = L_[2].replace(k_, v_)
print("duração", END, "atos", {k: round(v, 1) for k, v in atos.items()})

# ---------- renderiza planos e junta com fusões suaves ----------
XD = 0.35   # fusão curta entre planos
arqs = []; starts = []; s = 0.0
for i, (spec, d) in enumerate(planos):
    o = f"seg/p{i:02d}.mp4"; ext = XD if i < len(planos) - 1 else 0
    if os.environ.get("REUSAR") and os.path.exists(o): pass
    elif spec == "CARTAO":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{d + ext:.3f}", "-i", "ov/assinatura.png", "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "15", "-preset", "fast", o])
    else:
        plano(o, spec, d + ext)
    if spec != "CARTAO":
        if spec[0] == "lento" or (spec[0] == "vid" and spec[1].startswith("t1")):
            amb.append((spec[1], spec[2], d, s, spec[0] == "lento"))
    arqs.append(o); starts.append(s); s += d
xin = []; xf = []
for i, p in enumerate(arqs): xin += ["-i", p]; xf.append(f"[{i}:v]settb=AVTB,fps=30,format=yuv420p,setsar=1[p{i}]")
cur = "[p0]"
for i in range(1, len(arqs)):
    xf.append(f"{cur}[p{i}]xfade=transition=fade:duration={XD}:offset={starts[i]:.3f}[x{i}]"); cur = f"[x{i}]"
if not (os.environ.get("REUSAR") and os.path.exists("seg/base.mp4")):
  run(["ffmpeg", "-v", "error", "-y", *xin, "-filter_complex", ";".join(xf), "-map", cur, "-t", str(END), "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-r", "30", "seg/base.mp4"])

# ---------- vozes e som ambiente ----------
def buf(): return np.zeros(int((END + 1) * SR), np.float32)
vz = buf(); am = buf()
def poe(b, x, tt, fi=0.04, fo=0.06):
    x = x.copy(); n1, n2 = int(fi * SR), int(fo * SR); x[:n1] *= np.linspace(0, 1, n1); x[-n2:] *= np.linspace(1, 0, n2)
    s0 = int(tt * SR); b[s0:s0 + len(x)] += x[:len(b) - s0]
_L = {}
def limpo(src):
    if src not in _L:
        af = "highpass=f=90,lowpass=f=11000,afftdn=nf=-30,dynaudnorm=f=250:g=9:m=8" if src != "longo" else "highpass=f=110,lowpass=f=8500,afftdn=nf=-25,dynaudnorm=f=250:g=9"
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", ARQ[src], "-ac", "1", "-ar", str(SR), "-af", af, "-f", "f32le", "-"], capture_output=True, check=True).stdout
        _L[src] = np.frombuffer(r, np.float32)
    return _L[src]
for q, a, b, tt in falas: poe(vz, limpo(q)[int(a * SR):int(b * SR)], tt)
for src, a, d, tt, lento in amb:   # sons reais do treino / da graduação, baixinho
    x = aud(src)[int(a * SR):int((a + (d / 2 if lento else d)) * SR)]
    if lento: x = np.interp(np.arange(0, len(x), 0.5), np.arange(len(x)), x).astype(np.float32)
    poe(am, x * 0.6, tt, 0.25, 0.25)
vz = vz / (np.abs(vz).max() + 1e-6) * 0.9; am = am / (np.abs(am).max() + 1e-6) * 0.22
for nome, arr in (("voz", vz), ("amb", am)):
    o = wave.open(f"seg/{nome}.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((arr * 32767).astype(np.int16).tobytes()); o.close()
json.dump(dict(END=END, atos=atos, falas=falas), open("seg/plano.json", "w"))
run([sys.executable, os.path.join(AQUI, "trilha_filme.py"), "seg/trilha.wav", "seg/plano.json"])

# ---------- legendas ----------
def tsf(x): x = max(0, x); return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
open("seg/leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter Display SemiBold,52,&H00FFFFFF,&H00FFFFFF,&H78000814,&H00000000,0,0,0,0,100,100,0.3,0,3,13,0,2,110,110,470,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{tsf(a)},{tsf(b)},L,,0,0,0,,{{\\fad(120,100)\\blur0.6}}{x}\n" for a, b, x in legs))

# ---------- montagem final (com e sem trilha) ----------
def final(saida, com_trilha):
    ins = ["-i", "seg/base.mp4"]; fg = []; cur = "[0:v]"; i = 1
    for nome, a, b in ovs:
        ins += ["-loop", "1", "-t", f"{b - a:.3f}", "-i", f"ov/{nome}.png"]
        fg.append(f"[{i}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={max(0, b - a - 0.3):.3f}:d=0.3:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
        fg.append(f"{cur}[o{i}]overlay=eof_action=pass[v{i}]"); cur = f"[v{i}]"; i += 1
    fg.append(f"{cur}ass=seg/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.25,fade=out:st={END - 0.6:.3f}:d=0.6,trim=0:{END},format=yuv420p[vout]")
    iv, ia = i, i + 1; ins += ["-i", "seg/voz.wav", "-i", "seg/amb.wav"]
    fg.append(f"[{iv}:a]aformat=channel_layouts=stereo,acompressor=threshold=-22dB:ratio=3:attack=5:release=150:makeup=3,equalizer=f=3000:t=q:w=1.2:g=2,asplit=2[vz][key]")
    if com_trilha:
        ins += ["-i", "seg/trilha.wav"]; im = i + 2
        fg.append(f"[{ia}:a]aformat=channel_layouts=stereo[am];[{im}:a]volume=1.25[mu];[mu][am]amix=inputs=2:normalize=0[bed]")
        fg.append("[bed][key]sidechaincompress=threshold=0.025:ratio=9:attack=20:release=420:knee=4[bedd]")
        fg.append(f"[vz][bedd]amix=inputs=2:normalize=0,alimiter=limit=0.89,atrim=0:{END}[aout]")
    else:
        fg.append(f"[{ia}:a]aformat=channel_layouts=stereo[am];[am][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[amd]")
        fg.append(f"[vz][amd]amix=inputs=2:normalize=0,alimiter=limit=0.89,atrim=0:{END}[aout]")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", str(END),
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "7M", "-bufsize", "14M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida + ".tmp.mp4"])
    run(["ffmpeg", "-v", "error", "-y", "-i", saida + ".tmp.mp4", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-movflags", "+faststart", saida]); os.remove(saida + ".tmp.mp4")
final(OUT, True); final(OUT_SEM, False)
print("ok"); [print(f"{a:6.1f} {b:6.1f} {x}") for a, b, x in legs]
