"""Melhora as fotos da graduação: super-resolução (Real-ESRGAN), rostos com CodeFormer em fidelidade alta (não muda ninguém)
e acerto suave de luz/cor. Uso: python3 realcar_fotos.py <modelos> <pasta_orig> <pasta_saida>"""
import sys, os, glob, time, numpy as np, cv2
MD, IN, OUT = sys.argv[1:4]
sys.argv = ["x", MD]; sys.path.insert(0, "/home/user/comunica-o/modelos/recomeco")
import realcar
import onnxruntime as ort
CF = ort.InferenceSession(f"{MD}/codeformer.onnx", providers=["CPUExecutionProvider"])
src = open("/home/user/comunica-o/modelos/valeria/realcar_v.py").read(); exec(src[src.index("def codeformer"):src.index("os.chdir(W)")])

def rostos(img, thr=0.6):
    """Todos os rostos (RetinaFace) em blocos de 640 px, com supressão de repetidos."""
    H, Wd = img.shape[:2]; res = []
    for y0 in range(0, max(1, H - 320), 480):
        for x0 in range(0, max(1, Wd - 320), 480):
            t = img[y0:y0 + 640, x0:x0 + 640]; pad = np.zeros((640, 640, 3), np.uint8); pad[:t.shape[0], :t.shape[1]] = t
            x = ((pad.astype(np.float32) - 127.5) / 128.0).transpose(2, 0, 1)[None]; out = realcar.DET.run(None, {"input": x})
            for k, st in enumerate((8, 16, 32)):
                sc, bb, kp = out[k][:, 0], out[k + 3], out[k + 6]; n = 640 // st
                cy, cx = np.mgrid[0:n, 0:n]; cen = np.stack([cx, cy], -1).reshape(-1, 2).repeat(2, 0) * st
                for i in np.where(sc > thr)[0]:
                    box = np.concatenate([cen[i] - bb[i, :2] * st, cen[i] + bb[i, 2:] * st]) + [x0, y0, x0, y0]
                    res.append((sc[i], box, (cen[i] + kp[i].reshape(5, 2) * st) + [x0, y0]))
    res.sort(key=lambda r: -r[0]); keep = []
    for r in res:
        b = r[1]
        if all(max(0, min(b[2], k[1][2]) - max(b[0], k[1][0])) * max(0, min(b[3], k[1][3]) - max(b[1], k[1][1])) < 0.3 * (b[2] - b[0]) * (b[3] - b[1]) for k in keep): keep.append(r)
    return keep

def tom(img):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB); L, A, B = cv2.split(lab)
    L = cv2.createCLAHE(clipLimit=1.4, tileGridSize=(8, 8)).apply(L)
    A = cv2.addWeighted(A, 0.85, np.full_like(A, 128), 0.15, 0); B = cv2.addWeighted(B, 0.85, np.full_like(B, 128), 0.15, 0)   # tira um pouco da cor amarelada
    o = cv2.cvtColor(cv2.merge([L, A, B]), cv2.COLOR_LAB2BGR)
    hsv = cv2.cvtColor(o, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.08
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)

os.makedirs(OUT, exist_ok=True)
for f in sorted(glob.glob(f"{IN}/*.jpg"), key=lambda p: int(os.path.basename(p).split(".")[0])):
    nome = os.path.basename(f)
    if nome == "21.jpg" or os.path.exists(f"{OUT}/{nome[:-4]}.png"): continue
    t0 = time.time(); img = cv2.imread(f); h, w = img.shape[:2]
    up = realcar.super_res(img); up = cv2.resize(up, (w * 2, h * 2), interpolation=cv2.INTER_AREA)
    lz = cv2.resize(img, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
    up = cv2.addWeighted(up, 0.8, lz, 0.2, 0)   # textura natural
    lzs = cv2.addWeighted(lz, 1.6, cv2.GaussianBlur(lz, (0, 0), 2.0), -0.6, 0)   # original ampliado e nítido
    fs = rostos(up); n = 0
    for sc, box, pts in fs:   # rosto pequeno: fica o original (a IA trocava óculos/olhos)
        if box[2] - box[0] >= 170: continue
        cx, cy, bw, bh = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) * 0.85, (box[3] - box[1]) * 0.9
        m = np.zeros(up.shape[:2], np.float32); cv2.ellipse(m, (int(cx), int(cy)), (int(bw), int(bh)), 0, 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), bw * 0.25)[..., None] * 0.85
        up = (up * (1 - m) + lzs * m).clip(0, 255).astype(np.uint8)
    for sc, box, pts in fs:
        if box[2] - box[0] >= 170: up = codeformer(up, pts, w=0.95, blend=0.4); n += 1   # só rostos grandes: nos pequenos a IA inventa detalhes
    up = tom(up)
    cv2.imwrite(f"{OUT}/{nome[:-4]}.png", up); print(nome, up.shape, "rostos", len(fs), "realçados", n, f"{time.time() - t0:.0f}s", flush=True)
print("FOTOS OK")
