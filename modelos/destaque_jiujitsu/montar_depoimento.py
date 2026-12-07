"""Destaque 'depoimentos alunos – Jiu-Jitsu': vídeo do aluno dentro da moldura do Instituto, com legenda de tudo o que ele fala.
Áudio original, sem música. Uso:
  python3 montar_depoimento.py <video> <saida.mp4> <moldura.png> <crop x:y:w:h> <inicio_s> <palavras.json> [correcao_inicio_1a_palavra]"""
import sys, json, subprocess, os
IN, OUT, MOL, CROP, INI, PAL = sys.argv[1:7]
INI = float(INI); x, y, w, h = CROP.split(":")
ws = json.load(open(PAL))
j = []
for p in ws:   # junta "Jiu" + "-Jitsu"
    if j and p["w"].startswith("-"): j[-1]["w"] += p["w"]; j[-1]["e"] = p["e"]
    else: j.append(dict(p))
if len(sys.argv) > 7:   # corrige o início da 1ª palavra (o reconhecimento às vezes erra o tempo dela)
    j[0]["s"] = float(sys.argv[7]); j[0]["e"] = max(j[0]["e"], j[0]["s"] + 0.3)
ws = [p for p in j if p["e"] > INI]
legs = []; g = []
for i, p in enumerate(ws):
    g.append(p); txt = " ".join(q["w"] for q in g)
    if p["w"][-1:] in ",.!?" or len(txt) > 28 or i == len(ws) - 1:
        fim = ws[i + 1]["s"] if i + 1 < len(ws) and ws[i + 1]["s"] - p["e"] < 0.8 else p["e"] + 0.35
        legs.append([g[0]["s"] - INI, fim - INI, txt]); g = []
k = 1
while k < len(legs):
    if len(legs[k][2]) <= 9 and legs[k][0] - legs[k - 1][1] < 0.3 and legs[k - 1][2][-1:] not in ".!?": legs[k - 1][1] = legs[k][1]; legs[k - 1][2] += " " + legs[k][2]; del legs[k]
    else: k += 1
def ts(t): t = max(0, t); return f"0:{int(t // 60):02d}:{t % 60:05.2f}"
ass = os.path.splitext(OUT)[0] + ".ass"
open(ass, "w").write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter Display SemiBold,50,&H00FFFFFF,&H00FFFFFF,&H405A1E00,&H00000000,0,0,0,0,100,100,0,0,3,14,0,2,150,150,520,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},L,,0,0,0,,{{\\fad(100,80)}}{t}\n" for a, b, t in legs))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(INI), "-i", IN, "-loop", "1", "-i", MOL, "-filter_complex",
    f"[0:v]fps=30,crop={w}:{h}:{x}:{y},scale=856:1179:flags=lanczos,hqdn3d=1.5:1.5:4:4,unsharp=5:5:0.6,pad=1080:1920:110:274:color=0x001e5a,setsar=1[v];"
    f"[v][1:v]overlay=shortest=1,ass={ass}:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.3,format=yuv420p[out]",
    "-map", "[out]", "-map", "0:a?", "-af", "afade=t=in:st=0:d=0.15", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
os.remove(ass); print("ok", OUT); [print(f"{a:5.1f} {b:5.1f} {t}") for a, b, t in legs]
