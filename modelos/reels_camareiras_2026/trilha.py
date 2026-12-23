"""Trilha original (gerada por código, sem IA e sem samples) do Reels 'Formação de Camareiras'.
Piano e cordas suaves em Ré maior; abre leve, sobe no título, fica baixa sob as falas, cresce na entrega de certificados e resolve no cartão final.
Inclui efeitos sutis (whoosh) nas entradas de cada dia. Uso: python3 trilha.py saida.wav"""
import sys, wave, numpy as np
from roteiro import DUR, SECOES as SC
SR = 44100; N = int((DUR + 3) * SR); rng = np.random.default_rng(7)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
NT = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
hz = lambda n: 440 * 2 ** ((NT[n[:-1]] + 12 * (int(n[-1]) - 4) - 9) / 12)
def put(s, t0, amp=1., pan=0.):
    a = int(t0 * SR); n = min(len(s), N - a)
    if n > 0: L[a:a+n] += s[:n] * amp * np.cos((pan + 1) * np.pi / 4) * 1.41; R[a:a+n] += s[:n] * amp * np.sin((pan + 1) * np.pi / 4) * 1.41
def env(n, a, r):
    e = np.ones(n, np.float32); a = int(a * SR); r = int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.linspace(1, 0, r)
    return e
def pad(ns, t0, t1, amp=.04, att=.8, rel=1.2):
    n = int((t1 - t0 + rel) * SR); t = np.arange(n) / SR; o = np.zeros(n, np.float32)
    for x in ns:
        f = hz(x)
        for d in (-.003, .003):
            for h in range(1, 6): o += np.sin(2 * np.pi * f * (1 + d) * h * t + rng.uniform(0, 6)) / h ** 1.9
    put(o * env(n, att, rel) / (len(ns) * 2), t0, amp, rng.uniform(-.2, .2))
def piano(x, t0, amp=.1, dur=2.8, pan=0.):
    f = hz(x); n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros(n, np.float32)
    for h in range(1, 9):
        if f * h > 9000: break
        o += np.sin(2 * np.pi * f * h * np.sqrt(1 + .0004 * h * h) * t) / h ** 1.15 * np.exp(-t * (1.1 + .6 * h))
    o[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR)); put(o * env(n, 0, .25) / 2, t0, amp, pan)
def kick(t0, amp=.2):
    n = int(.35 * SR); t = np.arange(n) / SR; f = 45 + 80 * np.exp(-t * 30)
    put((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32), t0, amp)
def shaker(t0, amp=.012):
    n = int(.07 * SR); z = rng.standard_normal(n).astype(np.float32); z = np.diff(np.concatenate([[0], z])); put(z * np.exp(-np.arange(n) / SR * 60), t0, amp, .35)
def whoosh(t0, d=.7, amp=.05):
    n = int(d * SR); z = rng.standard_normal(n).astype(np.float32); z = z - np.convolve(z, np.ones(10) / 10, "same")
    put(z * np.sin(np.linspace(0, np.pi, n)) ** 2, t0 - d * .6, amp, .2)
def swell(t0, amp=.25):
    n = int(2.2 * SR); t = np.arange(n) / SR; f = 36 + 30 * np.exp(-t * 4)
    put((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.8)).astype(np.float32), t0, amp)
BPM = 84; B = 60 / BPM; BAR = 4 * B
CH = {"D": (["F#3", "A3", "D4"], "D2", ["D4", "F#4", "A4", "F#4"]), "A": (["E3", "A3", "C#4"], "A2", ["C#4", "E4", "A4", "E4"]),
      "Bm": (["F#3", "B3", "D4"], "B2", ["B3", "D4", "F#4", "D4"]), "G": (["G3", "B3", "D4"], "G2", ["B3", "D4", "G4", "D4"])}
PROG = ["D", "A", "Bm", "G"]
def secao(t0, t1, nivel, ritmo=False, cordas=False, k0=0):
    t = t0; k = k0
    while t < t1 - .05:
        c = PROG[k % 4]; tf = min(t + BAR, t1); ns, bx, ar = CH[c]
        pad(ns, t, tf, .035 * nivel); pad([bx], t, tf, .03 * nivel)
        if cordas: pad([n[:-1] + str(int(n[-1]) + 1) for n in ns], t, tf, .022 * nivel, att=.5)
        for j in range(8):
            tj = t + j * B / 2
            if tj >= tf: break
            piano(ar[j % 4], tj, .045 * nivel, pan=.3 * np.sin(j))
            if ritmo:
                shaker(tj + B / 4, .012 * nivel)
                if j % 4 == 0: kick(tj, .16 * nivel)
        t = tf; k += 1
    return k
# ABERTURA: piano delicado, sobe até o título
pad(["D3", "A3"], 0, SC["titulo"], .04, att=.5)
for i, x in enumerate(["A4", "F#4", "D5", "A4", "B4", "F#4", "E5", "A4"]): piano(x, .05 + i * B * .9, .06, pan=.3 * (-1) ** i)
whoosh(SC["titulo"], 1.0, .045); swell(SC["titulo"], .22)
pad(["D3", "F#3", "A3", "D4"], SC["titulo"], SC["dia1"], .05, att=.2)
for i, x in enumerate(["D5", "A4", "F#4", "A4"]): piano(x, SC["titulo"] + .05 + i * B, .07, dur=3)
# DIAS 1 e 2: leve; dia 2 ganha ritmo suave
whoosh(SC["dia1"]); k = secao(SC["dia1"], SC["dia2"], .8)
whoosh(SC["dia2"]); k = secao(SC["dia2"], SC["dia3"], .85, ritmo=True, k0=k)
# DIA 3: cordas entram; certificados = ponto alto
whoosh(SC["dia3"]); k = secao(SC["dia3"], SC["certificados"], .9, ritmo=True, cordas=True, k0=k)
swell(SC["certificados"], .15); secao(SC["certificados"], SC["fim"], 1.0, ritmo=True, cordas=True, k0=k)
# CARTÃO FINAL: resolve em Ré
swell(SC["fim"], .2); pad(["D3", "F#3", "A3", "D4"], SC["fim"], DUR, .06, att=.3, rel=2.0); pad(["D2"], SC["fim"], DUR, .05, rel=2.0)
for i, x in enumerate(["D4", "F#4", "A4", "D5", "F#5"]): piano(x, SC["fim"] + .1 + i * B / 2, .07, dur=4)
m = np.stack([L, R], 1)[:int(DUR * SR)]; m /= np.abs(m).max() + 1e-6; m *= .8
f = np.ones(len(m), np.float32); nf = int(2.0 * SR); f[-nf:] = np.linspace(1, 0, nf) ** 1.5; m *= f[:, None]
o = wave.open(sys.argv[1], "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((m * 32767).astype(np.int16).tobytes()); o.close()
print("trilha ok", DUR)
