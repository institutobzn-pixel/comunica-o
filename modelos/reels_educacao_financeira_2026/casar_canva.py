"""Acha, dentro do vídeo exportado do Canva (1080x1920, qualidade original), o trecho que corresponde
a cada plano de vídeo do Reels (que foi montado com as cópias do WhatsApp).
Uso: python3 casar_canva.py <pasta_trabalho> <canva.mp4>  -> grava <pasta>/casamento.json"""
import sys, os, json, subprocess, numpy as np
W, C = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plano_v2 import TOM, XF
FPS = 10; SW, SH = 27, 48
def assin(path, a=None, d=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{a:.3f}"] if a is not None else []) + ["-i", path] + (["-t", f"{d:.3f}"] if d else []) + \
          ["-vf", f"fps={FPS},scale={SW}:{SH}:flags=area,format=gray", "-f", "rawvideo", "-"]
    r = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.uint8).reshape(-1, SH, SW).astype(np.float32)
    m = r.mean((1, 2), keepdims=True); s = r.std((1, 2), keepdims=True) + 1e-3
    return (r - m) / s
cache = os.path.join(W, "canva_assin.npy")
if os.path.exists(cache): CA = np.load(cache)
else: CA = assin(C); np.save(cache, CA)
print("canva:", len(CA), "quadros a", FPS, "fps")
res = []
for t0, t1, tipo, src, p in TOM:
    if tipo != "v": continue
    x = XF.get(t0, 0); a = p - x; d = t1 - t0 + x
    S = assin(os.path.join(W, "src", src + ".mp4"), a, d)
    n = len(S); best = (1e9, -1)
    for k in range(len(CA) - n):
        e = np.abs(CA[k:k + n] - S).mean()
        if e < best[0]: best = (e, k)
    res.append({"t0": t0, "src": src, "a": round(a, 3), "d": round(d, 3), "canva": round(best[1] / FPS, 2), "erro": round(float(best[0]), 3)})
    print(res[-1])
json.dump(res, open(os.path.join(W, "casamento.json"), "w"), indent=1)
# --- 2ª etapa: deslocamento fixo por fonte (tempo_no_canva = tempo_na_fonte + OFF), refinado a 30 fps
from collections import defaultdict
grupos = defaultdict(list)
for r in res: grupos[r["src"]].append(r["canva"] - r["a"])
OFF = {}
FPS = 30
for src, l in grupos.items():
    g = float(np.median(l)); r0 = [r for r in res if r["src"] == src][0]
    a, d = r0["a"], max(r0["d"], 1.0)
    Sx = assin(os.path.join(W, "src", src + ".mp4"), a, d)
    Cx = assin(C, a + g - 0.2, d + 0.4)
    n = len(Sx); errs = [np.abs(Cx[k:k + n] - Sx).mean() for k in range(len(Cx) - n)]
    k = int(np.argmin(errs)); OFF[src] = round(g - 0.2 + k / FPS, 4)
    print(src, "mediana", round(g, 2), "refinado", OFF[src], "erro", round(float(errs[k]), 3), "dispersão", round(float(np.ptp(l)), 2))
json.dump(OFF, open(os.path.join(W, "offsets_canva.json"), "w"), indent=1)
