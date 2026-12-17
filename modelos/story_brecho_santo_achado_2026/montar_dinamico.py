"""Story dinâmico do Brechó Santo Achado no 2º dia do Curso de Camareiras (17/12/2026), a partir do export do Canva.
Fala dela com zoom alternado, cenas das peças e das pessoas garimpando no meio da fala, legenda palavra por palavra,
sequência rápida no final com o convite e final em preto. Sem filtro, sem correção de cor e sem IA.
Uso: python3 montar_dinamico.py <video.mp4> <pasta_trabalho> <saida.mp4>"""
import sys, subprocess, pathlib, json, re, unicodedata, wave
import numpy as np, cv2
V, W, OUT = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3]; W.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; MARCA = aqui.parent.parent / "marca"; FONTS = "/usr/share/fonts/opentype/inter"
FPS, XF, T0 = 30, 0.25, 5.25          # T0 = início da fala no vídeo original
CX, CY = 420, 1000                    # centro do zoom nela (rosto ~ x 400, y 760)
# (início na linha do tempo, fim, início no vídeo original, zoom inicial, zoom final, é ela falando?)
SEG = [(0.00, 3.30, 5.25, 1.00, 1.10, 1), (3.30, 7.20, 8.55, 1.38, 1.45, 1), (7.20, 9.25, 25.6, 1.0, 1.06, 0),
       (9.25, 12.30, 14.50, 1.26, 1.33, 1), (12.30, 14.30, 37.6, 1.0, 1.06, 0), (14.30, 16.30, 43.6, 1.0, 1.06, 0),
       (16.30, 19.70, 21.55, 1.45, 1.52, 1), (19.70, 21.00, 30.0, 1.04, 1.10, 0), (21.00, 22.30, 33.3, 1.04, 1.10, 0),
       (22.30, 23.60, 40.6, 1.04, 1.10, 0), (23.60, 25.20, 46.6, 1.00, 1.06, 0)]
T_FIM = 25.20; DUR = T_FIM + 1.2; FALA_FIM = 19.60
FRASES = [(5.30, 7.70, "Bom dia, pessoal!"),
          (7.85, 11.40, "Estamos aqui no segundo dia do curso de Camareira do Hotel Master,"),
          (12.45, 14.40, "no Instituto Brasa Zona Norte,"),
          (14.55, 17.45, "e nós do Santo Achado estamos aqui participando novamente."),
          (18.55, 21.10, "Está sendo uma alegria fazer parte desse tempo."),
          (21.95, 24.60, "Venha nos conhecer e siga o nosso Instagram.")]
