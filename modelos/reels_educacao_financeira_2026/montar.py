"""Reels — 2ª Turma de Educação Financeira 2026 (Instituto BZN). 1080x1920, ~57 s.
Protagonista: depoimento do aluno Jefferson Zavascki; Prof. Álvaro Konrath em sala (e 3 falas dele).
Vídeos sem filtro nenhum (só ampliados para 1080x1920); fotos com aproximação suave; cortes secos e ritmados.
Uso: python3 montar.py <pasta_trabalho> <saida.mp4> [--sem-musica]"""
import sys, os, json, subprocess, wave, numpy as np, cv2
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); SEM = "--sem-musica" in sys.argv
os.chdir(W); os.makedirs("seg", exist_ok=True)
def run(a): subprocess.run(a, check=True)
FPS = 30; DUR = 57.0; NF = int(DUR * FPS)
PAL = json.load(open("palavras.json"))
# --- falas (fonte, início, fim, instante no Reels) — nenhuma frase alterada, só recortada em pausas
FALAS = [("v15", 15.83, 22.10, 0.00),   # gancho (prof.): "aprender pra sair de uma situação difícil... ou como não entrar"
         ("v13", 1.08, 11.20, 8.47),    # Jefferson se apresenta e recomenda
         ("v13", 11.52, 18.06, 18.89),  # "muito bom pro dia a dia, sendo autônomo ou de carteira assinada"
         ("v13", 18.84, 27.30, 25.73),  # "com um professor muito determinado, focado em ajudar a todos"
         ("v15", 22.34, 28.50, 34.48),  # prof.: "reorganizar... receitas... despesas"
         ("v15", 46.78, 54.06, 41.24),  # prof.: "mudança de mente... mudar a nossa situação"
         ("v13", 27.54, 28.70, 49.02)]  # Jefferson: "Conto com vocês. Obrigado."
# --- imagens: (início, fim, tipo, fonte, ponto de entrada / foco)
def sinc(fala, t):  # trecho do próprio vídeo da fala, sincronizado com a voz
    s, a, b, T = FALAS[fala]; return a + (t - T)
TOM = [(0.00, 1.50, "v", "v01", 0.3), (1.50, 3.00, "f", "f11", .5), (3.00, 4.60, "v", "v08", 1.0), (4.60, 6.27, "v", "v04", 1.5),
       (6.27, 8.47, "v", "v03", 0.5),
       (8.47, 11.30, "v", "v13", sinc(1, 8.47)), (11.30, 14.30, "v", "v02", 0.3), (14.30, 18.59, "v", "v13", sinc(1, 14.30)),
       (18.59, 20.59, "f", "f02", .5), (20.59, 22.59, "v", "v07", 0.0), (22.59, 24.29, "v", "v12", 0.5), (24.29, 25.43, "v", "v13", sinc(2, 24.29)),
       (25.43, 28.60, "v", "v09", 1.7), (28.60, 31.20, "v", "v06", 3.5), (31.20, 34.48, "v", "v10", 0.2),
       (34.48, 36.60, "v", "v15", sinc(4, 34.48)), (36.60, 38.60, "v", "v11", 0.0), (38.60, 41.24, "v", "v02", 9.0),
       (41.24, 43.90, "v", "v05", 3.0), (43.90, 45.90, "f", "f04", .5), (45.90, 48.52, "v", "v15", sinc(5, 45.90)),
       (48.52, 50.38, "v", "v13", sinc(6, 48.52)), (50.38, 54.20, "g", "f09", 0), (54.20, DUR, "fim", "", 0)]
XF = {50.38: 0.4, 54.20: 0.5}  # fusões só na foto da turma e no cartão final
# --- quadros
def video(src, a, n):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", f"src/{src}.mp4", "-frames:v", str(n), "-vf",
                        "fps=30,scale=1080:1920:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, 1920, 1080, 3)
    return [F[min(i, len(F) - 1)] for i in range(n)]
