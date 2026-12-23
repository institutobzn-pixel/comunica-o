"""Reels 'Formação de Camareiras' — Instituto BZN + Rede Master (16, 17 e 18/12/2026). 1080x1920, 85 s.
Vídeos verticais ampliados para 1080x1920; os horizontais (.mov do 3º dia) ficam numa moldura quadrada sobre o próprio vídeo desfocado.
Correção leve de cor (contraste/saturação), voz tratada (filtro de ruído, presença), trilha original abaixando nas falas,
legendas sincronizadas palavra a palavra, nomes ao lado das pessoas, cartão final com as duas logos e saída em preto. Cores BT.709.
Pasta de trabalho: src/{d1.mp4,d2.mp4,canva.mp4,m1..m6.mov}, transc/{d1,d2,d3}.json, ov/*.png (render_overlays.py), trilha.wav (trilha.py).
Uso: python3 montar.py <pasta_trabalho> <saida.mp4>"""
import sys, os, json, subprocess, wave, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from roteiro import DUR, FALAS, PLANOS, TEXTOS
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.chdir(W); os.makedirs("seg", exist_ok=True)
def run(a): subprocess.run(a, check=True)
ARQ = {"d1": "src/d1.mp4", "d2": "src/d2.mp4", "canva": "src/canva.mp4", **{f"m{i}": f"src/m{i}.mov" for i in range(1, 7)}}
COR = "eq=contrast=1.04:saturation=1.07,unsharp=5:5:0.35"
ENC = ["-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", "-r", "30", "-an"]
# --- 1. planos
xfs = [PLANOS[i + 1][5].get("xf", 0) if i + 1 < len(PLANOS) else 0 for i in range(len(PLANOS))]
for i, (t0, t1, tipo, src, p, o) in enumerate(PLANOS):
    d = t1 - t0 + xfs[i]; seg = f"seg/p{i:02d}.mp4"
    if os.environ.get("SKIP") and os.path.exists(seg): continue
    if tipo == "card":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", f"{d:.3f}", "-i", "ov/fim.png", "-vf", "format=yuv420p,setsar=1", *ENC, seg]); continue
    if tipo == "v":
        z = o.get("z", 1.0); cx = o.get("cx", .5); cy = o.get("cy", .5); w, h = int(1080 * z), int(1920 * z)
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop=1080:1920:'(iw-1080)*{cx}':'(ih-1920)*{cy}',{COR}")
        fc = f"[0:v]{vf},fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=5[v]"
    else:  # horizontal: fundo desfocado + quadro quadrado no centro
        cx = o.get("cx", .5)
        fc = (f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,"
              f"eq=brightness=-0.10:saturation=0.8[bg];"
              f"[b]crop=ih:ih:'(iw-ih)*{cx}':0,scale=1080:1080:flags=lanczos,{COR}[fg];"
              f"[bg][fg]overlay=0:420,fps=30,setsar=1,tpad=stop_mode=clone:stop_duration=5[v]")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{p:.3f}", "-i", ARQ[src], "-filter_complex", fc, "-map", "[v]", "-t", f"{d:.3f}", *ENC, seg])
# --- 2. junta: cortes secos e fusões onde marcado
ins = []; fg = []; cur = "[s0]"
for i in range(len(PLANOS)): ins += ["-i", f"seg/p{i:02d}.mp4"]; fg.append(f"[{i}:v]settb=1/30000,setpts=PTS-STARTPTS[s{i}]")
for i in range(1, len(PLANOS)):
    x = PLANOS[i][5].get("xf", 0); t = PLANOS[i][0]
    if x: fg.append(f"{cur}[s{i}]xfade=transition=fade:duration={x}:offset={t:.3f},settb=1/30000[j{i}]")
    else: fg.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=1/30000[j{i}]")
    cur = f"[j{i}]"
fg.append(f"{cur}trim=0:{DUR},setpts=PTS-STARTPTS[out]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[out]", *ENC, "seg/base.mp4"])
# --- 3. áudio: vozes tratadas e niveladas + trilha que abaixa nas falas
SR = 48000; n = int(DUR * SR); voz = np.zeros(n + SR, np.float32); on = np.zeros_like(voz)
for k, (s, a, b, T) in FALAS.items():
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", ARQ[s], "-vn", "-ac", "1", "-ar", str(SR), "-af",
                        "highpass=f=90,lowpass=f=11000,afftdn=nf=-25,equalizer=f=200:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1.2:g=3",
                        "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).copy(); f = int(.03 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    act = x[np.abs(x) > np.abs(x).max() * .06]; x *= 0.11 / (np.sqrt((act ** 2).mean()) + 1e-6)
    i0 = int(T * SR); voz[i0:i0 + len(x)] += x; on[i0:i0 + len(x)] = 1
