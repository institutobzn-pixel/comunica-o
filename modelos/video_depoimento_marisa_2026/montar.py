"""Vídeo-depoimento da Marisa Pinheiro com legenda — 2 versões (1080x1920).
  dinamico : tela cheia, legenda grande palavra por palavra.
  editorial: vídeo em moldura arredondada sobre o fundo azul do Instituto, nome em cima e legenda embaixo.
Sem filtro, sem correção de cor e sem IA. O HDR (HLG) do iPhone é usado como está, porque já é compatível com tela comum.
Uso: python3 montar.py <video.mov> <pasta_trabalho> <pasta_saida> [legendas|legendas_aluna]"""
import sys, json, re, subprocess, pathlib, unicodedata, importlib
_L = importlib.import_module(sys.argv[4] if len(sys.argv) > 4 else "legendas")
FRASES, FIM_FALA, NOME, CARGO, RODAPE, PALAVRAS, PREFIXO, CROP_Y, TAG = (getattr(_L, k) for k in "FRASES FIM_FALA NOME CARGO RODAPE PALAVRAS PREFIXO CROP_Y TAG".split())
V, W, OUT = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]); W.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
aqui = pathlib.Path(__file__).resolve().parent; MARCA = aqui.parent.parent / "marca"
DUR = FIM_FALA + 0.9
norm = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
PAL = json.load(open(aqui / PALAVRAS))

def tempos(t0, t1, words):   # tempo de cada palavra: usa a transcrição quando bate, senão distribui
    out = []; j = 0
    cand = [p for p in PAL if t0 - 0.4 <= p["s"] <= t1 + 0.2]
    for w in words:
        hit = None
        for k in range(j, min(j + 3, len(cand))):
            if norm(cand[k]["w"])[:4] == norm(w)[:4]: hit = k; break
        if hit is not None: out.append(max(t0, min(cand[hit]["s"], t1))); j = hit + 1
        else: out.append(None)
    n = len(words)
    for i in range(n):
        if out[i] is None:
            a = next((out[k] for k in range(i - 1, -1, -1) if out[k] is not None), t0); out[i] = a + 0.18
    out[0] = t0
    for i in range(1, n): out[i] = max(out[i], out[i - 1] + 0.08)
    return out

def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h}:{m:02d}:{s:05.2f}"
FONTS = "/usr/share/fonts/opentype/inter"
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{estilos}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
# --- legenda dinâmica: blocos de até 3 palavras, palavra falada em azul-claro e um pouco maior
din = []
for t0, t1, txt in FRASES:
    ws = txt.split(); tt = tempos(t0, t1, ws) + [t1]
    blocos = []; i = 0
    while i < len(ws):
        n = 3 if len(ws) - i != 4 else 2
        blocos.append(list(range(i, min(i + n, len(ws))))); i += n
    for b in blocos:
        for k in b:
            a, e = tt[k], (tt[k + 1] if k + 1 < len(ws) else t1)
            if k == b[-1]: e = tt[b[-1] + 1] if b[-1] + 1 < len(ws) else t1
            linha = " ".join((r"{\c&HFFC97A&\fscx108\fscy108}" + ws[q] + r"{\r}") if q == k else ws[q] for q in b)
            din.append(f"Dialogue: 0,{ts(a)},{ts(e)},Din,,0,0,0,,{linha}")
(W / "dinamico.ass").write_text(HEAD.format(estilos="Style: Din,Inter Display ExtraBold,82,&H00FFFFFF,&H00FFFFFF,&H00140A05,&H64000000,0,0,0,0,100,100,0,0,1,6,3,2,70,70,470,1") + "\n".join(din) + "\n")
# --- legenda editorial: frase inteira, branca, sobre o fundo azul (abaixo da moldura)
edi = [f"Dialogue: 0,{ts(a)},{ts(e)},Edi,,0,0,0,,{t}" for a, e, t in FRASES]
(W / "editorial.ass").write_text(HEAD.format(estilos="Style: Edi,Inter SemiBold,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,110,110,1500,1") + "\n".join(edi) + "\n")

# --- artes (nome ao lado dela, fundo editorial, máscara da moldura)
CSS = f"""@font-face{{font-family:"InterD";font-weight:800;src:url("file://{FONTS}/InterDisplay-ExtraBold.otf")}}
@font-face{{font-family:"Inter";font-weight:600;src:url("file://{FONTS}/Inter-SemiBold.otf")}}
@font-face{{font-family:"PF";font-style:italic;font-weight:400 900;src:url("{(MARCA / 'PlayfairDisplay-Italic.woff2').as_uri()}") format("woff2")}}
*{{margin:0;padding:0;box-sizing:border-box}} html,body{{width:1080px;height:1920px;overflow:hidden;background:transparent}}"""
SETA = ('<div style="position:absolute;left:-22px;top:30px;border-top:20px solid transparent;border-bottom:20px solid transparent;border-right:24px solid #0d2266"></div>'
        if TAG["seta"] == "esq" else
        '<div style="position:absolute;right:-22px;top:30px;border-top:20px solid transparent;border-bottom:20px solid transparent;border-left:24px solid #0d2266"></div>')
