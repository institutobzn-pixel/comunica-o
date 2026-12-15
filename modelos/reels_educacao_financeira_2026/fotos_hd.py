"""Melhora a nitidez das fotos usadas (IA leve misturada 70/30 com ampliação comum). Saída: fotos_hd/<nome>.png com altura 1920.
Uso: python3 fotos_hd.py <pasta_trabalho> <modelo.onnx> f02 f11 f04 f09"""
import sys, os, numpy as np, cv2, onnxruntime as ort
W, MOD = sys.argv[1], sys.argv[2]; os.chdir(W); os.makedirs("fotos_hd", exist_ok=True)
so = ort.SessionOptions(); so.intra_op_num_threads = 4; s = ort.InferenceSession(MOD, so, providers=["CPUExecutionProvider"])
for n in sys.argv[3:]:
    im = cv2.imread(f"fotos/{n}.jpg"); h, w = im.shape[:2]; H = 1920; Wd = round(w * H / h)
    if Wd < 1080: Wd = 1080; H = round(h * Wd / w)
    out = np.zeros((h * 4, w * 4, 3), np.float32); T = 320; P = 16
    for y in range(0, h, T):
        for x in range(0, w, T):
            y0, x0 = max(0, y - P), max(0, x - P); y1, x1 = min(h, y + T + P), min(w, x + T + P)
            t = im[y0:y1, x0:x1][:, :, ::-1].astype(np.float32).transpose(2, 0, 1)[None] / 255.
            r = s.run(None, {"input": t})[0][0].transpose(1, 2, 0)[:, :, ::-1]
            oy, ox = (y - y0) * 4, (x - x0) * 4; hh, ww = min(T, h - y) * 4, min(T, w - x) * 4
            out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[oy:oy + hh, ox:ox + ww]
    sr = cv2.resize(np.clip(out, 0, 1) * 255, (Wd, H), interpolation=cv2.INTER_AREA)
    lz = cv2.resize(im, (Wd, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    cv2.imwrite(f"fotos_hd/{n}.png", np.clip(.7 * sr + .3 * lz, 0, 255).astype(np.uint8)); print("ok", n, Wd, H, flush=True)