TXT = [("titulo", 0.20, 2.95), ("marca", 9.45, 2.75), ("convite", 19.95, 4.95)]
# ---------- artes
CSS = f"""@font-face{{font-family:"InterD";font-weight:800;src:url("file://{FONTS}/InterDisplay-ExtraBold.otf")}}
@font-face{{font-family:"Inter";font-weight:600;src:url("file://{FONTS}/Inter-SemiBold.otf")}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400 900;src:url("{(MARCA / 'PlayfairDisplay-Italic.woff2').as_uri()}") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:transparent}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.box{{display:inline-block;background:rgba(13,34,102,.93);border-radius:26px;padding:24px 50px 30px;box-shadow:0 14px 40px rgba(0,0,0,.32);color:#fff}}
.pill{{display:inline-block;background:rgba(255,255,255,.96);color:#0d2266;border-radius:999px;padding:12px 30px;font:800 32px InterD;box-shadow:0 12px 34px rgba(0,0,0,.25)}}"""
ARTES = {
 "titulo": """<div style="position:absolute;left:0;right:0;top:0;height:460px;background:linear-gradient(180deg,rgba(0,8,24,.40),rgba(0,8,24,0))"></div>
  <div class="c" style="top:190px"><div class="box"><div style="font:600 26px Inter;letter-spacing:.06em;color:#cfe4ff">2º dia do Curso de Camareiras</div>
  <div style="font-family:PF;font-style:italic;font-weight:600;font-size:84px;line-height:1.05;margin-top:6px">Brechó Santo Achado</div></div>
  <div style="margin-top:18px"><span class="pill">Aqui no Instituto BZN</span></div></div>""",
 "marca": """<div style="position:absolute;left:650px;top:560px;background:#0d2266;border-radius:18px;padding:16px 26px 18px;color:#fff;box-shadow:0 14px 40px rgba(0,0,0,.38)">
  <div style="position:absolute;left:-22px;top:30px;border-top:20px solid transparent;border-bottom:20px solid transparent;border-right:24px solid #0d2266"></div>
  <b style="display:block;font:italic 700 46px/1.05 PF">Santo<br>Achado</b><small style="display:block;font:600 24px Inter;color:#cfe4ff;margin-top:8px">Brechó</small></div>""",
 "convite": """<div style="position:absolute;inset:0;background:radial-gradient(700px 520px at 50% 47%,rgba(0,8,24,.38),transparent 70%)"></div>
  <div class="c" style="top:700px"><div class="box" style="padding:30px 60px 36px"><div style="font:600 28px Inter;letter-spacing:.2em;color:#7ac9ff">BRECHÓ SANTO ACHADO</div>
  <div style="font-family:PF;font-style:italic;font-weight:600;font-size:92px;line-height:1.05;margin-top:10px">Venha nos<br>conhecer!</div></div>
  <div style="margin-top:22px"><span class="pill">Siga o Santo Achado no Instagram</span></div></div>""",
}
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for n, h in ARTES.items():
        f = W / "_a.html"; f.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>")
        pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        pg.screenshot(path=str(W / f"{n}.png"), omit_background=True)
    b.close()
OV = {n: cv2.imread(str(W / f"{n}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) for n in ARTES}
# ---------- vídeo
def ler(src, n):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{src:.3f}", "-i", V, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(p, np.uint8).reshape(-1, 1920, 1080, 3)
    if len(fr) < n: fr = np.concatenate([fr, np.repeat(fr[-1:], n - len(fr), 0)])
    return fr
ease = lambda x: x * x * (3 - 2 * x)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-crf", "14", "-preset", "fast",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", str(W / "base.mp4")], stdin=subprocess.PIPE)
nx = int(XF * FPS); tail = None; NT = int(round(DUR * FPS)); feito = 0
def compor(fr, t):
    fr = fr.astype(np.float32)
    for n, a, d in TXT:
        if a <= t < a + d:
            al = min(1, (t - a) / 0.25, (a + d - t) / 0.25); o = OV[n]; k = o[:, :, 3:4] / 255 * al
            if n in ("titulo", "convite"):   # entrada com leve "pop"
                s = 1.0 + 0.06 * (1 - ease(min(1, (t - a) / 0.35)))
                if s > 1.001:
                    M = np.float32([[s, 0, 540 - 540 * s], [0, s, 960 - 960 * s]]); o = cv2.warpAffine(o, M, (1080, 1920)); k = o[:, :, 3:4] / 255 * al
            fr = fr * (1 - k) + o[:, :, :3] * k
    return np.clip(fr + 0.5, 0, 255).astype(np.uint8)
for i, (a, b, src, z0, z1, fala) in enumerate(SEG):
    n = int(round(b * FPS)) - int(round(a * FPS)); extra = nx if i + 1 < len(SEG) else 0
    raw = ler(src, n + extra); cx, cy = (CX, CY) if fala else (540, 960); out = []
    for j in range(n + extra):
        z = z0 + (z1 - z0) * ease(min(1, j / max(1, n - 1)))
        M = np.float32([[z, 0, 540 - z * cx], [0, z, 960 - z * cy]])
        out.append(cv2.warpAffine(raw[j], M, (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT) if z > 1.001 or cx != 540 else raw[j].copy())
    if tail is not None:
        for j in range(nx): al = ease((j + 1) / (nx + 1)); out[j] = cv2.addWeighted(tail[j], 1 - al, out[j], al, 0)
    tail = out[n:] if extra else None
    for j in range(n):
        t = (int(round(a * FPS)) + j) / FPS
        f = out[j]
        if t > T_FIM - 0.6: f = (f.astype(np.float32) * max(0, (T_FIM - t) / 0.6)).astype(np.uint8)
        enc.stdin.write(compor(f, t).tobytes()); feito += 1
preto = np.zeros((1920, 1080, 3), np.uint8)
while feito < NT: enc.stdin.write(preto.tobytes()); feito += 1
enc.stdin.close(); enc.wait()
# ---------- áudio: fala nivelada + som ambiente baixinho na sequência final
SR = 48000
def aud(src, d):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{src:.3f}", "-t", f"{d:.3f}", "-i", V, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.float32).reshape(-1, 2).copy()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T0}", "-t", f"{FALA_FIM + 0.25}", "-i", V, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "2", "-ar", str(SR), str(W / "fala.wav")], check=True)
w = wave.open(str(W / "fala.wav")); fala = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
mix = np.zeros((int(DUR * SR) + SR, 2), np.float32); mix[:len(fala)] += fala
fo = int(0.25 * SR); mix[len(fala) - fo:len(fala)] *= np.linspace(1, 0, fo)[:, None]
for a, b, src, *_ in SEG:
    if a >= FALA_FIM - 0.01 or (a < FALA_FIM < b):
        st = max(a, FALA_FIM - 0.1); x = aud(src + (st - a), b - st + 0.1) * 0.30; k = min(len(x), int(0.08 * SR))
        x[:k] *= np.linspace(0, 1, k)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; i0 = int(st * SR); mix[i0:i0 + len(x)] += x