run(["ffmpeg", "-v", "error", "-y", "-i", "trilha.wav", "-ar", str(SR), "seg/trilha48.wav"])
w = wave.open("seg/trilha48.wav"); m = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2)[:n] / 32767
g = np.where(on[:n] > 0, 0.16, 0.62).astype(np.float32); k = int(.45 * SR); g = np.convolve(g, np.ones(k) / k, "same")
mix = np.stack([voz[:n] + m[:, 0] * g, voz[:n] + m[:, 1] * g], 1)
o = wave.open("seg/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
# --- 4. legendas (2–3 palavras por vez, palavras-chave em dourado)
TR = {"d1": "transc/d1.json", "d2": "transc/d2.json"}
d3 = json.load(open("transc/d3.json"))
def palavras(s):
    if s in TR: segs = json.load(open(TR[s]))
    else: segs = d3[s]
    return [(w[0].strip(), w[1], w[2]) for sg in segs for w in sg["w"]]
FIX = {"Esnel,": "Snel,", "Hotels": "Hotéis", "máster": "Master", "hotel": "Hotel"}
CHAVE = {"hotelaria", "hospedagem", "hóspede", "experiência", "hotel", "roberto", "snel", "master", "governanta", "supervisora",
         "revisora", "camareira", "parabéns", "frutos", "feliz", "mente", "oportunidade", "obrigada", "terceiro", "surpreendi", "time"}
legs = []
for kf, (s, a, b, T) in FALAS.items():
    for (t, ws, we) in palavras(s):
        if a - .05 <= ws < b - .05 and t: legs.append((T + ws - a, T + min(we, b) - a, FIX.get(t, t)))
legs.sort()
def ts(x): x = max(0, x); return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
ev = []; grp = []
for i, (s0, e0, w) in enumerate(legs):
    grp.append((s0, e0, w)); nx = legs[i + 1] if i + 1 < len(legs) else None
    if w[-1:] in ",.!?" or len(grp) >= 3 or nx is None or nx[0] - e0 > .45:
        fim = min(nx[0] - .02, grp[-1][1] + .3) if nx else grp[-1][1] + .3
        txt = " ".join(("{\\c&H006AC5E9&}" + x.upper() + "{\\c&H00FFFFFF&}") if x.lower().strip(",.!?") in CHAVE else x.upper() for _, _, x in grp)
        ev.append((grp[0][0], fim, txt)); grp = []
open("seg/leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: K,Inter Display ExtraBold,70,&H00FFFFFF,&H00FFFFFF,&H00582008,&H78000000,0,0,0,0,100,100,0,0,1,5,3,2,110,110,330,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},K,,0,0,0,,{{\\fad(60,40)}}{t}\n" for a, b, t in ev))
# --- 5. textos, legendas, saída em preto, codificação final
ins = ["-i", "seg/base.mp4", "-i", "seg/mix.wav"]; fg = []; cur = "[0:v]"; k = 2
for nome, t0, d in TEXTOS:
    ins += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"ov/{nome}.png"]
    fg.append(f"[{k}:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={d - 0.3:.3f}:d=0.3:alpha=1,setpts=PTS+{t0:.3f}/TB[o{k}]")
    fg.append(f"{cur}[o{k}]overlay=eof_action=pass[v{k}]"); cur = f"[v{k}]"; k += 1
fg.append(f"{cur}ass=seg/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.25,fade=out:st={DUR - 1.2}:d=1.2,"
          f"trim=0:{DUR},format=yuv420p[vout]")
fg.append(f"[1:a]acompressor=threshold=-20dB:ratio=2.5:attack=8:release=200:makeup=2,afade=t=out:st={DUR - 1.5}:d=1.5,"
          "loudnorm=I=-14:TP=-1.0:LRA=9,aresample=48000[aout]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", f"{DUR}",
     "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-r", "30",
     "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
print("ok", OUT)
