# Reels Educação Financeira 2026: onde paramos

**Atualização:** a versão HD foi feita com o vídeo exportado do Canva (1080x1920, original).
- Arquivo: `saidas/reels-educacao-financeira-2026/reels-educacao-financeira-2026-HD.mp4`.
- Como foi feita: `casar_canva.py` acha cada cena dentro do export do Canva (grava `offsets_canva.json`).
  Depois `montar_v2.py <pasta> <saida> <canva.mp4>` e corte do início com `-ss 3.2`.
- Vídeo e voz vêm do Canva, sem IA e sem filtro, com cores em BT.709.


## Versão aprovada
- Arquivo: `saidas/reels-educacao-financeira-2026/reels-educacao-financeira-2026-v2.mp4` (59 s, 1080x1920, sem música e sem capa).
- Para gerar de novo: `montar_v2.py` (plano em `plano_v2.py`). Depois, cortar o início com `-ss 3.2` para abrir direto no professor.
- Já aprovado pela equipe:
  - abre direto no professor Álvaro ("É uma mudança de mente, é uma metanoia...");
  - o nome do Álvaro aparece só na cena da sala de aula;
  - o nome do Jefferson aparece só na cena dele sentado em aula, nunca em cima do corpo;
  - legendas brancas com palavras-chave em azul-claro;
  - final com a foto da turma e a logo animada.

## Problema de qualidade
- Todo o material recebido até agora passou pelo WhatsApp:
  - vídeos em 848x480;
  - fotos com cerca de 100 KB.
- A equipe tem os originais no Canva do Instituto. Projeto: https://canva.link/ye6l8a4lvl26v01 (design DAHd2Ir-DlY).
- A conta do Canva ligada à sessão anterior era outra conta. Com ela, dava para ver o projeto, mas não para baixar nem editar.

## Próximo passo (com o Canva do Instituto conectado)
1. Exportar o design DAHd2Ir-DlY em MP4 1080p (ou os vídeos originais que estão nele).
2. Refazer o Reels com o mesmo roteiro, cortes, legendas e nomes da versão aprovada, usando o material original.
3. Não aplicar filtro nem melhoria por IA. Só montar em 1080x1920, com as cores em BT.709.
4. Entrega:
   - commit e push;
   - upload no Canva;
   - enviar o arquivo na conversa;
   - avisar: "Canva → Uploads → 3 pontinhos → Baixar".
