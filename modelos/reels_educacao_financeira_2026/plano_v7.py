"""Plano da versão 7 (escolha da equipe: "Foto + cartão azul"):
versão 6 + "Parabéns, turma!" em cima da foto e "Obrigado por fazerem parte!" embaixo,
e no fim o cartão azul com a logo ("Conhecimento que transforma realidades"). Sem confete, sem brilho e sem o professor falando no final."""
import plano_v6 as _v6
G0, FOTO, CARTAO = _v6.G0, _v6.FOTO, 3.2
DUR = round(G0 + FOTO + CARTAO, 2)
FALAS = _v6.FALAS
TOM = [s for s in _v6.TOM if s[0] < G0] + [(G0, G0 + FOTO, "gs", "f07", 0), (G0 + FOTO, DUR, "fim", "", 0)]
XF = {t0: (0.6 if t0 >= G0 else 0.4) for t0, _, _, _, _ in TOM if t0 > 0}
DEST = _v6.DEST + [("parabens", G0 + 0.45, FOTO - 0.55)]
LEG_GRUPO = G0
