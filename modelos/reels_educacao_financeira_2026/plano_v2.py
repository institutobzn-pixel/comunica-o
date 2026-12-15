"""Plano da versão 2 do Reels (capa + abertura de impacto 'METANOIA', sem música, final novo)."""
DUR = 62.0
# falas: (fonte, início, fim, instante no Reels) — frases reais, recortadas só em pausas
FALAS = [("v15", 46.78, 54.06, 3.20),   # prof.: "é uma mudança de mente, é uma metanoia ... mudar a nossa situação."
         ("v13", 1.08, 11.20, 12.30),   # Jefferson se apresenta e recomenda
         ("v13", 11.52, 18.06, 22.72),  # "muito bom pro dia a dia, sendo autônomo ou de carteira assinada"
         ("v13", 18.84, 27.30, 29.56),  # "com um professor muito determinado, focado em ajudar a todos"
         ("v15", 13.65, 22.10, 38.40),  # prof.: "tem o interesse dos alunos e querem aprender pra sair de uma situação difícil..."
         ("v15", 22.34, 28.50, 47.10),  # prof.: "é reorganizar... as suas receitas, as suas despesas"
         ("v13", 27.54, 28.70, 53.60)]  # Jefferson: "Conto com vocês. Obrigado."
def sinc(i, t):
    s, a, b, T = FALAS[i]; return a + (t - T)
# planos: (início, fim, tipo, fonte, entrada/foco)
TOM = [(0.00, 0.80, "capa", "", 0),
       (0.80, 1.20, "v", "v09", 4.0), (1.20, 1.60, "v", "v05", 4.0), (1.60, 2.00, "v", "v12", 1.0),
       (2.00, 2.40, "v", "v11", 0.5), (2.40, 2.80, "v", "v08", 2.0), (2.80, 3.20, "v", "v06", 8.0),
       (3.20, 5.60, "v", "v15", sinc(0, 3.20)), (5.60, 7.80, "v", "v10", 0.3), (7.80, 10.48, "v", "v15", sinc(0, 7.80)),
       (10.48, 12.30, "v", "v03", 0.5),
       (12.30, 15.13, "v", "v13", sinc(1, 12.30)), (15.13, 18.13, "v", "v02", 0.3), (18.13, 22.42, "v", "v13", sinc(1, 18.13)),
       (22.42, 24.42, "f", "f02", .5), (24.42, 26.42, "v", "v07", 0.0), (26.42, 28.12, "v", "v01", 0.3), (28.12, 29.26, "v", "v13", sinc(2, 28.12)),
       (29.26, 32.43, "v", "v09", 1.7), (32.43, 35.03, "v", "v06", 3.5), (35.03, 38.40, "v", "v14", 1.0),
       (38.40, 40.60, "v", "v15", sinc(4, 38.40)), (40.60, 42.60, "f", "f11", .5), (42.60, 44.60, "v", "v04", 1.5), (44.60, 46.85, "v", "v15", sinc(4, 44.60)),
       (46.85, 49.00, "v", "v02", 9.0), (49.00, 51.00, "f", "f04", .5), (51.00, 53.26, "v", "v03", 5.0),
       (53.26, 54.96, "v", "v13", sinc(6, 53.26)), (54.96, 59.00, "g", "f09", 0), (59.00, DUR, "fim", "", 0)]
XF = {54.96: 0.4, 59.00: 0.5}
def faixas():
    """trechos de vídeo que precisam de melhoria de imagem (com folga das fusões)"""
    out = []
    for t0, t1, tipo, src, p in TOM:
        if tipo == "v":
            x = XF.get(t0, 0); out.append((src, round(p - x, 3), round(t1 - t0 + x, 3)))
    return out
