"""Plano da versão 6 = versão 5 com o final simples, como a equipe pediu:
só a foto da turma (sem a fala final do professor, sem confete, sem brilho e sem cartão final), e escurece para o preto."""
import plano_v5 as _v5
G0 = 54.40; FOTO = 4.6; PRETO = 1.0
DUR = round(G0 + FOTO + PRETO, 2)
FALAS = [f for f in _v5.FALAS if f[3] < G0]                     # tira o convite final do professor
TOM = [s for s in _v5.TOM if s[0] < G0] + [(G0, G0 + FOTO, "gs", "f07", 0), (G0 + FOTO, DUR, "preto", "", 0)]
XF = {t0: (0.8 if t0 >= G0 + FOTO - 0.01 else 0.6 if t0 >= G0 else 0.4) for t0, _, _, _, _ in TOM if t0 > 0}
DEST = _v5.DEST
LEG_GRUPO = G0
