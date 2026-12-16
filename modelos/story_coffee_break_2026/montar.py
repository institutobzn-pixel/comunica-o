"""Story — Coffee break do Curso de Camareiras, Instituto BZN, 16/12/2026. 1080x1920, cerca de 13 s.
Fotos sem filtro, sem correção de cor e sem IA: só recorte 9:16, zoom lento, fusões suaves e final em preto.
Uso: python3 montar.py <foto1> <foto2> <foto3> <pasta_overlays> <saida.mp4>"""
import sys, subprocess, cv2, numpy as np
F, OV, OUT = sys.argv[1:4], sys.argv[4], sys.argv[5]
W, H, FPS = 1080, 1920, 30
CENAS = [(F[0], 4.6, 1.00, 1.07), (F[1], 4.0, 1.07, 1.00), (F[2], 4.0, 1.00, 1.07)]   # (foto, duração, zoom início, zoom fim)
XF = 0.7; PRETO = 1.6
ini = []; t = 0
for c in CENAS: ini.append(t); t += c[1] - XF
T_FIM = t + XF; DUR = T_FIM + PRETO
TXT = [("logo", 0.0, T_FIM - 0.2), ("titulo", 0.35, 3.6), ("pausa", ini[1] + 0.4, 3.0)]

def cobrir(p):   # recorte central em 9:16, sem mexer na cor
    im = cv2.imread(p); h, w = im.shape[:2]
    if w / h > W / H: nw = round(h * W / H); im = im[:, (w - nw) // 2:(w - nw) // 2 + nw]
    else: nh = round(w * H / W); im = im[(h - nh) // 2:(h - nh) // 2 + nh]
    return im
FOTOS = [cobrir(c[0]) for c in CENAS]
ease = lambda x: x * x * (3 - 2 * x)
def quadro(i, tl):
    im = FOTOS[i]; h, w = im.shape[:2]; _, d, z0, z1 = CENAS[i]
    z = z0 + (z1 - z0) * ease(min(max(tl / d, 0), 1)); s = W / w * z
    M = np.float32([[s, 0, W / 2 - s * w / 2], [0, s, H / 2 - s * h / 2]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
OVS = {n: cv2.imread(f"{OV}/{n}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) for n, _, _ in TXT}
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{DUR:.3f}",
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
    "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for k in range(round(DUR * FPS)):
    t = k / FPS; fr = np.zeros((H, W, 3), np.float32)
    for i, (a, b) in enumerate(zip(ini, ini[1:] + [T_FIM])):
        e = a + CENAS[i][1]
        if a <= t < e:
            alpha = 1.0 if i == 0 else min(1.0, (t - a) / XF)
            if i == len(CENAS) - 1: alpha = min(alpha, max(0.0, (e - t) / XF))   # escurece até o preto
            fr = fr * (1 - alpha) + quadro(i, t - a) * alpha if i > 0 else quadro(i, t - a) * (alpha if i < len(CENAS) - 1 else 1)
    if t >= T_FIM: fr[:] = 0
    for n, t0, d in TXT:
        if t0 <= t < t0 + d:
            a = min(1, (t - t0) / 0.35, (t0 + d - t) / 0.35); o = OVS[n]
            al = o[:, :, 3:4] / 255 * a; fr = fr * (1 - al) + o[:, :, :3] * al
    enc.stdin.write(np.clip(fr + 0.5, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("ok", OUT, round(DUR, 2), "s")
