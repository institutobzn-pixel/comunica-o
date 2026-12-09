"""Story — depoimento da psicóloga Lúcia (exatamente 60 s, 1080x1920, sem música).
Estilo Instagram: zooms alternados (aberto/fechado) a cada frase, legenda palavra a palavra, destaques, logo,
efeitos sonoros discretos nas viradas e cartão final. Uso: python3 montar.py <pasta_trabalho> <saida.mp4>"""
import sys, os, json, subprocess, wave, numpy as np
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.chdir(W); os.makedirs("seg", exist_ok=True)
def run(a): subprocess.run(a, check=True)
DUR = 60.0; XF = 0.4
PAL = json.load(open("palavras.json"))
CLIPES = [("l2", 1.00, 27.50), ("l1", 1.95, 33.20)]
FX, FY = 306, 548   # centro do rosto no quadro 480x848
GRADE = "eq=contrast=1.06:saturation=1.08:gamma=0.98,colorbalance=rs=0.02:bs=-0.02,vignette=angle=PI/5"
# legendas (palavras) já corrigidas
FIX = {"Instituto,": "Instituto,", "BZN,": "BZN,"}
def palavras(clip, a, b):
    ws = [dict(w) for w in PAL[clip] if w["s"] >= a - 0.05 and w["s"] < b]
    if clip == "l2" and ws and ws[0]["w"].startswith("Olá"): ws[0]["s"] = 1.12; ws[0]["e"] = 1.75
    return ws
# tomadas: corta em fim de frase; alterna enquadramento
shots = []; tl = 0.0; legs = []; marks = {}
for ci, (clip, a, b) in enumerate(CLIPES):
    ws = palavras(clip, a, b); cuts = [a]
    for i, w in enumerate(ws[:-1]):
        if w["w"][-1:] in ".,?!" and ws[i + 1]["s"] - cuts[-1] > 2.6 and ws[i + 1]["s"] - w["e"] > 0.06 and b - ws[i + 1]["s"] > 2.2:
            cuts.append(round((w["e"] + ws[i + 1]["s"]) / 2, 3))
    cuts.append(b)
    t0 = tl - (XF if ci > 0 else 0)
    for k in range(len(cuts) - 1):
        shots.append(dict(clip=clip, a=cuts[k], b=cuts[k + 1], t=t0 + cuts[k] - a, z=[1.12, 1.42][(len(shots)) % 2]))
    for w in ws: legs.append((t0 + w["s"] - a, t0 + w["e"] - a, w["w"], clip, w["s"]))
    marks[clip] = t0 - a
    tl = t0 + (b - a)
