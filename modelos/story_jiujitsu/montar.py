"""Story da Passagem de Nível (BZN Team): ~50 s, 1080x1920, correção da fumaça, voz do professor com legenda, trilha original.
Uso: python3 montar.py <pasta_trabalho com src/ e ov/> <saida.mp4>"""
import sys, os, json, subprocess, wave, numpy as np
W = sys.argv[1]; OUT = os.path.abspath(sys.argv[2]); os.chdir(W); os.makedirs("seg", exist_ok=True)
def run(a): subprocess.run(a, check=True)
COR = "eq=gamma=0.86:contrast=1.18:brightness=-0.03:saturation=1.3,curves=all='0/0 0.25/0.2 0.6/0.58 0.9/0.86 1/0.97'"   # tira o véu da fumaça
# (arquivo, início, fim, orientação, overlay, voz=[(ini,fim) no longo], legendas=[(ini_src,fim_src,texto)])
SEG = [
 ("roda", 0.0, 4.5, "V", "abertura", None, []),
 ("longo", 53.3, 64.4, "H", "lab_como", [(53.3, 64.4)], [(53.46, 56.9, "Cada semestre o aluno é avaliado."), (57.56, 59.9, "Presença no treino."), (60.48, 63.5, "Desenvolvimento. Aprendizado."), (63.64, 64.4, "A técnica.")]),
 ("longo", 32.4, 37.9, "H", "lab_turma", [(72.8, 78.3)], [(72.9, 75.3, "Então, o pessoal está treinando,"), (75.52, 77.35, "cumprindo todos esses quesitos."), (77.42, 78.3, "Está avançando.")]),
 ("roxa", 0.0, 5.6, "V", "lab_faixa", None, []),
 ("curto3", 0.0, 2.9, "H", None, None, []),
 ("roda", 4.5, 9.05, "V", "lab_dia", [(94.5, 97.2), (104.95, 106.8)], [(94.6, 97.2, "Hoje é o dia de premiar o pessoal."), (104.95, 106.8, "Então, esse é o dia de vocês.")]),
 ("longo", 92.0, 98.05, "H", "lab_ano", [(107.7, 113.75)], [(107.75, 109.6, "A gente tem um ano de projeto aqui."), (110.16, 111.7, "Tem muita coisa que aconteceu esse ano."), (111.78, 113.75, "Muita gente passou por aqui.")]),
 ("longo", 44.0, 48.5, "H", "lab_rosa", None, []),
 ("FIM", 0, 5.5, None, "fim", None, []),
]
t = 0.0; partes = []; voz = []; legs = []; ovs = []
for k, (f, a, b, ori, ov, vz, lg) in enumerate(SEG):
    d = round(b - a, 3); o = f"seg/s{k:02d}.mp4"
    if f == "FIM":
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", "ov/fim.png", "-vf", "fps=30,format=yuv420p,fade=in:st=0:d=0.35", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
    elif ori == "V":
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", f"src/{f}.mp4", "-vf",
             f"fps=30,{COR},scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,hqdn3d=1:1:3:3,unsharp=5:5:0.7,format=yuv420p",
             "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
    else:
        fc = (f"[0:v]fps=30,{COR},split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,eq=brightness=-0.16:saturation=1.1[bg];"
              f"[b]scale=1080:-2:flags=lanczos,hqdn3d=1:1:3:3,unsharp=5:5:0.8[fg];[bg][fg]overlay=0:(H-h)/2,format=yuv420p[v]")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", f"src/{f}.mp4", "-filter_complex", fc, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
    partes.append(o)
    if ov: ovs.append((ov, t, t + d))
    if vz:
        tt = t
        for va, vb in vz: voz.append((va, vb, tt)); tt += vb - va
        base = vz[0][0]; acc = 0; offs = []
        for va, vb in vz: offs.append((va, vb, acc)); acc += vb - va
        for la, lb, txt in lg:
            for va, vb, ac in offs:
                if va - 0.01 <= la <= vb: legs.append((t + ac + la - va, t + ac + min(lb, vb) - va, txt))
    t += d
END = round(t, 3); print("duração", END)
open("seg/l.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in partes))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/l.txt", "-c", "copy", "seg/base.mp4"])
# voz do professor
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "src/longo.mp4", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=90,lowpass=f=9000,afftdn=nf=-28", "-f", "f32le", "-"], capture_output=True, check=True).stdout
A = np.frombuffer(raw, np.float32); mix = np.zeros(int((END + 1) * SR), np.float32)
for va, vb, tt in voz:
    x = A[int(va * SR):int(vb * SR)].copy(); n = int(.03 * SR); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    mix[int(tt * SR):int(tt * SR) + len(x)] += x
mix = mix / (np.abs(mix).max() + 1e-6) * 0.9
o = wave.open("seg/voz.wav", "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes()); o.close()
# legendas
def ts(x): return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter Display SemiBold,56,&H00FFFFFF,&H00FFFFFF,&H5A2A1408,&H00000000,0,0,0,0,100,100,0,0,3,16,0,2,90,90,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},L,,0,0,0,,{{\\fad(120,100)}}{txt}\n" for a, b, txt in legs)
open("seg/leg.ass", "w").write(ass)
json.dump(dict(END=END, voz=voz, legs=legs, ovs=ovs), open("seg/plano.json", "w"))
# trilha
run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "trilha.py"), "seg/trilha.wav", str(END)])
# montagem final
ins = ["-i", "seg/base.mp4"]; fg = []; cur = "[0:v]"; i = 1
for nome, a, b in ovs:
    ins += ["-loop", "1", "-t", f"{b - a:.3f}", "-i", f"ov/{nome}.png"]
    fo = 0.01 if nome == "fim" else 0.3
    fg.append(f"[{i}:v]format=rgba,fade=in:st=0:d={fo}:alpha=1,fade=out:st={max(0, b - a - 0.25):.3f}:d=0.25:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]")
    fg.append(f"{cur}[o{i}]overlay=eof_action=pass[v{i}]"); cur = f"[v{i}]"; i += 1
fim_t = [a for n, a, b in ovs if n == "fim"][0]
ins += ["-loop", "1", "-i", "ov/logos.png"]; fg.append(f"{cur}[{i}:v]overlay=enable='lt(t,{fim_t:.3f})'[vl]"); cur = "[vl]"; i += 1
fg.append(f"{cur}ass=seg/leg.ass:fontsdir=/usr/share/fonts/opentype/inter,fade=in:st=0:d=0.3,fade=out:st={END - 0.4:.3f}:d=0.4,trim=0:{END},format=yuv420p[vout]")
iv = i; im = i + 1; ins += ["-i", "seg/voz.wav", "-i", "seg/trilha.wav"]
fg.append(f"[{iv}:a]aformat=channel_layouts=stereo,acompressor=threshold=-22dB:ratio=3:attack=5:release=150:makeup=3,equalizer=f=3000:t=q:w=1.2:g=3,asplit=2[vz][key]")
fg.append(f"[{im}:a]volume=1.4[mu];[mu][key]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[mud]")
fg.append(f"[vz][mud]amix=inputs=2:normalize=0,alimiter=limit=0.89,atrim=0:{END}[aout]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", str(END),
     "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT + ".tmp.mp4"])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".tmp.mp4", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", OUT])
os.remove(OUT + ".tmp.mp4"); print("ok", OUT)
