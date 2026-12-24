"""Reels v2 'Formação de Camareiras' — Instituto BZN + Rede Master. 1080x1920, SEM música, SEM efeitos, sem mexer na qualidade:
vídeos só redimensionados para 1080x1920 (os horizontais inteiros, sem corte, sobre fundo azul-marinho do Instituto); foto parada;
voz e som ambiente originais (só nivelados). Fusões suaves em todos os cortes (0,5 s) e mais longas nas entradas de dia, na foto e no cartão final (0,9 s).
Legendas e textos com a letra do Instituto (Inter); nomes à esquerda da pessoa, sem seta. Cores BT.709.
Pasta de trabalho: src/{n1,n2a,n2b,n2c,canva}.mp4, src/m1..m6.mov, src/foto.jpg, transc/*.json, ov/*.png (render_overlays_v2.py).
Uso: python3 montar_v2.py <pasta_trabalho> <saida.mp4>"""
import sys, os, json, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
R = importlib.import_module(os.environ.get("ROTEIRO", "roteiro_v2")); BLOCOS, FRASES, G = R.BLOCOS, R.FRASES, R.G
TITULO = getattr(R, "TITULO", ("titulo", 7.15, 2.6)); BRANCO = getattr(R, "BRANCO", False); ARQS = getattr(R, "ARQS", {})
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.chdir(W); SEG = os.environ.get("SEG", "seg2"); os.makedirs(SEG, exist_ok=True)
def run(a): subprocess.run(a, check=True)
def arq(s): return ARQS.get(s) or (f"src/{s}.mov" if s.startswith("m") and s[1:].isdigit() else f"src/{s}.mp4")
AZUL = "0x0B2058"; ENC = ["-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "-r", "30", "-an"]
# --- 1. linha do tempo
planos, falas, sons, tags, secoes = [], [], [], [], []   # planos: (t0, t1, fonte, entrada, xf)
t = 0.0; XF = 0.5; XS = 0.9; xf_next = 0   # fusão suave em todos os cortes; mais longa nas entradas de dia
for b in BLOCOS:
    if b[0] == "SEC": secoes.append((b[1], t)); xf_next = XS; continue
    if b[0] == "B":
        _, s, p, d, o = b; x = max(xf_next, XS if s in ("foto", "fim") else XF) if planos else 0; xf_next = 0
        planos.append([t, t + d, s, p, x])
        if s not in ("foto", "fim"): sons.append((s, p, d, t))
        t += d
    else:
        _, s, a, e, cortes, etq = b; d = e - a
        if falas: t += G
        x = max(xf_next, XF); xf_next = 0
        falas.append((s, a, e, t)); marcas = sorted(cortes); cur = 0.0; first = True
        for off, cd, cs, cp in marcas + [(d, 0, None, 0)]:
            if off > cur + 1e-3: planos.append([t + cur, t + off, s, a + cur, x if first else XF]); first = False
            if cs: planos.append([t + off, t + off + cd, cs, cp, x if first and off == 0 else XF]); first = False
            cur = max(cur, off + cd)
        for nome, X, Y, dl, du in etq: tags.append((nome, X, Y, t + dl, du))
        t += d
DUR = t; print("duração", round(DUR, 2))
# fecha buracos (respiros entre falas: o plano anterior segue)
for i in range(len(planos) - 1):
    planos[i][1] = planos[i + 1][0]
planos[-1][1] = DUR
# --- 2. planos de vídeo (sem filtro de cor, sem nitidez, sem zoom)
for i, (t0, t1, s, p, _) in enumerate(planos):
    x = planos[i + 1][4] if i + 1 < len(planos) else 0
    d = t1 - t0 + x; seg = f"{SEG}/p{i:03d}.mp4"
    if os.environ.get("SKIP") and os.path.exists(seg): continue
    if s == "fim":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", "ov/fim.png", "-vf", "format=yuv420p,setsar=1", *ENC, seg]); continue
    if s == "foto":
        fc = (f"color=c={AZUL}:s=1080x1920:r=30:d={d:.3f}[bg];[0:v]scale=1080:-2:flags=lanczos[fg];"
              f"[bg][fg]overlay=0:(H-h)/2,setsar=1[v]")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", "src/foto.jpg", "-filter_complex", fc, "-map", "[v]", "-t", f"{d:.3f}", *ENC, seg]); continue
    if s.startswith("m"):   # horizontal: quadro inteiro, sem corte, sobre azul-marinho
        fc = (f"color=c={AZUL}:s=1080x1920:r=30:d={d + 1:.3f}[bg];[0:v]scale=1080:-2:flags=lanczos,fps=30[fg];"
              f"[bg][fg]overlay=0:(H-h)/2:shortest=1,setsar=1,tpad=stop_mode=clone:stop_duration=5[v]")
    else:
        fc = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,"
              "fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=5[v]")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{p:.3f}", "-i", arq(s), "-filter_complex", fc, "-map", "[v]", "-t", f"{d:.3f}", *ENC, seg])
