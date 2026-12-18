"""Story — Entrega de Certificados no último dia do Curso de Camareiras, no Hotel Master (18/12/2026), com agradecimento ao Hotel Master.
As fotos chegaram em 3 imagens com 2 fotos empilhadas cada; aqui são separadas (sem filtro e sem IA), em moldura arredondada com zoom leve,
fusões suaves, cartão de agradecimento e final em preto. Sem música (a equipe pode pôr no Instagram).
Uso: python3 montar.py <pasta_fotos> <pasta_overlays> <saida.mp4>"""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
F, OV, OUT = sys.argv[1:4]
A, B, C = "C7B88A76-1C90-47C5-9760-65A0571D7C7A", "169FFD35-E273-41A4-A503-48AE4C6C7A41", "DEC2EBA6-13C5-4DFC-92CE-7511CE719165"
CORTE = 1147                                   # linha onde termina a foto de cima
ORDEM = [(B, 0), (A, 0), (A, 1), (C, 0), (C, 1)]   # turma toda primeiro; a 2ª foto da turma toda é quase igual e ficou de fora
SEG, XF = 3.0, 0.6
FX, FY, FW, FH = 60, 520, 960, 853             # moldura
FPS = 30
P = len(ORDEM) * SEG - (len(ORDEM) - 1) * XF  # fim das fotos
CART, X2, PRETO = 3.6, 0.6, 1.2
DUR = P + CART + PRETO
bg = Image.open(f"{OV}/bg.png").convert("RGB"); fim = np.asarray(Image.open(f"{OV}/fim.png").convert("RGB")).astype(np.float32)
mask = Image.new("L", (FW, FH), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, FW - 1, FH - 1], 30, fill=255)
sh = Image.new("L", (1080, 1920), 0); ImageDraw.Draw(sh).rounded_rectangle([FX - 6, FY - 6, FX + FW + 6, FY + FH + 6], 34, fill=255)
base = Image.composite(Image.new("RGB", (1080, 1920), (255, 255, 255)), bg, sh)   # borda branca fina
fotos = []
for n, i in ORDEM:
    im = Image.open(f"{F}/{n}.jpeg").convert("RGB"); w, h = im.size
    im = im.crop((0, 2, w, CORTE - 2)) if i == 0 else im.crop((0, CORTE + 2, w, h))
    fotos.append(im)
def foto(k, u):   # u: 0..1 dentro do tempo da foto → zoom 1.00 → 1.06
    im = fotos[k]; w, h = im.size; z = 1.0 + 0.06 * u
    cw, ch = w / z, w / z * FH / FW
    if ch > h: ch = h / z; cw = ch * FW / FH
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    return im.resize((FW, FH), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in range(int(round(DUR * FPS))):
    t = f / FPS
    if t < P + X2:
        img = None
        for k in range(len(ORDEM)):
            t0 = k * (SEG - XF); t1 = t0 + SEG
            if t0 <= t < t1:
                p = foto(k, (t - t0) / SEG)
                if img is None: img = p
                else: img = Image.blend(img, p, min(1, (t - t0) / XF))
        if img is None: img = foto(len(ORDEM) - 1, 1.0)
        fr = base.copy(); fr.paste(img, (FX, FY), mask); a = np.asarray(fr).astype(np.float32)
        if t > P - X2: m = (t - (P - X2)) / (2 * X2); a = a * (1 - m) + fim * m
    else:
        a = fim.copy()
    if t < 0.4: a = a * (t / 0.4)                      # entra suave
    if t > P + CART: a = a * max(0, 1 - (t - P - CART) / 1.0)   # escurece até o preto
    enc.stdin.write(np.clip(a, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("ok", OUT, round(DUR, 2), "s")
