"""Plano da versão 5 = versão 4 com a fala do Jefferson terminando em
"...focado em ajudar a todos que participaram desse curso também." (sem o "Conto com vocês. Obrigado.").
O resto do vídeo é igual e só anda 1,75 s para trás."""
import plano_v4 as _v4
CORTE, TIRA = 29.75, 1.75        # Jefferson termina a frase em 29,64 s; tira de 29,75 a 31,50
DUR = round(_v4.DUR - TIRA, 2)
FALAS = [f if f[3] < CORTE else (f[0], f[1], f[2], round(f[3] - TIRA, 2)) for f in _v4.FALAS if not (f[0] == "v13" and f[1] == 27.54)]
TOM = []
for t0, t1, k, s, o in _v4.TOM:
    t1 = DUR if t1 == _v4.DUR else t1
    if t0 == 27.30: TOM.append((t0, CORTE, k, s, o)); continue
    if t0 >= 31.50: t0 = round(t0 - TIRA, 2); t1 = t1 if t1 == DUR else round(t1 - TIRA, 2)
    TOM.append((t0, t1, k, s, o))
XF = {t0: (0.6 if t0 >= 56.1 - TIRA else 0.4) for t0, _, _, _, _ in TOM if t0 > 0}
DEST = _v4.DEST
LEG_GRUPO = round(_v4.LEG_GRUPO - TIRA, 2)