def ease(p): return p * p * (3 - 2 * p)
def foto(src, fx, n, z0=1.0, z1=1.06):
    im = cv2.imread(f"fotos/{src}.jpg"); h, w = im.shape[:2]
    cw = h * 9 / 16; base = 1920 / h; cx0 = min(max(fx * w, cw / 2), w - cw / 2)
    out = []
    for j in range(n):
        z = z0 + (z1 - z0) * ease(j / max(1, n - 1)); sc = base * z
        M = np.float32([[sc, 0, 540 - sc * cx0], [0, sc, 960 - sc * h / 2]])
        out.append(cv2.warpAffine(im, M, (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))
    return out
def grupo(src, n):
    im = cv2.imread(f"fotos/{src}.jpg"); h, w = im.shape[:2]
    bh = 1300; bw = int(w * bh / h); x0 = (1080 - bw) // 2; y0 = 580
    fundo = np.zeros((1920, 1080, 3), np.float32)
    top, bot = np.array([102, 34, 13], np.float32), np.array([60, 18, 6], np.float32)
    for y in range(1920): fundo[y] = top + (bot - top) * (y / 1919)
    fundo = fundo.astype(np.uint8); out = []
    for j in range(n):
        z = 1.0 + 0.045 * ease(j / max(1, n - 1)); sc = bh / h * z
        M = np.float32([[sc, 0, bw / 2 - sc * w / 2], [0, sc, bh / 2 - sc * h / 2]])
        fr = fundo.copy(); fr[y0:y0 + bh, x0:x0 + bw] = cv2.warpAffine(im, M, (bw, bh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        out.append(fr)
    return out
fim_img = cv2.imread("ov/fim.png")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "seg/base.mp4"], stdin=subprocess.PIPE)
prev_tail = None
for k, (t0, t1, tipo, src, p) in enumerate(TOM):
    x = XF.get(t0, 0); a0 = int(round((t0 - x) * FPS)); n = int(round(t1 * FPS)) - a0
    if tipo == "v": fr = video(src, p - x, n)
    elif tipo == "f": fr = foto(src, p, n)
    elif tipo == "g": fr = grupo(src, n)
    else: fr = [fim_img] * n
    nx = int(round(x * FPS))
    if nx and prev_tail is not None:   # fusão com o fim do plano anterior
        for i in range(nx):
            al = (i + 1) / (nx + 1); fr[i] = cv2.addWeighted(prev_tail[i], 1 - al, fr[i], al, 0)
    nxt = XF.get(t1, 0); keep = int(round(nxt * FPS))
    prev_tail = fr[len(fr) - keep:] if keep else None
    for f in fr[:len(fr) - keep]: enc.stdin.write(np.ascontiguousarray(f).tobytes())
enc.stdin.close(); enc.wait()
# --- áudio: voz tratada, nivelada; trilha abaixa quando alguém fala
SR = 48000
voz = np.zeros(int((DUR + 1) * SR), np.float32); fala_on = np.zeros_like(voz)
for s, a, b, T in FALAS:
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"src/{s}.mp4", "-ac", "1", "-ar", str(SR),
                        "-af", "highpass=f=85,lowpass=f=12000,afftdn=nf=-26,equalizer=f=3200:t=q:w=1.2:g=2.5", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).copy(); f = int(.015 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    act = x[np.abs(x) > np.abs(x).max() * .05]; x *= 0.12 / (np.sqrt((act ** 2).mean()) + 1e-6)
    i0 = int(T * SR); voz[i0:i0 + len(x)] += x; fala_on[i0:i0 + len(x)] = 1
def wav(path, arr, ch=1):
    o = wave.open(path, "wb"); o.setnchannels(ch); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(arr, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
wav("seg/voz.wav", voz[:int(DUR * SR)])
if SEM:
    mix_in = ["-i", "seg/voz.wav"]; af = "[1:a]acompressor=threshold=-22dB:ratio=3:attack=5:release=150:makeup=3,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.0:LRA=8[aout]"
else:
    run(["ffmpeg", "-v", "error", "-y", "-i", "trilha.wav", "-ar", str(SR), "seg/trilha48.wav"])
    w = wave.open("seg/trilha48.wav"); m = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32767
    g = np.where(fala_on > 0, 0.2, 0.75).astype(np.float32); k = int(.35 * SR); g = np.convolve(g, np.ones(k) / k, "same")
    m = m[:int(DUR * SR)] * g[:len(m), None][:int(DUR * SR)]
    v = voz[:len(m)]
    wav("seg/mix.wav", np.stack([v + m[:, 0], v + m[:, 1]], 1).reshape(-1), ch=2)
    mix_in = ["-i", "seg/mix.wav"]; af = "[1:a]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=200:makeup=2,loudnorm=I=-14:TP=-1.0:LRA=9[aout]"
# --- legendas: 2-3 palavras por vez, brancas, palavras-chave em azul-claro
FIXW = {"Zavaski,": "Zavascki,", "educação": "Educação", "financeira": "Financeira", "PZN": "BZN"}
CHAVE = {"difícil", "jefferson", "zavascki", "autônomo", "carteira", "assinada", "determinado", "ajudar", "receitas", "despesas",
         "mente", "metanoia", "mudar", "situação", "aconselho"}
legs = []
for s, a, b, T in FALAS:
    for w in PAL[s]:
        if w["s"] >= a - 0.05 and w["s"] < b - 0.05: legs.append((T + w["s"] - a, T + min(w["e"], b) - a, FIXW.get(w["w"], w["w"])))
def ts(x): x = max(0, x); return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
ev = []; g = []
for i, (s0, e0, w) in enumerate(legs):
    g.append((s0, e0, w)); nxt = legs[i + 1] if i + 1 < len(legs) else None
    if w[-1:] in ",.!?" or len(g) >= 3 or nxt is None or nxt[0] - e0 > 0.45:
        fim = min(nxt[0] - .02, g[-1][1] + .25) if nxt else g[-1][1] + .3
        txt = " ".join(("{\\c&H00FFC97A&}" + x.upper() + "{\\c&H00FFFFFF&}") if x.lower().strip(",.!?") in CHAVE else x.upper() for _, _, x in g)
        ev.append((g[0][0], fim, txt.replace(" ,", ","))); g = []
open("seg/leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Inter Display ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00261005,&H78000000,0,0,0,0,100,100,0,0,1,6,3,2,120,140,540,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},K,,0,0,0,,{{\\fad(50,40)\\t(0,100,\\fscx104\\fscy104)\\t(100,180,\\fscx100\\fscy100)}}{t}\n" for a, b, t in ev))
# --- textos na tela
DEST = [("titulo", 6.40, 1.95), ("jeff", 9.0, 4.2), ("alvaro", 26.2, 4.6), ("grupo", 50.6, 3.5)]
ins = ["-i", "seg/base.mp4"] + mix_in; fg = []; cur = "[0:v]"; k = 2
for nome, t0, d in DEST:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"ov/{nome}.png"]
    fg.append(f"[{k}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={d - 0.35:.3f}:d=0.35:alpha=1,setpts=PTS+{t0:.3f}/TB[o{k}]")
    fg.append(f"{cur}[o{k}]overlay=eof_action=pass[v{k}]"); cur = f"[v{k}]"; k += 1
fg.append(f"{cur}ass=seg/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.2,trim=0:{DUR},format=yuv420p[vout]")
fg.append(af)
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
print("ok", OUT)
