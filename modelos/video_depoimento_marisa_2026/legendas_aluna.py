"""Depoimento da aluna Marisa (Curso de Camareiras), gravado em 16/12/2026. Texto como ela falou
(só tirei a repetição "se me deram" → "me deram"). O sobrenome não foi informado, então vai só "Marisa"."""
FRASES = [
    (0.00, 0.85, "Eu sou a Marisa,"),
    (0.90, 3.90, "eu estou participando do curso de camareira."),
    (4.30, 7.00, "Para mim, é uma nova experiência."),
    (7.20, 8.10, "Eu sempre quis,"),
    (8.15, 9.85, "sempre tive curiosidade de saber"),
    (9.88, 10.95, "como é trabalhar em um hotel."),
    (11.05, 13.45, "Aí, quando surgiu essa oportunidade de fazer o curso,"),
    (13.55, 14.50, "já me inscrevi."),
    (14.55, 15.95, "E hoje foi o primeiro dia."),
    (16.00, 17.20, "Foi muito bom!"),
    (17.25, 19.30, "As palestrantes explicaram muito bem."),
    (20.45, 22.10, "O café da manhã também estava muito bom."),
    (22.25, 24.90, "Então, eu quero aproveitar para aprender bastante,"),
    (27.20, 29.40, "para me dedicar"),
    (29.45, 31.90, "e mostrar como é o meu trabalho."),
    (32.15, 34.40, "Eu nunca trabalhei de camareira,"),
    (34.55, 35.95, "mas, quando me deram uma chance,"),
    (36.00, 36.75, "me deram a oportunidade,"),
    (36.78, 38.55, "eu quero aproveitar esse curso para aprender muito bem"),
    (38.60, 39.90, "e mostrar meu trabalho."),
]
FIM_FALA = 40.0
NOME, CARGO, RODAPE = "Marisa", "Aluna do Curso de Camareiras", "Curso de Camareiras · Instituto BZN"
PALAVRAS, PREFIXO = "palavras_aluna.json", "depoimento-aluna-marisa"
CROP_Y = 340
TAG = dict(left=50, top=600, seta="dir", ini=0.6)