ARTES = {
 "nome": f"""<div style="position:absolute;left:{TAG['left']}px;top:{TAG['top']}px;background:#0d2266;border-radius:18px;padding:16px 28px 18px 24px;color:#fff;box-shadow:0 14px 40px rgba(0,0,0,.38)">
  {SETA}
  <b style="display:block;font:800 46px/1 InterD">{NOME}</b><small style="display:block;font:600 27px Inter;color:#cfe4ff;margin-top:8px">{CARGO}</small></div>""",
 "logo": f"""<div style="position:absolute;left:0;right:0;top:0;height:420px;background:linear-gradient(180deg,rgba(0,8,24,.40),rgba(0,8,24,0))"></div>
  <img src="{(MARCA / 'logo-branca.png').as_uri()}" style="position:absolute;top:200px;left:60px;height:80px;filter:drop-shadow(0 3px 12px rgba(0,0,0,.45))">""",
 "fundo": f"""<div style="position:absolute;inset:0;background:radial-gradient(900px 700px at 90% 5%,rgba(122,201,255,.35),transparent 60%),radial-gradient(800px 800px at 0% 100%,rgba(31,79,216,.55),transparent 60%),linear-gradient(170deg,#1d3aa6 0%,#0d2266 55%,#081845 100%)"></div>
  <img src="{(MARCA / 'logo-branca.png').as_uri()}" style="position:absolute;top:150px;left:90px;height:74px">
  <div style="position:absolute;top:150px;right:90px;text-align:right;color:#fff"><div style="font:italic 700 54px/1 PF">{NOME}</div><div style="font:600 26px Inter;color:#7ac9ff;margin-top:10px;letter-spacing:.04em">{CARGO}</div></div>
  <div style="position:absolute;left:84px;top:264px;width:912px;height:1146px;border-radius:46px;background:rgba(122,201,255,.55)"></div>
  <div style="position:absolute;left:90px;top:1720px;right:90px;text-align:center;font:600 26px Inter;color:#cfe4ff;letter-spacing:.2em;text-transform:uppercase">{RODAPE}</div>""",
 "mascara": """<div style="position:absolute;left:0;top:0;width:900px;height:1134px;border-radius:40px;background:#fff"></div>""",
}
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium"); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    for n, h in ARTES.items():
        f = W / "_a.html"; f.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>")
        pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        pg.screenshot(path=str(W / f"{n}.png"), omit_background=(n != "fundo"))
    b.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(W / "mascara.png"), "-vf", "crop=900:1134:0:0,format=gray", str(W / "mascara_g.png")], check=True)

ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart"]
AUD = f"[0:a]atrim=0:{DUR:.2f},asetpts=PTS-STARTPTS,afade=t=out:st={FIM_FALA:.2f}:d=0.8,loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
SRC = f"[0:v]trim=0:{DUR:.2f},setpts=PTS-STARTPTS,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,fps=30"
FADE = f"fade=t=in:d=0.4,fade=t=out:st={DUR - 0.7:.2f}:d=0.7"
# 1) dinâmico
fg = [f"{SRC},scale=1080:1920:flags=lanczos,setsar=1[v]",
      f"[1:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={DUR - 0.8:.2f}:d=0.5:alpha=1[lg]",
      f"[2:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st=4.5:d=0.4:alpha=1,setpts=PTS+{TAG['ini']}/TB[nm]",
      f"[v][lg]overlay[v1];[v1][nm]overlay=eof_action=pass,subtitles={W}/dinamico.ass:fontsdir={FONTS},{FADE},format=yuv420p[vout]", AUD]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-loop", "1", "-t", f"{DUR:.2f}", "-i", str(W / "logo.png"), "-loop", "1", "-t", "4.9", "-i", str(W / "nome.png"),
                "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", *ENC, str(OUT / f"{PREFIXO}-dinamico.mp4")], check=True)
# 2) editorial: recorte da cabeça aos joelhos (720x907 → 900x1134), moldura arredondada
fg = [f"{SRC},crop=720:907:0:{CROP_Y},scale=900:1134:flags=lanczos,setsar=1,format=rgba[c]", "[2:v]format=gray,scale=900:1134[m]", "[c][m]alphamerge[cm]",
      "[1:v]scale=1080:1920,setsar=1,format=rgba[bg]",
      f"[bg][cm]overlay=90:270:shortest=1,subtitles={W}/editorial.ass:fontsdir={FONTS},{FADE},format=yuv420p[vout]", AUD]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", V, "-loop", "1", "-t", f"{DUR:.2f}", "-i", str(W / "fundo.png"), "-loop", "1", "-t", f"{DUR:.2f}", "-i", str(W / "mascara_g.png"),
                "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", *ENC, str(OUT / f"{PREFIXO}-editorial.mp4")], check=True)
print("ok", round(DUR, 2), "s")
