"""Falas da Marisa Pinheiro (governanta da Rede Master), transcritas do vídeo de 16/12/2026.
Texto exatamente como ela falou; o final ("tá bom?") é a última fala usada — o que vem depois não ficou claro no áudio."""
FRASES = [
    (0.00, 1.30, "Oi, pessoal, tudo bem?"),
    (1.40, 3.00, "Estamos aqui no Instituto BZN,"),
    (3.05, 4.30, "na Zona Norte de Porto Alegre,"),
    (4.35, 6.00, "abrindo esse espaço para nós aqui da Rede Master."),
    (6.80, 7.50, "Muito bom!"),
    (7.55, 10.60, "Fizemos primeiro um dia de curso de camareira."),
    (11.00, 13.50, "Conseguimos abranger o assunto da hotelaria,"),
    (13.55, 15.95, "da hospedagem, da importância do hóspede."),
    (16.15, 18.00, "E muitas pessoas aqui motivadas."),
    (18.05, 21.00, "Eu espero que fiquem, espero que ampliem."),
    (21.20, 22.40, "O curso continua:"),
    (22.45, 24.60, "temos amanhã ainda aqui no mesmo local."),
    (24.65, 28.20, "Muitas pessoas conhecendo o trabalho,"),
    (28.25, 29.70, "tirando dúvidas conosco na hora."),
    (29.75, 31.00, "Eu sou a Marisa,"),
    (31.05, 33.60, "sou governanta da Rede Master, do Cidade Baixa,"),
    (33.75, 36.10, "e estamos aqui para ajudar a proporcionar"),
    (36.15, 38.20, "um novo recomeço para todo mundo, tá bom?"),
]
FIM_FALA = 38.35
NOME, CARGO, RODAPE = "Marisa Pinheiro", "Governanta · Rede Master", "Curso de Camareiras · Instituto BZN"
PALAVRAS, PREFIXO = "palavras.json", "depoimento-marisa"
CROP_Y = 190                      # recorte da versão editorial (cabeça aos joelhos)
TAG = dict(left=640, top=560, seta="esq", ini=1.2)   # nome ao lado dela, sem cobrir o corpo
