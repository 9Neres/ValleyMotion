# Um ícone, muitas matérias

Leia para filme conceitual de 15 a 30 s com um só símbolo, ou quando o vídeo precisar parecer grande com pouco elemento.

## Números que funcionam
- Pulso entre 116 e 120 BPM. Impacto grave junto dos 3 ou 4 cortes principais, não de todos.
- Volume em degraus até o meio (cerca de +4 dB), recuo no respiro, silêncio total nos 2 s finais.
- Nos primeiros 5 s, cortes secos em intervalos **irregulares**, de 0,25 a 1,3 s.
- **Não sai de uma tentativa.** Conte com horas de ajuste na linha do tempo; as melhores ideias aparecem durante o trabalho.

## Técnicas
1. **Um ícone, muitas matérias.** O mesmo símbolo aparece como plástico, cromo, borracha inflada, linha, pixel. O assunto não muda, então cada troca de matéria é surpresa sem confusão. É o contrário de trazer um objeto novo por cena.
2. **Letra gigante atrás do objeto.** Uma palavra por vez, sangrando a tela, objeto na frente dela. Primeiro só a luz varrendo o contorno, depois a palavra acesa, depois a **inversão** (fundo claro, letra preta) no impacto. Três estados da mesma tela valem três planos.
3. **Corte de escala.** Inteiro → macro com fundo desfocado → inteiro. O salto é de umas 5 vezes; menos que isso parece erro.
4. **Tensão entre conteúdo e forma.** O texto afirma uma coisa e a imagem prova o contrário. Ideia primeiro, efeito depois.
5. **Lista que acelera.** Frases iguais trocando só a primeira palavra, empilhando a cada 0,25 s e rolando; termina em uma linha só, que resume. A repetição cria ritmo, o vazio depois dela dá o peso.
6. **Desmontar para passar de cena.** O objeto se parte, as partes ganham moldura, orbitam, encolhem num quadrado, o quadrado vira ponto e o ponto vira o ícone da frase seguinte (tudo em cerca de 2 s).
7. **Atravessar o objeto.** A câmera entra por um furo; dentro há anéis concêntricos nas cores do filme; o miolo do último anel já é a próxima cena.
8. **Acento de 2-4 quadros.** Uma versão serigrafada e colorida do objeto pisca por cerca de 0,15 s no impacto e some. Use duas vezes no filme: vira rima.
9. **Fatias.** O objeto cromado se corta em lâminas que deslizam enquanto ele gira, depois se recompõe. O giro nunca para.
10. **Respiro com humor.** Depois do trecho mais denso, fundo branco, um personagem pequeno e uma pergunta por 2,5 s. É onde o filme fica humano.
11. **Paleta fixa.** Preto, branco e quatro acentos (laranja, ciano, limão, vermelho), sempre os mesmos, em doses pequenas até a cena que os usa em tela cheia.
12. **Assinatura com correção.** No crédito final uma palavra é apagada e trocada por outra à mão. Pequena piada editorial que faz ler duas vezes.

## Como aplicar aqui
| Técnica | Ferramenta | Som |
|---|---|---|
| luz na letra | `sweep(el,k)` | `drone` + `shimmer` com pan |
| inversão | trocar fundo e cor no mesmo quadro, `image(...,{dark:true})` para silhueta | `virada` |
| troca de matéria | `frames()` por variação, no tempo; escala 1,13→1 | um timbre por matéria: `boing` borracha, `chime` vidro, `slam` metal |
| fatias | `slices(cv,im,k,{step})` | `glitch` + `swish` alternando lados |
| serigrafia | `popart(cv,im)` por 2-4 quadros | `trailer` ou `punch` |
| túnel | `tunnel(cv,z,{core})` com z acelerando | `whoosh` longo |
| pixel | `pixelart(cv,rows,pal)` 2-4 poses | `pop` com `pitch` alternado |
| lista | linhas a cada 1/2 batida | `tick` com `pitch` subindo, depois `mute` |

Exemplo pronto: `assets/exemplo-materiais.html`.

**Cuidado:** não pisque claro e escuro várias vezes seguidas na abertura: passa do limite seguro para fotossensíveis. Uma inversão única tem o mesmo impacto.

## Método
1. Escolha o ícone e escreva 5 a 8 matérias ou estados para ele. 2. Escreva a frase que a imagem vai contradizer ou provar. 3. Monte tudo em versão crua, com som, do início ao fim. 4. Assista e refaça só o pior trecho; repita. Reserve mais tempo para o passo 4 que para os outros três.
