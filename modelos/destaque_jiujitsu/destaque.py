"""Destaques de jiu-jitsu: mesmo padrão em todos — só legenda (fala transcrita) + logos do Instituto e da BZN Team.
O vídeo NÃO é cortado nem tratado; o áudio original é mantido (a música entra no Instagram).
Uso: python3 destaque.py <video_entrada> <saida.mp4> <pasta_trabalho>"""
import sys, os, json, subprocess, numpy as np
IN, OUT, W = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
os.makedirs(W, exist_ok=True); os.chdir(W)
LOGOS = "/tmp/claude-0/-home-user-comunica-o/b13c12c9-2298-5e04-a0eb-b70d13ae7f51/scratchpad/vjj/ov/logos.png"  # Instituto + BZN Team
if len(sys.argv) > 4: LOGOS = sys.argv[4]
FIX = {"-feira": "-feira"}
def run(a): subprocess.run(a, check=True)
# 1) transcrição palavra a palavra
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", IN, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8")
segs, _ = m.transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True, vad_filter=True, beam_size=8,
                       initial_prompt="Jiu-Jitsu, BZN Team, mestre Marcos, Instituto Brasa Zona Norte, tatame, faixa, graus.")
ws = [dict(w=w.word.strip(), s=w.start, e=w.end) for s in segs for w in s.words]
# junta palavras quebradas ("sexta" + "-feira")
j = []
for w in ws:
    if j and w["w"].startswith("-"): j[-1]["w"] += w["w"]; j[-1]["e"] = w["e"]
    else: j.append(w)
ws = j; json.dump(ws, open("palavras.json", "w"), ensure_ascii=False)
# 2) frases curtas (até ~30 letras), sem palavra solta
legs = []; g = []
for i, w in enumerate(ws):
    g.append(w); txt = " ".join(x["w"] for x in g)
    if w["w"][-1:] in ",.!?" or len(txt) > 30 or i == len(ws) - 1:
        fim = ws[i + 1]["s"] if i + 1 < len(ws) and ws[i + 1]["s"] - w["e"] < 0.8 else w["e"] + 0.35
        legs.append([g[0]["s"], fim, txt]); g = []
k = 1
while k < len(legs):
    if len(legs[k][2]) <= 9 and legs[k][0] - legs[k - 1][1] < 0.3: legs[k - 1][1] = legs[k][1]; legs[k - 1][2] += " " + legs[k][2]; del legs[k]
    else: k += 1
def ts(x): return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
open("leg.ass", "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter Display SemiBold,56,&H00FFFFFF,&H00FFFFFF,&H5A2A1408,&H00000000,0,0,0,0,100,100,0,0,3,16,0,2,100,100,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},L,,0,0,0,,{{\\fad(100,80)}}{t}\n" for a, b, t in legs))
# 3) vídeo intacto (só ampliado para 1080x1920) + logos + legenda; áudio original copiado
run(["ffmpeg", "-v", "error", "-y", "-i", IN, "-loop", "1", "-i", LOGOS, "-filter_complex",
     "[0:v]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1[v];"
     "[v][1:v]overlay=shortest=1[vl];[vl]ass=leg.ass:fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p[out]",
     "-map", "[out]", "-map", "0:a?", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-c:a", "copy", "-movflags", "+faststart", OUT])
print("ok", OUT); [print(f"{a:6.1f} {b:6.1f} {t}") for a, b, t in legs]