fo = int(0.8 * SR); e = int(T_FIM * SR); mix[e - fo:e] *= np.linspace(1, 0, fo)[:, None]; mix[e:] = 0
mix = mix[:int(DUR * SR)]
w = wave.open(str(W / "mix.wav"), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
# ---------- legenda palavra por palavra
PAL = json.load(open(aqui / "palavras_dia2.json"))
norm = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
def tempos(t0, t1, ws):
    cand = [p for p in PAL if t0 - 0.4 <= p["s"] <= t1 + 0.2]; out = []; j = 0
    for w_ in ws:
        hit = next((k for k in range(j, min(j + 3, len(cand))) if norm(cand[k]["w"])[:4] == norm(w_)[:4]), None)
        if hit is not None: out.append(max(t0, min(cand[hit]["s"], t1))); j = hit + 1
        else: out.append((out[-1] + 0.2) if out else t0)
    out[0] = t0
    for i in range(1, len(out)): out[i] = max(out[i], out[i - 1] + 0.08)
    return out
ts = lambda t: f"0:{int(t // 60):02d}:{t % 60:05.2f}"
ev = []
for t0, t1, txt in FRASES:
    ws = txt.split(); tt = [x - T0 for x in tempos(t0, t1, ws)] + [t1 - T0]; i = 0; blocos = []
    while i < len(ws): n = 3 if len(ws) - i != 4 else 2; blocos.append(list(range(i, min(i + n, len(ws))))); i += n
    for bl in blocos:
        for k in bl:
            a = tt[k]; e = tt[k + 1] if k + 1 < len(ws) else t1 - T0
            linha = " ".join((r"{\c&HFFC97A&\fscx110\fscy110}" + ws[q] + r"{\r}") if q == k else ws[q] for q in bl)
            ev.append(f"Dialogue: 0,{ts(a)},{ts(e)},Din,,0,0,0,,{linha}")
(W / "leg.ass").write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Din,Inter Display ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H00140A05,&H64000000,0,0,0,0,100,100,0,0,1,6,3,2,70,70,500,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(W / "base.mp4"), "-i", str(W / "mix.wav"),
                "-vf", f"subtitles={W}/leg.ass:fontsdir={FONTS},format=yuv420p", "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "10M", "-bufsize", "20M", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT], check=True)
print("ok", OUT, round(DUR, 2), "s")
