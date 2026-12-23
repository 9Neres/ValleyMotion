# Montagem rápida de fotos

Leia quando o usuário **der fotos** e pedir algo com energia: retrospectiva, evento, equipe, produto, trajetória.

## Números que funcionam (10 a 13 s)
- Abertura: 5 fotos do mesmo símbolo em 0,6 s (uma a cada 3-5 quadros), depois a primeira pausa.
- Planos seguintes: 0,3 a 1,1 s. O mais longo vem **antes** do trecho mais rápido.
- Volume baixo nos 3 s iniciais, salto de cerca de 6 dB e constante até o fim. O salto do som coincide com a divisão da tela.
- Últimos 2 s em preto, só com a cauda do som.

## Técnicas
1. **Encaixe pelo ponto focal.** O símbolo fica no mesmo lugar e quase no mesmo tamanho em fotos totalmente diferentes; depois, um objeto recortado em forma de rosto dá lugar a um rosto na mesma posição. É isso que permite 5 fotos em 0,6 s sem confundir. Ferramenta: `photo()` com o mesmo `x,y,w`.
2. **Rima de forma.** Antes de ordenar, procure silhuetas parecidas entre as fotos (roda/relógio, prédio/gráfico, mão/folha). Uma boa rima vale mais que dez efeitos.
3. **Borrão com direção.** A foto estica na vertical ou na horizontal até virar riscas, troca, e a nova se forma das riscas: 0,2-0,25 s. A direção segue a composição: figura em pé, vertical; andando ou paisagem, horizontal.
4. **Tela dividida com relógios diferentes.** Dois painéis trocam em momentos alternados (um a cada ~0,2 s). O olho pula de lado: energia sem mais cortes de tela cheia.
5. **Foto que vira dado.** O recorte de uma pessoa ou produto ganha um gráfico que nasce ao lado e a câmera abre para revelá-lo. Faça só com dado real do usuário.
6. **Foto nunca parada.** Aproximação de 2-5% por plano; em recorte, o fundo anda mais devagar que a frente.
7. **Um tratamento para todas.** Contraste alto, cor contida, grão. Sem isso, parece pasta de imagens; com isso, parece filme.
8. **Final em colagem limpa.** Fundo claro, um recorte, um elemento gráfico; então a imagem rasga em linhas e corta para preto.

## Receita
```js
const F=load({a:'fotos/a.jpg',b:'fotos/b.jpg'}); FILM.ready=F.ready;
// anote uma vez por foto: onde está o rosto ou objeto (fração da foto) e que largura ele ocupa
const foco={a:{fx:.42,fy:.35,fw:.2},b:{fx:.61,fy:.30,fw:.12}};
// no seek:
const s=swap(t,2,.24), q=s.next?'b':'a';
photo(cv,F[q],{...foco[q],x:.5,y:.42,w:.22,push:.04*t});
smear(cv,s.k,'y');
if(t>9.6)shred(cv,P(t,9.6,.35,E.inCubic));
grade(cv,t,{sat:.8,tint:'#1c2a3a'});
```
Abra cada foto para medir o foco; não chute. Foto vertical ou com o assunto na borda pode ficar maior que o pedido, porque `photo` nunca deixa borda vazia: escolha outra ou use `cover:false` sobre um fundo. Tela dividida: dois canvas de 960x1080, cada um com seu `swap`.

**Som:** abertura com `shutter` ou `tick` por foto, `pitch` subindo · `smear` = `whoosh` com `dur:.3` · painel = `swish` com `pan` no lado dele · rasgo = `glitch` + `downer` · preto final com a cauda de um `boom`, sem imagem nova.

## Ritmo que funciona em 10-13 s
rajada (0,6 s) → pausa com a rima de forma (1,2 s) → pausa maior (1 s) → **salto de energia** com tela dividida (1 s) → planos de 0,4-0,7 s → um plano estranho ou engraçado → colagem final → preto.

## Direitos
Fotos do usuário ou com licença. Pessoa real só com autorização, e sem montagem que a mostre fazendo o que não fez. Marca de terceiros só se o usuário puder usar.
