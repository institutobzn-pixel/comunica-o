"""Plano da versão 3 (pedido da equipe): professor rapidinho na abertura -> depoimento do aluno (metade)
-> depoimento do professor (metade) -> muitas fotos e cenas da aula -> foto da turma + convite -> final.
Tudo do vídeo exportado do Canva (qualidade original). Fonte "C<tempo>" = trecho/quadro direto do export do Canva."""
DUR = 44.5
# falas: (fonte, início, fim, instante no Reels) — frases reais, cortadas em pausas (conferido pela energia do áudio)
FALAS = [("v15", 46.78, 49.12, 0.00),   # prof.: "É uma mudança de mente, é uma metanoia."
         ("v13", 1.08, 10.90, 3.92),    # Jefferson: nome, fez o curso e aconselha a fazer no Instituto BZN
         ("v13", 11.52, 14.50, 13.94),  # "Esse curso é muito bom para o dia a dia,"
         ("v15", 13.65, 22.10, 17.20),  # prof.: "tem o interesse dos alunos... situação difícil."
         ("v15", 56.57, 60.70, 37.40)]  # prof.: "venham conhecer o Instituto BZN e participar dos nossos cursos."
def sinc(i, t):
    s, a, b, T = FALAS[i]; return a + (t - T)
TOM = [(0.00, 2.32, "v", "v15", sinc(0, 0.00)),          # abertura: professor rapidinho
       (2.32, 3.92, "v", "v03", 0.5),                     # título
       (3.92, 6.75, "v", "v13", sinc(1, 3.92)),           # Jefferson no painel
       (6.75, 9.75, "v", "v02", 0.3),                     # Jefferson na aula (nome aqui, fora do corpo)
       (9.75, 13.74, "v", "v13", sinc(1, 9.75)),
       (13.74, 15.30, "f", "C175.0", .5),                 # foto: aluna de azul no notebook
       (15.30, 16.90, "f", "C185.0", .5),                 # foto: duas alunas
       (16.90, 19.60, "v", "v15", sinc(3, 16.90)),        # professor no painel
       (19.60, 21.80, "v", "v10", 0.3),                   # professor na sala (nome aqui, acima da cabeça)
       (21.80, 23.60, "v", "v04", 1.5),
       (23.60, 25.85, "v", "v15", sinc(3, 23.60)),
       # --- muitas fotos e cenas da aula (a equipe põe a música)
       (25.85, 26.95, "v", "C", 62.0),                    # professor explicando a planilha (vídeo novo)
       (26.95, 27.95, "f", "C170.0", .5),                 # foto: aluna de vermelho
       (27.95, 29.05, "v", "v09", 4.0),
       (29.05, 30.05, "f", "C190.0", .5),                 # foto: aluna escrevendo
       (30.05, 31.05, "v", "v06", 8.0),
       (31.05, 32.05, "f", "C180.0", .5),                 # foto: aluno de vermelho e professor
       (32.05, 33.05, "v", "v12", 1.0),
       (33.05, 34.15, "v", "C", 156.0),                   # professor no quadro (vídeo novo)
       (34.15, 35.15, "v", "v08", 2.0),
       (35.15, 36.10, "v", "v11", 0.5),
       (36.10, 37.00, "v", "v05", 4.0),
       (37.00, 41.50, "g", "f07", 0),                     # FINAL TRIUNFAL: clarão, "TURMA CONCLUÍDA!", confete + convite do professor
       (41.50, DUR, "fim", "", 0)]
XF = {41.50: 0.5}   # 37.00 entra com clarão (final triunfal), sem fusão
DEST = [("titulo", 2.42, 1.40), ("jeff", 6.95, 2.65), ("alvaro", 19.75, 1.90)]   # textos do final triunfal são animados no montar_v3.py
LEG_GRUPO = 37.0   # a partir daqui a legenda desce para baixo da foto da turma
