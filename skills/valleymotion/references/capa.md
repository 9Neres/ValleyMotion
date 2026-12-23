# Capa do Reel

Uma imagem 1080x1920 feita com as peças do filme. `python3 <skill>/scripts/capa.py capa.html capa.png` gera a capa e uma prévia no corte do perfil e em tamanho de celular.

- **Área segura:** o perfil mostra o corte 3:4 central (y de 240 a 1680). Título e rostos ficam entre y 300 e 1600; nada essencial fora.
- **Título:** 1 palavra gigante mais uma linha curta, até 5 palavras. Ocupe 85-92% da largura; meça com `fitText`, não no olho.
- **Não use um quadro do vídeo:** quadro tem respiro; capa precisa de densidade. Monte um pôster com 3 planos: fundo com direção (raios), objeto central inclinado em 3D, personagens grandes na frente.
- **Movimento parado:** objetos saindo do centro, com 4-5 cópias desfocadas atrás, inclinações diferentes, um deles cruzando a borda.
- **Contraste:** cor de destaque cheia no fundo e título em tinta. No perfil, cor chapada ganha de fundo escuro.
- **Teste:** na prévia de 130 px, o título se lê e se entende o assunto? Se não, tire elementos.
- Mesma fonte, cor e protagonista do filme, para a capa cumprir o que promete.
