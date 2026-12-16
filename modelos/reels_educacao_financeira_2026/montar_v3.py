"""Reels v3 (montagem nova: aluno -> professor -> muitas fotos). Base: Reels v2 — 2ª Turma de Educação Financeira 2026 (Instituto BZN). 1080x1920, 62 s, sem música (a equipe põe a dela).
Capa + abertura 'METANOIA' (palavra dita pelo professor), imagem melhorada (hd/), final novo animado.
Protagonista: depoimento do aluno Jefferson Zavascki; Prof. Álvaro Konrath em sala (e 3 falas dele).
Vídeos sem filtro nenhum (só ampliados para 1080x1920); fotos com aproximação suave; cortes secos e ritmados.
Uso: python3 montar_v2.py <pasta_trabalho> <saida.mp4> [canva.mp4]
Com o 3º argumento, vídeo e voz saem do vídeo exportado do Canva (qualidade original, 1080x1920),
nos mesmos pontos da versão aprovada (deslocamentos em offsets_canva.json, ver casar_canva.py). Sem IA, sem filtro."""
import sys, os, json, subprocess, wave, numpy as np, cv2
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); SEM = True   # versão 2: sem música (a equipe coloca a dela)
os.chdir(W); os.makedirs("seg", exist_ok=True)
def run(a): subprocess.run(a, check=True)
FPS = 30
PAL = json.load(open("palavras.json"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
_P = importlib.import_module(os.environ.get("PLANO", "plano_v3"))   # PLANO=plano_v4 para a versão de 1 minuto
DUR, FALAS, TOM, XF, DEST, LEG_GRUPO = _P.DUR, _P.FALAS, _P.TOM, _P.XF, _P.DEST, _P.LEG_GRUPO
NF = int(DUR * FPS)
CANVA = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else None
OFF = json.load(open("offsets_canva.json")) if CANVA else {}
OFF.update({"v15": 231.7417, "v13": 202.7417} if CANVA else {})   # pela correlação do áudio (precisão de amostra)
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
# --- quadros
def video(src, a, n, d=None):
    hd = f"hd/{src}_{a:.3f}_{d:.3f}.mp4" if d is not None else ""
    if src == "C":   # trecho direto do export do Canva (a = tempo no Canva)
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.4f}", "-i", CANVA, "-frames:v", str(n), "-vf", "fps=30,scale=1080:1920:flags=lanczos"]
    elif src in OFF:   # original do Canva, sem ampliação nem IA
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{a + OFF[src]:.4f}", "-i", CANVA, "-frames:v", str(n), "-vf", "fps=30,scale=1080:1920:flags=lanczos"]
    elif hd and os.path.exists(hd): cmd = ["ffmpeg", "-v", "error", "-i", hd, "-frames:v", str(n)]
    else: print("sem hd:", src, a, d); cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", f"src/{src}.mp4", "-frames:v", str(n), "-vf", "fps=30,scale=1080:1920:flags=lanczos"]
    r = subprocess.run(cmd + ["-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, 1920, 1080, 3)
    return [F[min(i, len(F) - 1)] for i in range(n)]
def ler_foto(src):
    if src.startswith("C"):   # quadro parado (foto) do export do Canva, 1080x1920 original
        p = f"seg/still_{src[1:]}.png"
        if not os.path.exists(p): run(["ffmpeg", "-v", "error", "-y", "-ss", src[1:], "-i", CANVA, "-frames:v", "1", p])
        return cv2.imread(p)
    for p in ((f"fotos_orig/{src}.jpg", f"fotos/{src}.jpg") if CANVA else (f"fotos_orig/{src}.jpg", f"fotos_hd/{src}.png", f"fotos/{src}.jpg")):  # 1º: foto reenviada em resolução maior, sem tratamento
        if os.path.exists(p): return cv2.imread(p)
def ease(p): return p * p * (3 - 2 * p)
def foto(src, fx, n, z0=1.0, z1=1.06):
    im = ler_foto(src); h, w = im.shape[:2]
    cw = h * 9 / 16; base = 1920 / h; cx0 = min(max(fx * w, cw / 2), w - cw / 2)
    out = []
    for j in range(n):
        z = z0 + (z1 - z0) * ease(j / max(1, n - 1)); sc = base * z
        M = np.float32([[sc, 0, 540 - sc * cx0], [0, sc, 960 - sc * h / 2]])
        out.append(cv2.warpAffine(im, M, (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))
    return out
def grupo(src, n):   # foto inteira da turma sobre o desfoque dela mesma
    im = ler_foto(src); h, w = im.shape[:2]
    sc = max(1080 / w, 1920 / h); bg = cv2.resize(im, (int(w * sc) + 1, int(h * sc) + 1), interpolation=cv2.INTER_AREA)
    y = (bg.shape[0] - 1920) // 2; x = (bg.shape[1] - 1080) // 2; bg = bg[y:y + 1920, x:x + 1080]
    bg = (cv2.GaussianBlur(bg, (0, 0), 38).astype(np.float32) * 0.42).astype(np.uint8)
    bw = 1080; bh = int(h * bw / w); y0 = 560 if w > h else 1920 - bh - 60; out = []   # horizontal: no meio, legenda vai abaixo
    for j in range(n):
        z = 1.0 + 0.05 * ease(j / max(1, n - 1)); s2 = bw / w * z
        M = np.float32([[s2, 0, bw / 2 - s2 * w / 2], [0, s2, bh / 2 - s2 * h / 2]])
        fr = bg.copy(); fr[y0:y0 + bh] = cv2.warpAffine(im, M, (bw, bh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT); out.append(fr)
    return out
def rgba(p): return cv2.imread(p, cv2.IMREAD_UNCHANGED)
# --- final triunfal: confete nas cores da marca (caindo do alto), clarão, título com "pop"
_r = np.random.default_rng(7); NC = 170
CF = dict(x=_r.uniform(0, 1080, NC), y0=_r.uniform(-1900, -40, NC), vy=_r.uniform(380, 640, NC), sw=_r.uniform(20, 60, NC),
          fq=_r.uniform(.6, 1.6, NC), ph=_r.uniform(0, 6.28, NC), rot=_r.uniform(0, 6.28, NC), vr=_r.uniform(-6, 6, NC),
          w=_r.uniform(14, 24, NC), h=_r.uniform(7, 12, NC), c=_r.integers(0, 4, NC))
CORES = [(255, 255, 255), (255, 201, 122), (102, 209, 255), (217, 91, 58)]   # BGR: branco, azul-claro, dourado, azul
def confete(fr, tt):
    if tt <= 0: return fr
    out = fr.copy()
    for i in range(NC):
        y = CF["y0"][i] + CF["vy"][i] * tt + 30 * tt * tt
        if y < -30 or y > 1950: continue
        x = CF["x"][i] + CF["sw"][i] * np.sin(CF["fq"][i] * 6.283 * tt + CF["ph"][i])
        a = CF["rot"][i] + CF["vr"][i] * tt; hw = CF["w"][i] / 2; hh = CF["h"][i] / 2 * abs(np.cos(a * 1.3)) + 1
        ca, sa = np.cos(a), np.sin(a)
        pts = np.array([[x + dx * ca - dy * sa, y + dx * sa + dy * ca] for dx, dy in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))], np.int32)
        cv2.fillConvexPoly(out, pts, CORES[CF["c"][i]], cv2.LINE_AA)
    return out
def ease_back(p, k=1.7): p = min(max(p, 0), 1) - 1; return 1 + (k + 1) * p ** 3 + k * p ** 2
def escala_rgba(ov, s, cx, cy):
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    return cv2.warpAffine(ov, M, (1080, 1920), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
FIN0 = None
def grupo_triunfo(src, n, tg0):
    global FIN0; FIN0 = tg0
    im = ler_foto(src); h, w = im.shape[:2]
    sc = max(1080 / w, 1920 / h); bg = cv2.resize(im, (int(w * sc) + 1, int(h * sc) + 1), interpolation=cv2.INTER_AREA)
    y = (bg.shape[0] - 1920) // 2; x = (bg.shape[1] - 1080) // 2; bg = bg[y:y + 1920, x:x + 1080]
    bg = (cv2.GaussianBlur(bg, (0, 0), 38).astype(np.float32) * np.float32([0.55, 0.40, 0.34])).astype(np.uint8)   # desfoque azulado
    bw = 1000; bh = int(h * bw / w); y0 = 590; x0 = 40; B = 10
    sombra = np.zeros((1920, 1080), np.float32); sombra[y0 - B + 18:y0 + bh + B + 18, x0 - B:x0 + bw + B] = 1
    sombra = cv2.GaussianBlur(sombra, (0, 0), 22)[..., None] * 0.6
    head = rgba("ov/triunfo_head.png"); sub = rgba("ov/triunfo_sub.png"); out = []
    for j in range(n):
        t = j / FPS
        z = 1.0 + 0.06 * ease(j / max(1, n - 1)); s2 = bw / w * z
        M = np.float32([[s2, 0, bw / 2 - s2 * w / 2], [0, s2, bh / 2 - s2 * h / 2]])
        card = np.full((bh + 2 * B, bw + 2 * B, 3), 255, np.uint8)
        card[B:B + bh, B:B + bw] = cv2.warpAffine(im, M, (bw, bh), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        fr = (bg.astype(np.float32) * (1 - sombra)).astype(np.uint8)
        k = 0.96 + 0.04 * ease(min(1, t / 0.7))   # a foto se aproxima suavemente
        cw, ch = int(card.shape[1] * k), int(card.shape[0] * k); c2 = cv2.resize(card, (cw, ch), interpolation=cv2.INTER_AREA)
        cx0 = 540 - cw // 2; cy0 = y0 - B + (bh + 2 * B - ch) // 2; fr[cy0:cy0 + ch, cx0:cx0 + cw] = c2
        if t >= 0.2:
            p = (t - 0.2) / 0.45
            fr = sobre(fr, escala_rgba(head, 1.12 - 0.12 * ease(min(1, p)), 540, 276), min(1, (t - 0.2) / 0.45))
        if t >= 0.9:
            q = ease(min(1, (t - 0.9) / 0.5)); fr = sobre(fr, sub, q, int(26 * (1 - q)))
        fr = confete(fr, t - 0.15)
        if t < 0.9: fr = cv2.addWeighted(fr, 1.0, np.full_like(fr, 255), 0.22 * (1 - ease(t / 0.9)), 0)   # brilho suave na entrada
        out.append(fr)
    return out
def sobre(base, ov, alpha=1.0, dy=0):
    a = ov[:, :, 3:4].astype(np.float32) / 255 * alpha; o = ov[:, :, :3].astype(np.float32)
    if dy: o = np.roll(o, dy, 0); a = np.roll(a, dy, 0)
    return (base.astype(np.float32) * (1 - a) + o * a).astype(np.uint8)
def capa():
    return sobre(foto("f02", .5, 1, 1.0, 1.0)[0], rgba("ov/capa_txt.png"))
def fim(n, tg0=None):   # cartão final animado: fundo azul, logo cresce e aparece, texto sobe
    g = np.zeros((1920, 1080, 3), np.float32); top, bot = np.array([110, 40, 16], np.float32), np.array([52, 16, 5], np.float32)
    for y in range(1920): g[y] = top + (bot - top) * (y / 1919)
    yy, xx = np.mgrid[0:1920, 0:1080]; glow = np.exp(-(((xx - 540) / 430.0) ** 2 + ((yy - 820) / 430.0) ** 2))[..., None].astype(np.float32)
    g = g.astype(np.uint8); lg = rgba(os.path.join(MARCA, "logo-branca.png")); tx = rgba("ov/fim_txt.png"); out = []
    for j in range(n):
        t = j / FPS; fr = g.copy()
        luz = 0.30 * ease(min(1, t / 0.8)); fr = np.clip(fr.astype(np.float32) + glow * luz * np.float32([255, 220, 170]), 0, 255).astype(np.uint8)   # brilho atrás da logo
        p = ease(min(1, t / 0.7)); z = 0.88 + 0.12 * p; hh = int(230 * z); ww = int(lg.shape[1] * hh / lg.shape[0])
        l2 = cv2.resize(lg, (ww, hh), interpolation=cv2.INTER_AREA); canvas = np.zeros((1920, 1080, 4), np.uint8)
        x0 = (1080 - ww) // 2; y0 = 820 - hh // 2; canvas[y0:y0 + hh, x0:x0 + ww] = l2
        fr = sobre(fr, canvas, p)
        q = ease(min(1, max(0, (t - 0.45) / 0.6))); fr = sobre(fr, tx, q, int(30 * (1 - q)))
        if FIN0 is not None and tg0 is not None: fr = confete(fr, tg0 + t - FIN0 - 0.15)
        out.append(fr)
    return out
MARCA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "marca")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                        "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", *BT709, "seg/base.mp4"], stdin=subprocess.PIPE)
prev_tail = None
for k, (t0, t1, tipo, src, p) in enumerate(TOM):
    x = XF.get(t0, 0); a0 = int(round((t0 - x) * FPS)); n = int(round(t1 * FPS)) - a0
    if tipo == "v": fr = video(src, round(p - x, 3), n, round(t1 - t0 + x, 3))
    elif tipo == "f": fr = foto(src, p, n)
    elif tipo == "g": fr = grupo_triunfo(src, n, t0 - x)
    elif tipo == "capa": fr = [capa()] * n
    elif tipo == "gs": fr = grupo(src, n)                                  # final simples: só a foto da turma
    elif tipo == "preto": fr = [np.zeros((1920, 1080, 3), np.uint8) for _ in range(n)]
    else: fr = fim(n, t0 - x)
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
    fonte, o = (CANVA, OFF[s]) if s in OFF else (f"src/{s}.mp4", 0.0)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a + o:.4f}", "-to", f"{b + o:.4f}", "-i", fonte, "-ac", "1", "-ar", str(SR),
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
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},K,,0,0,{380 if a >= LEG_GRUPO else 0},,{{\\fad(50,40)\\t(0,100,\\fscx104\\fscy104)\\t(100,180,\\fscx100\\fscy100)}}{t}\n" for a, b, t in ev))
# --- textos na tela
ins = ["-i", "seg/base.mp4"] + mix_in; fg = []; cur = "[0:v]"; k = 2
for nome, t0, d in DEST:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"ov/{nome}.png"]
    fg.append(f"[{k}:v]format=rgba,fade=in:st=0:d={0.15 if nome.startswith('meta') else 0.3}:alpha=1,fade=out:st={d - (0.15 if nome.startswith('meta') else 0.35):.3f}:d={0.15 if nome.startswith('meta') else 0.35}:alpha=1,setpts=PTS+{t0:.3f}/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[o{k}]")
    fg.append(f"{cur}[o{k}]overlay=eof_action=pass[v{k}]"); cur = f"[v{k}]"; k += 1
fg.append(f"{cur}ass=seg/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,trim=0:{DUR},format=yuv420p[vout]")
fg.append(af)
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", *BT709,
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
print("ok", OUT)
