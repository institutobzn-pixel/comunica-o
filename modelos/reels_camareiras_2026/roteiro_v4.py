"""Roteiro do Reels v6 (= v5 com tudo branco, nomes maiores entrando e saindo devagar e o 1º dia em 1080p do Canva).
Mesma linha do tempo da v5, para a música que a equipe colocou continuar encaixando.

Roteiro original da v5 'Curso de Camareiras' — ajustes pedidos pela equipe:
- "CURSO DE CAMAREIRAS" bem grande no início;
- Roberto Snel (Rede Master) entra ANTES das alunas e com mais tempo de fala, com imagens do curso por cima da voz;
- as duas alunas (Marisa e Juliana) mais curtas;
- 3º dia: só a frase "estamos aqui hoje no terceiro dia... hoje é no Hotel Master" e depois só imagens.
Sem música, sem efeitos. Mesmo formato de blocos do roteiro_v2."""
G = 0.25
BRANCO = True
ARQS = {"n1": "src/n1_hd.mp4"}   # export do Canva 1080p do 1º dia (mesmo tempo do arquivo do WhatsApp)
TITULO = ("titulo2", 0.15, 3.5)
BLOCOS = [
    # ABERTURA: título grande + três frases
    ("B", "n2a", 0.5, 3.8, {}), ("B", "n1", 1.0, 1.9, {}), ("B", "canva", 22.5, 1.9, {}), ("B", "m6", 7.0, 2.6, {}),
    # ROBERTO SNEL · REDE MASTER (entrevista do 2º dia)
    ("B", "n2a", 66.5, 1.8, {}),
    ("F", "n2c", 4.05, 10.25, [], [("tag_roberto", 180, 300, 0.3, 5.6), ("tag_diretora", 815, 640, 0.3, 5.6)]),
    ("F", "n2c", 27.05, 73.30, [(6.5, 2.8, "n2a", 150.0), (15.5, 3.0, "n1", 79.0), (18.5, 3.0, "n2a", 4.5),
                                (24.5, 2.8, "n1", 84.0), (34.5, 2.8, "n2b", 53.0), (41.5, 2.6, "n2a", 9.0)], []),
    ("F", "n2c", 117.85, 123.80, [(0.0, 2.6, "n2a", 12.5)], []),
    # DIA 1 · 16/12
    ("SEC", "dia1"),
    ("B", "n1", 21.5, 1.8, {}), ("B", "n1", 129.0, 1.8, {}),
    ("F", "n1", 193.15, 207.85, [(6.2, 2.6, "n1", 90.0)], [("tag_marisa_p", 20, 300, 0.3, 4.2)]),
    ("F", "n1", 150.40, 157.95, [], [("tag_aluna", 190, 640, 0.3, 4.2)]),
    # DIA 2 · 17/12
    ("SEC", "dia2"),
    ("B", "n2a", 85.5, 1.8, {}), ("B", "n2a", 24.0, 1.8, {}),
    ("F", "n2a", 164.25, 172.55, [], [("tag_juliana", 80, 370, 0.3, 4.2)]),
    # DIA 3 · 18/12 · HOTEL MASTER
    ("SEC", "dia3"),
    ("F", "canva", 2.00, 8.62, [], []),
    ("B", "m1", 3.0, 2.4, {}), ("B", "m3", 0.3, 2.2, {}),
    ("F", "m2", 10.45, 18.30, [], [("tag_vitoria", 50, 730, 0.3, 4.2)]),
    ("B", "m4", 0.5, 2.2, {}), ("B", "m6", 2.0, 2.6, {}),
    ("F", "m2", 42.05, 49.90, [(2.3, 2.8, "canva", 24.5)], []),
    ("B", "m5", 1.2, 3.03, {}),
    ("B", "foto", 0, 4.2, {}),
    ("B", "fim", 0, 5.0, {}),
]
FRASES = [("f1", 4.20, 1.75), ("f2", 6.05, 1.75), ("f3", 7.90, 2.35)]