ins = []; fg = []; cur = "[s0]"
for i in range(len(planos)): ins += ["-i", f"{SEG}/p{i:03d}.mp4"]; fg.append(f"[{i}:v]settb=1/30000,setpts=PTS-STARTPTS[s{i}]")
for i in range(1, len(planos)):
    x = planos[i][4]; t0 = planos[i][0]
    if x: fg.append(f"{cur}[s{i}]xfade=transition=fade:duration={x}:offset={t0:.3f},settb=1/30000[j{i}]")
    else: fg.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=1/30000[j{i}]")
    cur = f"[j{i}]"
fg.append(f"{cur}trim=0:{DUR:.3f},setpts=PTS-STARTPTS[out]")
open(f"{SEG}/junta.txt", "w").write(";".join(fg))
if not (os.environ.get("SKIP") and os.path.exists(f"{SEG}/base.mp4")):
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{SEG}/junta.txt", "-map", "[out]", *ENC, f"{SEG}/base.mp4"])
# --- 3. áudio: vozes e som ambiente originais, apenas nivelados (sem filtro)
SR = 48000; n = int(DUR * SR) + SR; mix = np.zeros(n, np.float32)
def pega(s, a, d):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", arq(s), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).copy()
def nivel(x, alvo):
    act = x[np.abs(x) > np.abs(x).max() * .06] if len(x) and np.abs(x).max() > 0 else x
    return x * (alvo / (np.sqrt((act ** 2).mean()) + 1e-6)) if len(act) else x
def poe(x, T, fade):
    f = int(fade * SR); 
    if len(x) > 2 * f and f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    i0 = int(T * SR); mix[i0:i0 + len(x)] += x[:n - i0]
