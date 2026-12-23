"""Roteiro do Reels v2 'Formação de Camareiras' (16, 17 e 18/12/2026) — SEM música, sem efeitos, sem mexer na qualidade.
Só vozes e o som real das cenas. Fontes (vídeos da equipe):
  n1 = 1º dia (Instituto BZN) · n2a, n2c = 2º dia (n2c = entrevista da diretora com Roberto Snel)
  canva = 3º dia no Hotel Master (export do Canva, 1080p) · m1..m6 = vídeos .mov do 3º dia (horizontais) · foto = turma com certificados.
Blocos: ("B", fonte, entrada, duração, opções) = cena com som ambiente
        ("F", fonte, início, fim, cortes, etiquetas) = fala (imagem sincronizada; 'cortes' = cenas por cima da voz: (deslocamento, duração, fonte, entrada))
        ("SEC", nome) = entrada de dia (fusão suave + selo)"""
G = 0.25   # respiro entre falas
BLOCOS = [
    # ABERTURA
    ("B", "n1", 1.0, 1.5, {}), ("B", "n2a", 13.0, 1.5, {}), ("B", "canva", 22.5, 1.4, {}), ("B", "m6", 7.0, 1.6, {}),
    ("B", "n2a", 3.5, 1.4, {}), ("B", "n2a", 0.5, 3.0, {"xf": .4}),
    # DIA 1 · 16/12
    ("SEC", "dia1"),
    ("B", "n1", 79.0, 1.6, {}), ("B", "n1", 84.0, 1.4, {}),
    ("F", "n1", 193.15, 207.85, [(6.2, 2.6, "n1", 90.0)], [("tag_marisa_p", 50, 470, 0.3, 3.4)]),
    ("F", "n1", 150.40, 165.65, [(8.6, 2.4, "n1", 139.0)], [("tag_aluna", 270, 650, 0.3, 3.4)]),
    ("F", "n1", 183.00, 191.25, [(0.0, 2.0, "n1", 129.0)], []),
    # DIA 2 · 17/12
    ("SEC", "dia2"),
    ("B", "n2a", 4.5, 1.5, {}), ("B", "n2a", 85.5, 1.6, {}),
    ("F", "n2a", 164.25, 172.55, [], [("tag_juliana", 200, 400, 0.3, 3.4)]),
    ("F", "n2a", 177.25, 187.85, [(0.0, 1.8, "n2a", 9.0)], []),
    ("F", "n2a", 210.85, 218.10, [(0.0, 1.8, "n2a", 24.0)], []),
    ("B", "n2a", 66.5, 1.8, {}),
    ("F", "n2c", 4.05, 10.25, [], [("tag_roberto", 200, 340, 0.4, 5.4), ("tag_diretora", 595, 570, 0.4, 5.4)]),
    ("F", "n2c", 27.05, 35.70, [(4.2, 2.6, "n2a", 150.0)], []),
    ("F", "n2c", 60.70, 73.30, [(5.6, 2.6, "n2b", 53.0)], []),
    ("F", "n2c", 117.85, 123.80, [(0.0, 2.6, "n2a", 12.5)], []),
    # DIA 3 · 18/12 · HOTEL MASTER
    ("SEC", "dia3"),
    ("F", "canva", 2.00, 21.40, [(7.0, 2.6, "m1", 3.0), (10.0, 3.2, "m3", 0.3)], []),
    ("F", "m2", 10.45, 18.30, [], [("tag_vitoria", 140, 760, 0.3, 3.4)]),
    ("B", "m4", 0.5, 2.2, {}), ("B", "m6", 2.0, 2.6, {}),
    ("F", "m2", 42.05, 49.90, [(2.3, 2.8, "canva", 24.5)], []),
    ("B", "m5", 1.2, 3.03, {}),
    ("B", "foto", 0, 4.2, {"xf": .4}),
    ("B", "fim", 0, 5.0, {"xf": .6}),
]
FRASES = [("f1", 0.10, 1.95), ("f2", 2.10, 1.85), ("f3", 4.05, 2.70)]   # sobre a abertura
