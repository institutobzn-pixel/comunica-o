"""Trilha original do Reels '2ª Turma de Educação Financeira 2026':
gancho com tensão (pulso grave), respiro no título, cresce com o depoimento, emoção na 'mudança de mente', resolve no final.
Uso: python3 trilha.py saida.wav"""
import sys, json, wave, numpy as np
SR = 44100; END = 57.0; N = int((END + 4) * SR); rng = np.random.default_rng(11)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
NT = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
hz = lambda n: 440 * 2 ** ((NT[n[:-1]] + 12 * (int(n[-1]) - 4) - 9) / 12)
def put(s, t0, amp=1, pan=0):
    a = int(t0 * SR); n = min(len(s), N - a)
    if n > 0:
        L[a:a+n] += s[:n] * amp * np.cos((pan + 1) * np.pi / 4) * 1.41; R[a:a+n] += s[:n] * amp * np.sin((pan + 1) * np.pi / 4) * 1.41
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
            for h in range(1, 6): o += np.sin(2 * np.pi * f * (1 + d) * h * t + rng.uniform(0, 6)) / h ** 1.8
    put(o * env(n, att, rel) / (len(ns) * 2), t0, amp, rng.uniform(-.2, .2))
def piano(x, t0, amp=.1, dur=2.5, pan=0):
    f = hz(x); n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros(n, np.float32)
    for h in range(1, 9):
        if f * h > 9000: break
        o += np.sin(2 * np.pi * f * h * np.sqrt(1 + .0004 * h * h) * t) / h ** 1.1 * np.exp(-t * (1.2 + .6 * h))
    o[:int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR)); put(o * env(n, 0, .2) / 2, t0, amp, pan)
def pluck(x, t0, amp=.05, pan=0):
    f = hz(x); n = int(.6 * SR); t = np.arange(n) / SR
    o = (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .25 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 7)
    put(o.astype(np.float32), t0, amp, pan)
def kick(t0, amp=.35):
    n = int(.35 * SR); t = np.arange(n) / SR; f = 45 + 80 * np.exp(-t * 30)
    put((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32), t0, amp)
def clap(t0, amp=.07):
    n = int(.18 * SR); t = np.arange(n) / SR; z = rng.standard_normal(n).astype(np.float32)
    z = z - np.convolve(z, np.ones(6) / 6, "same"); put(z * np.exp(-t * 28), t0, amp)
def hat(t0, amp=.025):
    n = int(.05 * SR); z = rng.standard_normal(n).astype(np.float32); z = np.diff(np.concatenate([[0], z])); put(z * np.exp(-np.arange(n) / SR * 90), t0, amp, .3)
def boom(t0, amp=.4):
    n = int(2.5 * SR); t = np.arange(n) / SR; f = 32 + 40 * np.exp(-t * 4)
    put((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)).astype(np.float32), t0, amp)
def whoosh(t0, t1, amp=.08):
    n = int((t1 - t0) * SR); z = rng.standard_normal(n).astype(np.float32); z = z - np.convolve(z, np.ones(12) / 12, "same")
    e = np.sin(np.linspace(0, np.pi, n)) ** 2; put(z * e, t0, amp)
def riser(t0, t1, amp=.05):
    n = int((t1 - t0) * SR); z = rng.standard_normal(n).astype(np.float32); z = z - np.convolve(z, np.ones(5) / 5, "same"); put(z * np.linspace(0, 1, n) ** 3, t0, amp)

B = 60 / 100; BAR = 4 * B
CH = {"G": (["G3", "B3", "D4"], "G2", ["G4", "B4", "D5", "B4"]), "D": (["F#3", "A3", "D4"], "D2", ["F#4", "A4", "D5", "A4"]),
      "Em": (["E3", "G3", "B3"], "E2", ["E4", "G4", "B4", "G4"]), "C": (["E3", "G3", "C4"], "C2", ["E4", "G4", "C5", "G4"])}