for s, a, e, T in falas: poe(nivel(pega(s, a, e - a), 0.11), T, .12)
for s, p, d, T in sons: poe(nivel(pega(s, p, d), 0.035), T, .5)
o = wave.open(f"{SEG}/mix.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((np.clip(mix[:int(DUR * SR)], -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
# --- 4. legendas
EXTRA = {"n2a": [("Meu", 164.32, 164.60), ("nome", 164.60, 164.78), ("é", 164.78, 164.92)]}
def palavras(s):
    d = json.load(open(f"transc/{s}.json")); d = d[s] if isinstance(d, dict) else d
    return [(w[0].strip(), w[1], w[2]) for sg in d for w in sg["w"]] + EXTRA.get(s, [])
FIX = {"Snell,": "Snel,", "Hotels": "Hotéis", "hotel": "Hotel", "autelaria.": "hotelaria.", "governante": "governanta", "zona": "Zona", "norte": "Norte"}
CHAVE = {"hotelaria", "hospedagem", "hóspede", "experiência", "roberto", "snel", "master", "governanta", "supervisora", "revisora",
         "camareira", "camareiras", "parabéns", "frutos", "feliz", "mente", "oportunidade", "obrigada", "terceiro", "honra", "parceria",
         "maravilhoso", "juliana", "marisa", "chance", "recomendo", "dinâmica", "surpreendi", "aprender", "gramado", "alegre"}
legs = []
for s, a, e, T in falas:
    for (w, ws, we) in palavras(s):
        if a - .05 <= ws < e - .05 and w: legs.append((T + ws - a, T + min(we, e) - a, FIX.get(w, w)))
legs.sort()
def ts(x): x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
ev = []; grp = []
for i, (s0, e0, w) in enumerate(legs):
    grp.append((s0, e0, w)); nx = legs[i + 1] if i + 1 < len(legs) else None
    if w[-1:] in ",.!?" or len(grp) >= 3 or nx is None or nx[0] - e0 > .45:
        fim = min(nx[0] - .02, grp[-1][1] + .3) if nx else grp[-1][1] + .3
        COR = "{\\c&H00FFFFFF&}" if BRANCO else "{\\c&H006AC5E9&}"
        txt = " ".join((COR + x.upper() + "{\\c&H00FFFFFF&}") if x.lower().strip(",.!?") in CHAVE else x.upper() for _, _, x in grp)
        ev.append((grp[0][0], fim, txt)); grp = []
open(f"{SEG}/leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Inter Display ExtraBold,66,&H00FFFFFF,&H00FFFFFF,&H00582008,&H78000000,0,0,0,0,100,100,0,0,1,5,2,2,110,110,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},K,,0,0,0,,{t}\n" for a, b, t in ev))
# --- 5. textos, nomes, legendas, saída em preto
sec = dict(secoes); fim_t = next(p[0] for p in planos if p[2] == "fim"); foto_t = next(p[0] for p in planos if p[2] == "foto")
TXT = [(n, 0, 0, t0, d) for n, t0, d in FRASES] + [(TITULO[0], 0, 0, TITULO[1], TITULO[2])]
TXT += [(nm, 0, 0, sec[nm] + .15, 2.6) for nm in ("dia1", "dia2", "dia3")] + [("parabens", 0, 0, foto_t + .3, 3.6)]
TXT += [(nm, X, Y, t0, d) for nm, X, Y, t0, d in tags]
ins = ["-i", f"{SEG}/base.mp4", "-i", f"{SEG}/mix.wav"]; fg = []; cur = "[0:v]"; k = 2
for nome, X, Y, t0, d in TXT:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"ov/{nome}.png"]
    tg = nome.startswith("tag_"); fd = 0.6 if tg else 0.25
    fg.append(f"[{k}:v]format=rgba,fade=in:st=0:d={fd}:alpha=1,fade=out:st={d - fd:.3f}:d={fd}:alpha=1,setpts=PTS+{t0:.3f}/TB[o{k}]")
    xe = (f"'{X}-70*(pow(max(0,1-(t-{t0:.3f})/0.6),3)+pow(max(0,(t-{t0 + d - 0.6:.3f})/0.6),3))'" if tg else str(X))
    fg.append(f"{cur}[o{k}]overlay=x={xe}:y={Y}:eof_action=pass[v{k}]"); cur = f"[v{k}]"; k += 1
fg.append(f"{cur}ass={SEG}/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.3,fade=out:st={DUR - 1.2:.3f}:d=1.2,"
          f"trim=0:{DUR:.3f},format=yuv420p[vout]")
fg.append(f"[1:a]afade=t=out:st={DUR - 1.5:.3f}:d=1.5,loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000,aformat=channel_layouts=stereo[aout]")
open(f"{SEG}/final.txt", "w").write(";".join(fg))
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{SEG}/final.txt", "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR:.3f}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "4.2M", "-bufsize", "8M", "-profile:v", "high", "-pix_fmt", "yuv420p",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-r", "30",
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
print("ok", OUT, round(DUR, 2))
