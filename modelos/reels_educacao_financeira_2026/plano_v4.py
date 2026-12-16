"""Plano da versão 4 (pedido da equipe): cerca de 1 minuto. Professor rapidinho na abertura ->
Jefferson fala TUDO (só sem o "enfim" tropeçado) -> fotos e cenas da aula -> professor fala a frase inteira
-> fotos e cenas da aula -> final triunfal com o convite completo do professor. Fusões suaves em todos os cortes.
Tudo do vídeo exportado do Canva (qualidade original). Fonte "C<tempo>" = trecho/quadro direto do export do Canva."""
DUR = 66.15
# falas: (fonte, início, fim, instante no Reels) — frases inteiras, cortadas só em pausas (energia do áudio conferida)
FALAS = [("v15", 46.78, 49.12, 0.00),   # prof.: "É uma mudança de mente, é uma metanoia."
         ("v13", 1.08, 11.20, 3.92),    # Jefferson: "meu nome é Jefferson Zavascki ... esse curso aqui no Instituto BZN."
         ("v13", 11.52, 18.06, 14.36),  # "Esse curso é muito bom para o dia a dia, sendo autônomo ou trabalhando de carteira assinada,"
         ("v13", 18.84, 27.30, 21.18),  # "com um professor muito determinado, focado em ajudar a todos que participaram desse curso também."
         ("v13", 27.54, 28.95, 29.88),  # "Conto com vocês. Obrigado."
         ("v15", 9.52, 22.36, 37.40),   # prof.: "E para mim é uma bênção, cada turma que eu ministro a aula ... numa situação difícil."
         ("v15", 54.66, 60.70, 56.55)]  # prof.: "É uma bênção estar aqui e venham conhecer o Instituto BZN e participar dos nossos cursos."
def sinc(i, t):
    s, a, b, T = FALAS[i]; return a + (t - T)
TOM = [(0.00, 2.32, "v", "v15", sinc(0, 0.00)),          # abertura: professor rapidinho
       (2.32, 3.92, "v", "v03", 0.5),                     # título
       (3.92, 6.75, "v", "v13", sinc(1, 3.92)),           # Jefferson no painel
       (6.75, 9.75, "v", "v02", 0.3),                     # Jefferson na aula (nome aqui, fora do corpo)
       (9.75, 14.20, "v", "v13", sinc(1, 9.75)),
       (14.20, 16.10, "f", "C175.0", .5),                 # "muito bom para o dia a dia": aluna de azul
       (16.10, 18.00, "f", "C185.0", .5),                 # duas alunas
       (18.00, 21.00, "v", "v13", sinc(2, 18.00)),
       (21.00, 23.40, "v", "v10", 0.3),                   # "com um professor muito determinado": professor (nome aqui)
       (23.40, 25.40, "v", "v04", 1.5),                   # "focado em ajudar a todos"
       (25.40, 27.30, "f", "C180.0", .5),                 # "que participaram desse curso": aluno e professor
       (27.30, 31.50, "v", "v13", sinc(3, 27.30)),        # "Conto com vocês. Obrigado."
       # --- fotos e cenas da aula entre um depoimento e outro
       (31.50, 33.40, "v", "C", 62.0),                    # professor explicando a planilha
       (33.40, 35.30, "f", "C170.0", .5),                 # aluna de vermelho
       (35.30, 37.20, "v", "v09", 3.5),
       # --- professor, frase inteira
       (37.20, 40.00, "v", "v15", sinc(5, 37.20)),
       (40.00, 42.30, "v", "C", 156.0),                   # professor no quadro
       (42.30, 45.00, "v", "v15", sinc(5, 42.30)),
       (45.00, 47.00, "f", "C190.0", .5),                 # aluna escrevendo
       (47.00, 50.45, "v", "v15", sinc(5, 47.00)),
       # --- mais cenas da aula
       (50.45, 52.35, "v", "v06", 7.6),
       (52.35, 54.25, "v", "v12", 0.6),
       (54.25, 56.15, "v", "v05", 3.6),
       (56.15, 63.15, "g", "f07", 0),                     # FINAL TRIUNFAL: "TURMA CONCLUÍDA!", confete + convite do professor
       (63.15, DUR, "fim", "", 0)]
XF = {t0: (0.6 if t0 >= 56.1 else 0.4) for t0, _, _, _, _ in TOM if t0 > 0}
DEST = [("titulo", 2.42, 1.40), ("jeff", 6.95, 2.40), ("alvaro", 21.15, 1.90)]   # textos do final são animados no montar
LEG_GRUPO = 56.15   # a partir daqui a legenda desce para baixo da foto da turma