T_FIM = tl; FIMD = round(DUR - T_FIM, 3)
print("fala termina em", round(T_FIM, 2), "cartão final", FIMD, "tomadas", len(shots))
# render das tomadas: zoom suave subpixel quadro a quadro (sem tremer)
import cv2
partes = []
for i, s in enumerate(shots):
    d = s["b"] - s["a"]; z0 = s["z"]; z1 = z0 * 1.04; n = max(1, int(round(d * 30)))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s['a']:.3f}", "-t", f"{d + 0.1:.3f}", "-i", f"src/{s['clip']}.mp4", "-vf", "fps=30",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 848, 480, 3)
    o = f"seg/s{i:02d}.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                           "-vf", f"hqdn3d=1.5:1.5:4:4,unsharp=5:5:0.8,{GRADE},format=yuv420p", "-c:v", "libx264", "-crf", "15", "-preset", "fast", o], stdin=subprocess.PIPE)
    base = 1080 / 480
    for j in range(n):
        f = F[min(j, len(F) - 1)]; p = j / max(1, n - 1); p = p * p * (3 - 2 * p)
        z = z0 + (z1 - z0) * p; sc = base * z
        cw, ch = 480 / z, 848 / z
        cx = min(max(FX, cw / 2), 480 - cw / 2); cy = min(max(FY - ch * 0.08, ch / 2), 848 - ch / 2)
        M = np.float32([[sc, 0, 540 - sc * cx], [0, sc, 960 - sc * cy]])
        pr.stdin.write(cv2.warpAffine(f, M, (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).tobytes())
    pr.stdin.close(); pr.wait(); partes.append(o)
# junta: corte seco entre tomadas do mesmo clipe, fusão curta entre os dois clipes
xin = []; xf = []
for i, p in enumerate(partes): xin += ["-i", p]; xf.append(f"[{i}:v]settb=AVTB,fps=30,format=yuv420p,setsar=1[p{i}]")
cur = "[p0]"; acc = shots[0]["b"] - shots[0]["a"]
for i in range(1, len(partes)):
    d = shots[i]["b"] - shots[i]["a"]
    if shots[i]["clip"] != shots[i - 1]["clip"]:
        xf.append(f"{cur}[p{i}]xfade=transition=fade:duration={XF}:offset={acc - XF:.3f}[x{i}]"); acc += d - XF
    else:
        xf.append(f"{cur}[p{i}]concat=n=2:v=1:a=0,settb=AVTB,fps=30[x{i}]"); acc += d
    cur = f"[x{i}]"
run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{FIMD:.3f}", "-i", "ov/fim.png", "-vf", "fps=30,format=yuv420p,fade=in:st=0:d=0.35", "-c:v", "libx264", "-crf", "15", "-preset", "fast", "seg/fim.mp4"])
xin += ["-i", "seg/fim.mp4"]; nf = len(partes); xf.append(f"[{nf}:v]settb=AVTB,fps=30,format=yuv420p,setsar=1[pf]")
xf.append(f"{cur}[pf]xfade=transition=fade:duration=0.35:offset={T_FIM - 0.35:.3f}[vb]")
run(["ffmpeg", "-v", "error", "-y", *xin, "-filter_complex", ";".join(xf), "-map", "[vb]", "-t", f"{DUR}", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-r", "30", "seg/base.mp4"])
# áudio: voz limpa + efeitos discretos (whoosh nas viradas de zoom, "pop" nos destaques)
SR = 48000; vz = np.zeros(int((DUR + 1) * SR), np.float32)
for ci, (clip, a, b) in enumerate(CLIPES):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f"src/{clip}.mp4", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=80,afftdn=nf=-28,dynaudnorm=f=250:g=9:m=8", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32)[int(a * SR):int(b * SR)].copy(); n = int(XF * SR)
    x[:n] *= np.linspace(0, 1, n); x[-int(.08 * SR):] *= np.linspace(1, 0, int(.08 * SR))
    s0 = int((marks[clip] + a) * SR); vz[s0:s0 + len(x)] += x[:len(vz) - s0]
vz = vz / (np.abs(vz).max() + 1e-6) * 0.9
fx = np.zeros_like(vz); rng = np.random.default_rng(3)
def whoosh(t0, a=.05):
    n = int(.35 * SR); t = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32)
    z = np.convolve(z, np.ones(30) / 30, "same"); env = np.sin(np.pi * t / t[-1]) ** 2
    s = int((t0 - .18) * SR); fx[max(0, s):s + n] += (z * env * a)[:len(fx) - max(0, s)]
def pop(t0, a=.12):
    n = int(.12 * SR); t = np.arange(n) / SR; s0 = int(t0 * SR)
    fx[s0:s0 + n] += (np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 40) * a).astype(np.float32)
for i in range(1, len(shots)):
    if shots[i]["clip"] == shots[i - 1]["clip"]: whoosh(shots[i]["t"], .045)
whoosh(T_FIM, .07)
def at(clip, src_t): return marks[clip] + src_t
DEST = [("nome", at("l2", 2.9), 4.6), ("p_ano", at("l2", 7.6), 3.0), ("p_atend", at("l2", 19.9), 3.4),
        ("p_2027", at("l1", 5.4), 3.6), ("p_espaco", at("l1", 25.9), 4.0)]
for _, t0, _ in DEST: pop(t0)
o = wave.open("seg/voz.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(vz + fx, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
# legenda palavra a palavra (frases curtas; palavra falada em azul-claro)
def ts(x): x = max(0, x); return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
ev = []; g = []
for i, (s0, e0, w, clip, ss) in enumerate(legs):
    g.append((s0, e0, w)); txt = " ".join(x[2] for x in g)
    nxt = legs[i + 1] if i + 1 < len(legs) else None
    if w[-1:] in ",.!?" or len(txt) > 22 or nxt is None or nxt[3] != clip:
        fim = min(nxt[0], g[-1][1] + 0.6) if nxt and nxt[3] == clip else g[-1][1] + 0.35
        parts = ""
        for j, (a1, e1, ww) in enumerate(g):
            nx = g[j + 1][0] if j + 1 < len(g) else fim
            parts += f"{{\\k{max(1, int(round((nx - a1) * 100)))}}}{ww.upper()} "
        ev.append((g[0][0], fim, parts.strip())); g = []
open("seg/leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Inter Display ExtraBold,78,&H00FFC97A,&H00FFFFFF,&H00261005,&H78000000,0,0,0,0,100,100,0,0,1,6,3,2,110,110,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},K,,0,0,0,,{{\\fad(60,40)\\t(0,110,\\fscx104\\fscy104)\\t(110,200,\\fscx100\\fscy100)}}{t}\n" for a, b, t in ev))
# montagem final
ins = ["-i", "seg/base.mp4", "-loop", "1", "-t", f"{T_FIM:.3f}", "-i", "ov/logo.png"]; fg = ["[0:v][1:v]overlay=eof_action=pass[v0]"]; cur = "[v0]"; k = 2
for nome, t0, d in DEST:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"ov/{nome}.png"]
    fg.append(f"[{k}:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st={d - 0.3:.3f}:d=0.3:alpha=1,setpts=PTS+{t0:.3f}/TB[o{k}]")
    fg.append(f"{cur}[o{k}]overlay=eof_action=pass[v{k}]"); cur = f"[v{k}]"; k += 1
fg.append(f"{cur}ass=seg/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.25,trim=0:{DUR},format=yuv420p[vout]")
ins += ["-i", "seg/voz.wav"]
fg.append(f"[{k}:a]aformat=channel_layouts=stereo,acompressor=threshold=-24dB:ratio=3.5:attack=5:release=150:makeup=5,equalizer=f=3000:t=q:w=1.2:g=2,alimiter=limit=0.89,apad,atrim=0:{DUR}[aout]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "7M", "-bufsize", "14M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT + ".tmp.mp4"])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".tmp.mp4", "-c:v", "copy", "-af", "loudnorm=I=-10.5:TP=-1.0:LRA=7", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{DUR}", "-movflags", "+faststart", OUT])
os.remove(OUT + ".tmp.mp4"); print("ok", OUT)
