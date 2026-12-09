"""Trilha original 'hype' (120 bpm, Mi menor): intro com tensão, drop forte, respiro nas câmeras lentas e impacto final.
Uso: python3 trilha.py saida.wav duração t_final"""
import sys, wave, numpy as np
SR = 44100; END = float(sys.argv[2]); TF = float(sys.argv[3]); N = int((END + 3) * SR); rng = np.random.default_rng(5)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32); B = 0.5
NT = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
hz = lambda n: 440 * 2 ** ((NT[n[:-1]] + 12 * (int(n[-1]) - 4) - 9) / 12)
def put(s, t0, amp=1.0, pan=0.0):
    a = int(t0 * SR); n = min(len(s), N - a)
    if n > 0: L[a:a + n] += s[:n] * amp * np.cos((pan + 1) * np.pi / 4) * 1.41; R[a:a + n] += s[:n] * amp * np.sin((pan + 1) * np.pi / 4) * 1.41
def kick(t0, a=.9):
    n = int(.45 * SR); t = np.arange(n) / SR; f = 45 + 110 * np.exp(-t * 32)
    put((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)).astype(np.float32), t0, a)
def clap(t0, a=.35):
    n = int(.25 * SR); t = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32)
    z = z - np.convolve(z, np.ones(5) / 5, "same"); env = np.exp(-t * 22) * (1 + .6 * (t < .012))
    put(z * env, t0, a, .05)
def hat(t0, a=.08, op=False):
    n = int((.18 if op else .05) * SR); t = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32)
    z = z - np.convolve(z, np.ones(3) / 3, "same"); put(z * np.exp(-t * (14 if op else 70)), t0, a, .3)
def bass808(note, t0, dur, a=.55):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(note) * (1 + .25 * np.exp(-t * 30))
    s = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, (dur - t) * 20) * np.exp(-t * 1.2)
    put(s.astype(np.float32), t0, a)
def stab(notes, t0, a=.12, dur=.35):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for x in notes:
        f = hz(x); s += (np.sign(np.sin(2 * np.pi * f * t)) * .4 + np.sin(2 * np.pi * f * 2 * t) * .3).astype(np.float32)
    s *= np.exp(-t * 9); put(s / len(notes), t0, a, rng.uniform(-.3, .3))
def pad(notes, t0, t1, a=.05):
    n = int((t1 - t0) * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for x in notes:
        for det in (.997, 1.003): s += np.sin(2 * np.pi * hz(x) * det * t + rng.uniform(0, 6)).astype(np.float32)
    env = np.minimum(1, t / .6) * np.minimum(1, (t1 - t0 - t) / .5); put(s * env / len(notes), t0, a)
def riser(t0, t1, a=.12):
    n = int((t1 - t0) * SR); t = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32)
    k = np.linspace(2, 60, n).astype(int); z = np.array([z[max(0, i - k[i]):i + 1].mean() for i in range(0, n)], np.float32) if n < 200000 else z
    put(z * (t / (t1 - t0)) ** 2, t0, a)
def impact(t0, a=.7):
    n = int(2.2 * SR); t = np.arange(n) / SR; f = 38 + 60 * np.exp(-t * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + rng.standard_normal(n) * np.exp(-t * 9) * .3
    put(s.astype(np.float32), t0, a)
PROG = [("E2", ["E3", "G3", "B3"]), ("C2", ["C3", "E3", "G3"]), ("D2", ["D3", "F#3", "A3"]), ("B1", ["B2", "D#3", "F#3"])]
DROP = 4.0
# intro (tensão)
pad(["E3", "B3", "G4"], 0, DROP, .06); riser(1.5, DROP, .16)
for i in range(8): hat(i * B, .05)
kick(0, .6); kick(2.0, .5)
impact(DROP, .75)
# seções com batida (pausas nas câmeras lentas são marcadas pelas faixas abaixo)
def batida(t0, t1, full=True):
    t = t0; k = 0
    while t < t1 - 1e-3:
        bx, ch = PROG[(k // 4) % 4]; bar = t
        for j in range(4):
            tb = bar + j * B
            if tb >= t1: break
            if full or j in (0, 2): kick(tb, .85 if j == 0 else .7)
            if j in (1, 3) and full: clap(tb, .32)
            hat(tb + B / 2, .07); hat(tb + B * .75, .045)
            if full and j == 0: stab(ch, tb, .11); stab(ch, tb + B * 1.5, .08)
        bass808(bx, bar, min(2.0, t1 - bar) - .05, .5 if full else .35)
        pad(ch, bar, min(bar + 2.0, t1), .03)
        t = bar + 2.0; k += 4
slow1 = (DROP + 16 * B, DROP + 16 * B + 7 * B)   # aprox. a 1ª câmera lenta
batida(DROP, slow1[0])
pad(["E3", "G3", "B3", "E4"], slow1[0], slow1[1] + 2.0, .07); impact(slow1[0], .5); riser(slow1[1] - 1.0, slow1[1] + 2.0, .14)
batida(slow1[1] + 2.0, TF - 1.5)
riser(TF - 2.0, TF, .15); impact(TF, .9)
pad(["E2", "B2", "E3", "G3"], TF, END, .07)
for x in ("E3", "B3", "E4", "G4"): stab([x], TF + .02, .1, 1.6)
def rev(x, s):
    r = np.random.default_rng(s); n = int(1.6 * SR); t = np.arange(n) / SR; ir = r.standard_normal(n).astype(np.float32) * np.exp(-t / .35); ir /= np.sqrt((ir ** 2).sum())
    m = 1 << int(np.ceil(np.log2(len(x) + n))); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:len(x)].astype(np.float32)
L2 = L * .85 + rev(L, 1) * .25; R2 = R * .85 + rev(R, 2) * .25
e = int(END * SR); s0 = int((END - 1.2) * SR)
for ch in (L2, R2): ch[s0:e] *= np.linspace(1, 0, e - s0); ch[e:] = 0
st = np.tanh(np.stack([L2, R2], 1)[:e] * 1.2); st /= np.abs(st).max() / .89
o = wave.open(sys.argv[1], "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((st * 32767).astype(np.int16).tobytes()); o.close()
print("trilha ok")
