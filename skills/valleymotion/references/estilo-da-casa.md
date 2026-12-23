# Estilo da casa (padrão obrigatório)

Todo filme desta skill segue este arquivo. Só mude o que o usuário pedir ou o que a marca do vídeo exigir (cor, fonte, logo). Corte, movimento, filtro, legenda e som continuam os daqui.

## Ritmo por tipo de vídeo
| Tipo | Formato | Som | Cortes |
|---|---|---|---|
| História, bastidor, produto (60-90 s) | 9:16 | voz + trilha de cinema, ou bumbo macio perto de 126 BPM | um plano a cada 1,2 s em média; montagem a cada 0,23-0,25 s |
| Tutorial na tela (até 75 s) | 9:16 | voz; trilha mínima ou nenhuma; sopro na virada de capítulo | poucos: a tela se move em vez de cortar |
| Tutorial na mesa de papel (até 60 s) | 9:16 | voz + bumbo macio, perto de 97 BPM | menos de 10; a câmera passeia pela mesa |
| Lançamento de recurso (45 s) | 9:16 | sem voz, batida forte | um a cada 2 s, na batida |
| Ensaio (40 s) | 16:9 | voz + trilha escura | um a cada 1,7 s |
| Mascote (15 s) | 16:9 | sem voz, perto de 111 BPM | nenhum: tudo é transformação |
| Vlog curto (10 s) | 9:16 | só música, perto de 122 BPM | um por batida |

Fala: 3,1 a 3,6 palavras por segundo no vertical, 2,5 no ensaio. Quase nenhuma pausa, exceto as planejadas.

## 1. Três mundos, um por trecho
| Mundo | Quando | Como |
|---|---|---|
| **Filme** | pessoa, lugar, emoção, bastidor | foto ou vídeo real em tela cheia, `look()`, câmera na mão, legenda branca no centro |
| **Preto** | dado, produto, ideia abstrata, virada | fundo #060607 e **um** elemento: número, objeto 3D, logo, pontos de luz |
| **Papel** | explicar, listar, ensinar, contar passo a passo | `.papel` claro com grade, foto como cartão, rabisco preto e **um** acento laranja, letra de mão em 1 ou 2 palavras |

Não misture dois mundos no mesmo quadro. A troca de mundo **é** a virada do roteiro. Numa marca, "papel" pode virar a cor de fundo dela.

## 2. 2D, 3D, foto ou app: decida frase a frase
| A frase fala de | Use |
|---|---|
| lugar, pessoa, situação do dia a dia | foto real (`references/fotos-reais.md`) |
| app, site, marca | logo ou tela real, celular em contorno fino (`references/apps-reais.md`) |
| número | contagem no preto, com fonte se for dado externo |
| processo, passos, relação entre coisas | papel + rabisco + câmera (2D) |
| ideia simples, frase de efeito | só a palavra, ou uma linha. **O mais simples ganha** |
| objeto que é o assunto, com material, giro ou peças | 3D, preto sobre preto, contraluz |

**Teto de 3D: 1 objeto e até 25% do tempo.** Se a cena funciona com um traço, é traço. 3D em cenas seguidas perde valor.

## 3. Legenda
- **1 a 3 palavras por vez**, trocando com a voz: `grupos(W)` + `legenda(el,t,G,{modo,y})`. Artigo e preposição andam com a palavra seguinte ("uma startup", "e mais de").
- Grotesca neutra (Inter), peso 500, espaçamento -3,5%, **minúsculas, sem ponto, sem contorno, sem caixa colorida, sem palavra em outra cor**.
- Sempre no **mesmo lugar**: centro da tela no filme (y 960, 72 px); terço de baixo no papel (y 1440, 54 px); pastilha branca só sobre interface.
- Entra em 0,1 s, desfocada para nítida. Sai seca.
- Some quando a palavra já está na tela como título ou número.
- Palavra-chave do vídeo inteiro pode crescer 1,3 a 1,6x, uma ou duas vezes.

## 4. Filtro
Tudo passa por **um** `look()` por trecho: `noite` (padrão: escuro, pouca cor, sombra azul-petróleo, margem desfocada), `industria` (quase preto e branco), `quente` (memória, fim de tarde), `produto`, `limpo` (fundo claro).
- A foto fica **mais escura que o normal**: a legenda branca se lê sem caixa.
- Margens desfocadas e centro nítido, grão fino, vinheta.
- Foto nunca parada: `mao(t)` mais aproximação de 3 a 7% por plano.

## 5. Corte
Vídeo filmado segue `references/edicao.md`. Sem fala, o corte cai na batida ou no auge do gesto.
- O corte cai **no começo da palavra** que nomeia a imagem.
- Falando: 1 a 2 s por plano. Lista ou exemplo: um plano por palavra.
- **Montagem sem voz:** 8 a 12 planos de 0,23 a 0,30 s, alternando foto e macro do objeto, na alta da música. Uma por filme.
- Passagens: corte seco (a maioria), preto de 0,2 a 0,5 s antes de revelação, riscas (`smear`) para lugar, câmera andando na mesa, objeto que encolhe até virar o ícone seguinte.
- Evite: girar, cubo, zoom elástico em texto, transição de modelo pronto.

## 6. Papel: a mesa
Um mundo maior que a tela. Os elementos ficam onde nasceram e a **câmera** anda (`camera(el,t,ks)`), com desfoque no caminho. Linha e seta ligam um passo ao outro. Perto do fim, afastar e mostrar a mesa inteira resume a história.
Rabisco (`rab.linha`, `circulo`, `seta` + `draw`): preto para desenhar, laranja para sublinhar ou circular **uma** coisa por tela.

## 7. Estrutura
Gancho em 2 s (rosto, lugar ou frase estranha) → corte para preto com a resposta curta → contexto rápido em mural de fotos (`mural`) → problema → virada → prova → **montagem sem voz** → frase final → logo parado, som sumindo.

## 8. Som
Apoio da edição, nunca o assunto. Ver `references/som.md`: voz constante quando houver, trilha baixa, música cresce só onde a voz para, queda grave na virada, efeito curto e discreto em cada gesto.

## Fluxo de trabalho
1. Pasta do projeto com `vídeos brutos`, `referências` e `exportação`.
2. Se o usuário tem um estilo próprio, peça 3 a 5 vídeos de que ele gosta, meça cada um (`references/principios.md`) e anote as diferenças para este guia.
3. Mostre o **storyboard antes do render final**: é a folha de stills.
4. O usuário pede mudanças; só então sai o vídeo.

## Conferência
- [ ] Desligue o som: dá para entender? Feche os olhos: dá para entender?
- [ ] Um elemento por quadro no preto; um acento por tela no papel
- [ ] Nenhuma foto parada, clara demais ou sem filtro
- [ ] 3D dentro do teto; existe pelo menos um momento minimalista
- [ ] Toda coisa concreta citada apareceu