PROG = ["Em", "C", "G", "D"]
def secao(t0, t1, nivel, bateria=False, cordas=False, arp=True):
    t = t0; k = 0
    while t < t1 - 0.05:
        c = PROG[k % 4]; tf = min(t + BAR, t1); ns, bx, ar = CH[c]
        pad(ns, t, tf, .035 * nivel); pad([bx], t, tf, .03 * nivel)
        if cordas: pad([n[:-1] + str(int(n[-1]) + 1) for n in ns], t, tf, .02 * nivel, att=.4)
        for j in range(8):
            tj = t + j * B / 2
            if tj >= tf: break
            if arp: piano(ar[j % 4], tj, .045 * nivel, pan=.3 * np.sin(j))
            if bateria:
                hat(tj + B / 4, .02 * nivel)
                if j % 2 == 0: kick(tj, .28 * nivel)
                if j in (2, 6): clap(tj, .06 * nivel)
        pluck(ar[2], t, .04 * nivel, -.3); t = tf; k += 1


T_TIT, T_J1, T_J2, T_P2, T_P3, T_J4, T_GRP, T_FIM = 6.27, 8.47, 18.89, 34.48, 41.24, 49.02, 50.38, 54.2
# GANCHO: drone grave + pulso de "coração" + notas soltas (curiosidade)
pad(["E2", "B2"], 0, T_TIT, .05, att=.6, rel=.6)
pad(["E3", "B3", "F#4"], 0.8, T_TIT, .02, att=2.0, rel=.6)
for k in range(int(T_TIT / (2 * B))):
    kick(0.3 + k * 2 * B, .16); kick(0.3 + k * 2 * B + .25, .09)
for i, x in enumerate(["B4", "F#4", "G4", "E5", "B4", "F#4"]):
    piano(x, 0.6 + i * 2 * B, .05, dur=3, pan=.3 * (-1) ** i)
riser(T_TIT - 1.3, T_TIT, .04)
# TÍTULO: respiro, acorde abre
boom(T_TIT, .22); pad(["E3", "G3", "B3", "D4"], T_TIT, T_J1, .05, att=.15, rel=1.0); pad(["E2"], T_TIT, T_J1, .05, att=.1)
for i, x in enumerate(["E5", "B4", "G4", "B4"]): piano(x, T_TIT + .05 + i * B, .07, dur=3)
# JEFFERSON: piano em arpejo; ritmo leve entra no 2º trecho
secao(T_J1, T_J2, .8, bateria=False)
secao(T_J2, T_P2, .85, bateria=True)
# PROFESSOR: entram cordas
secao(T_P2, T_P3, .95, bateria=True, cordas=True)
# PONTO EMOCIONAL: sem bateria, cordas largas e melodia
riser(T_P3 - 1.0, T_P3, .03)
t = T_P3; k = 0
while t < T_J4 - .05:
    c = ["C", "G", "D", "Em"][k % 4]; tf = min(t + BAR, T_J4); ns, bx, ar = CH[c]
    pad(ns, t, tf, .05); pad([bx], t, tf, .04); pad([n[:-1] + str(int(n[-1]) + 1) for n in ns], t, tf, .035, att=.6)
    for j in range(4): piano(ar[j], t + j * B, .055, dur=3, pan=.25 * np.sin(j + k))
    piano(ar[2][:-1] + str(int(ar[2][-1]) + 1), t, .05, dur=4); t = tf; k += 1
# FINAL: "Conto com vocês" -> foto da turma abre luminosa -> cartão
pad(["G3", "B3", "D4"], T_J4, T_GRP, .04, att=.3)
boom(T_GRP, .2)
secao(T_GRP, T_FIM, 1.0, bateria=True, cordas=True)
pad(["G3", "B3", "D4", "G4"], T_FIM, END, .06, att=.2, rel=2.5); pad(["G2"], T_FIM, END, .05, rel=2.5)
for i, x in enumerate(["G4", "B4", "D5", "G5"]): piano(x, T_FIM + i * B / 2, .07, dur=4)
# saída
m = np.stack([L, R], 1)[:int(END * SR)]; m /= np.abs(m).max() + 1e-6; m *= .8
f = np.ones(len(m), np.float32); nf = int(1.8 * SR); f[-nf:] = np.linspace(1, 0, nf) ** 1.5; m *= f[:, None]
o = wave.open(sys.argv[1], "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((m * 32767).astype(np.int16).tobytes()); o.close()
print("trilha ok", END)
