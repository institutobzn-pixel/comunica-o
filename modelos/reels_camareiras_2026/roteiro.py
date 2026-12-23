"""Roteiro do Reels 'Formação de Camareiras' (16, 17 e 18/12/2026). Todos os tempos em segundos.
Fontes: d1 = vídeo do 1º dia (Instituto BZN), d2 = 2º dia (Instituto BZN, entrevista com Roberto Snel),
canva = 3º dia no Hotel Master (export do Canva), m1..m6 = vídeos .mov do 3º dia (horizontais)."""
DUR = 85.0
# falas: id -> (fonte, início, fim, instante no Reels). Nenhuma frase alterada; só recortada em pausas.
FALAS = {
    "mp":    ("d1", 233.70, 241.80, 12.10),   # Marisa Pinheiro: "Fizemos o primeiro dia... da importância do hóspede"
    "aluna": ("d1", 189.70, 196.15, 20.45),   # Marisa (aluna): "para mim é uma nova experiência... trabalhar em um hotel"
    "dir":   ("d2", 161.95, 168.15, 29.50),   # Diretora: "eu estou agora com Roberto Snel... Rede Master"
    "rob1":  ("d2", 218.60, 229.30, 35.95),   # Roberto: "Uma empresa forte como a Master... quem sabe numa governanta"
    "rob2":  ("d2", 275.79, 282.15, 46.65),   # Roberto: "o instituto está de parabéns... ótimos frutos"
    "hotel": ("canva", 2.00, 8.62, 53.30),    # "Estamos aqui hoje no terceiro dia... hoje é no Hotel Master"
    "vit1":  ("m2", 10.45, 16.90, 62.30),     # Vitória: "Estou muito feliz, abriu muito a minha mente... me surpreendi"
    "vit2":  ("m2", 42.05, 49.90, 71.40),     # Vitória: "muito feliz pela oportunidade... muito obrigada"
}
def S(f, t): s, a, b, T = FALAS[f]; return a + (t - T)   # ponto da fonte sincronizado com a voz
# planos: (início, fim, tipo, fonte, ponto de entrada, opções). tipo v = vertical, h = horizontal em moldura, card = cartão final
PLANOS = [
    (0.00, 1.40, "v", "d1", 1.0, {}),
    (1.40, 2.70, "v", "d2", 10.0, {}),
    (2.70, 4.00, "v", "canva", 22.5, {}),
    (4.00, 5.30, "v", "d2", 142.0, {}),
    (5.30, 6.60, "h", "m6", 7.0, {"cx": .55}),
    (6.60, 9.40, "v", "d2", 0.5, {"xf": .4}),
    # DIA 1
    (9.40, 10.90, "v", "d1", 88.0, {"xf": .35}),
    (10.90, 12.10, "v", "d1", 97.5, {}),
    (12.10, 15.10, "v", "d1", S("mp", 12.10), {}),
    (15.10, 17.30, "v", "d1", 157.0, {}),
    (17.30, 20.20, "v", "d1", S("mp", 17.30), {}),
    (20.20, 26.90, "v", "d1", S("aluna", 20.20), {}),
    # DIA 2
    (26.90, 28.20, "v", "d2", 64.0, {"xf": .35}),
    (28.20, 29.50, "v", "d2", 70.0, {}),
    (29.50, 35.70, "v", "d2", S("dir", 29.50), {"z": 1.18, "cy": .52}),
    (35.70, 40.00, "v", "d2", S("rob1", 35.70), {"z": 1.45, "cx": .36, "cy": .42}),
    (40.00, 42.60, "v", "d2", 312.0, {}),
    (42.60, 46.40, "v", "d2", S("rob1", 42.60), {"z": 1.45, "cx": .36, "cy": .42}),
    (46.40, 49.00, "v", "d2", 142.3, {}),
    (49.00, 53.20, "v", "d2", S("rob2", 49.00), {"z": 1.18, "cy": .52}),
    # DIA 3 · HOTEL MASTER
    (53.20, 59.92, "v", "canva", S("hotel", 53.20), {"xf": .35}),
    (59.92, 61.10, "h", "m1", 3.0, {"cx": .5}),
    (61.10, 62.30, "h", "m3", 0.5, {"cx": .45}),
    (62.30, 68.75, "h", "m2", S("vit1", 62.30), {"cx": .5}),
    (68.75, 70.10, "h", "m4", 6.0, {"cx": .55}),
    (70.10, 71.40, "h", "m6", 3.0, {"cx": .5}),
    (71.40, 73.60, "h", "m2", S("vit2", 71.40), {"cx": .5}),
    (73.60, 76.20, "v", "canva", 23.0, {}),
    (76.20, 79.25, "h", "m5", 1.2, {"cx": .5}),
    (79.25, DUR, "card", "fim", 0, {"xf": .6}),
]
# textos na tela: (nome, início, duração)
TEXTOS = [("f1", 0.10, 1.85), ("f2", 2.00, 1.85), ("f3", 3.90, 2.55), ("titulo", 6.85, 2.45),
          ("dia1", 9.55, 2.6), ("marisa_p", 12.45, 2.55), ("aluna", 20.60, 2.8),
          ("dia2", 27.05, 2.4), ("entrevista", 29.90, 4.6),
          ("dia3", 53.40, 2.6), ("vitoria", 62.55, 3.0)]
SECOES = {"titulo": 6.60, "dia1": 9.40, "dia2": 26.90, "dia3": 53.20, "certificados": 68.75, "fim": 79.25}
