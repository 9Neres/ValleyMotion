# Editar vídeo filmado

Leia quando houver gravação de câmera, celular ou tela. O trabalho é escolher, cortar, enquadrar, tratar a cor e pôr motion por cima, no estilo da casa.

## Ordem
1. **Assistir.** `python3 <skill>/scripts/clipe.py ver bruto.mp4 folha.png --cada 2` mostra quadros com tempo e as trocas de plano. Faça isso com todo arquivo recebido e olhe as folhas.
2. **Escolher.** Monte a lista de trechos: arquivo, de, até, o que mostra, por que entra. Prefira gesto, rosto, mão no objeto e mudança de luz. Corte o começo e o fim de cada ação: o plano entra com o movimento já acontecendo.
3. **Cortar.** `clipe.py cortar bruto.mp4 v/cena1 --de 3.2 --ate 6`. Deixe 0,3 s de sobra em cada ponta.
4. **Montar** no `film.html`:
```js
const A=clip('v/cena1'),B=clip('v/cena2');
FILM={...,ready:Promise.all([A.ready,B.ready]),seek(t){wipe(cv);
  if(t<1.4)photo(cv,A.at(t),{fx:.6,push:t*.03});          // fx, fy: onde está o assunto no quadro original
  else photo(cv,B.at(t-1.4),{fx:.4,push:(t-1.4)*.05});
  look(cv,t,'noite')}};
```
5. **Conferir** a folha de stills nos cortes e só então renderizar.

## Pessoa falando para a câmera
```bash
python3 $S/voz.py limpar bruto.mp4 limpa.wav
python3 $S/voz.py cortar limpa.wav voz.wav --vel 1.1
python3 $S/clipe.py cortar bruto.mp4 v/fala --mapa voz.mapa.json --vel 1.1
```
Os dois usam os mesmos cortes, então boca e voz continuam juntas. Use a **mesma** `--vel`.
- Cada emenda dá um pulo na imagem. Cubra com uma destas: troca de enquadramento (`w` de 1 para 1,15 no corte), imagem do que está sendo dito, ou palavra grande no preto.
- Rosto volta à tela no gancho, na virada e no fim. No meio, mostre o assunto.
- Olhos no terço de cima. A legenda não cobre a boca: desça o `y` se precisar.

## Recursos
| Quero | Como |
|---|---|
| Reenquadrar horizontal em vertical | `photo` com `fx` no assunto; se ele anda, interpole `fx` com `lerp` |
| Câmera lenta | `A.at(t*.5)`; com gravação em 60 ou 120 qps, corte com `--vel .5` ou `.25` |
| Rampa de velocidade | tempo do clipe por trechos: rápido até o gesto, lento nele |
| Congelar e rabiscar em cima | `A.at(1.2)` fixo + `traco`/`rab` num SVG acima |
| Repetir um gesto na batida | o mesmo trecho de 0,2 s 2 ou 3 vezes, cada vez mais fechado |
| Gravação de tela | `clip` dentro do celular (`references/apps-reais.md`) e `camera` até o botão citado |
| Trocar de lugar | `swap` + `smear` na direção em que a câmera já andava |
| Som da gravação | `{t:2,file:'v/cena1/som.wav',gain:.4}` em `cues` |

## Cor
Primeiro iguale, depois dê o clima. Um clipe claro ao lado de um escuro: ajuste `bright` e `sat` no `look()` de cada um até parecerem do mesmo dia. Vídeo em HDR é convertido na hora do corte; confira a pele na folha. Se a pele ficar cinza ou verde, suba `sat` e baixe `tintO`.

## Limites
- Não há estabilização, recorte de fundo automático nem rastreio de rosto. Imagem muito tremida: corte mais curto ou peça outra.
- Clipe não cria nitidez: abaixo de 720 px de largura no trecho usado, mostre como cartão ou no celular, não em tela cheia.
- Trabalhe com cópias e nunca grave por cima do original.
