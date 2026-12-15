"""Melhora a nitidez dos trechos usados (vídeos vieram do WhatsApp em 480x848).
IA leve (Real-ESRGAN general x4v3, ONNX) misturada 70/30 com ampliação comum, para não ficar com cara de 'plástico'.
Sem mudar cor nem luz. Uso: python3 melhorar_imagem.py <pasta_trabalho> <modelo.onnx>"""
import sys, os, subprocess, numpy as np, cv2
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plano_v2 import faixas
W, MOD = sys.argv[1], os.path.abspath(sys.argv[2]); os.chdir(W); os.makedirs("hd", exist_ok=True)
MIX = 0.7
def nome(src, a, d): return f"hd/{src}_{a:.3f}_{d:.3f}.mp4"
def trabalho(job):
    src, a, d = job; out = nome(src, a, d)
    if os.path.exists(out): return out
    import onnxruntime as ort
    so = ort.SessionOptions(); so.intra_op_num_threads = 2
    s = ort.InferenceSession(MOD, so, providers=["CPUExecutionProvider"])
    n = int(round(d * 30)) + 2
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-i", f"src/{src}.mp4", "-frames:v", str(n), "-vf", "fps=30",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    F = np.frombuffer(r, np.uint8).reshape(-1, 848, 480, 3)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
                            "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for f in F:
        x = f[:, :, ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255.
        y = s.run(None, {"input": x})[0][0]
        y = (np.clip(y.transpose(1, 2, 0), 0, 1) * 255).astype(np.float32)[:, :, ::-1]
        sr = cv2.resize(y, (1080, 1920), interpolation=cv2.INTER_AREA)
        lz = cv2.resize(f, (1080, 1920), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        enc.stdin.write(np.clip(MIX * sr + (1 - MIX) * lz, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); os.rename(out + ".tmp.mp4", out)
    print("ok", out, len(F), flush=True); return out
if __name__ == "__main__":
    jobs = sorted(set(faixas()), key=lambda j: -j[2])
    print("trechos", len(jobs), "segundos", round(sum(j[2] for j in jobs), 1), flush=True)
    with Pool(2) as p: list(p.imap_unordered(trabalho, jobs))
    print("FIM", flush=True)
