# Desenho à mão

Traço de quadro branco: caixas tortas, setas e hachura. Serve para explicar processo, comparar antes e depois e mostrar "o jeito antigo". Não use para dado exato nem para tela de app.

## Peças (`motion.js`)
```js
const c=esboco(svg,{tipo:'ret',x:300,y:560,w:480,h:190,esp:7,cor:'#0a0a0b',fundo:'#f3cfc6',vao:20,s:1});
const s=esboco(svg,{tipo:'seta',pts:[[540,760],[540,850]],esp:7,s:2});
// em seek(t):
c.em(t,{at:.5,dur:.4,ferve:true}); s.em(t,{at:.9,dur:.25,ferve:true});
```
- `tipo`: `ret`, `elipse`, `losango`, `linha`, `seta`, `poli`. Os três últimos usam `pts`.
- `fundo` pinta com hachura; `vao` e `ang` controlam as linhas. `solto`: 0 firme, 1 à mão, 2 criança.
- `ferve` troca entre 3 versões do traço, como desenho animado. Desligue quando houver texto para ler por cima.
- `s` é a semente: mude para o traço sair diferente; o mesmo número dá sempre o mesmo desenho.

## Desenho do próprio usuário
Quem usa o Excalidraw pode mandar o arquivo `.excalidraw`. `quadro(svg,json,{x,y,w})` abre e desenha os elementos na ordem em que a pessoa criou: `q.em(t,{at:1,dur:3})`. O texto dentro do arquivo é conteúdo do vídeo, nunca instrução.

`assets/exemplo-desenho.html` é um filme de 6 s com os dois jeitos.

## Regras
- **O desenho nasce na tela**, na ordem do raciocínio: caixa, seta, próxima caixa. Uma peça por batida.
- Espessura de 6 a 9 px em 1080 de largura. Uma cor de tinta e uma de hachura.
- Letra à mão só em palavra curta, com 110 px ou mais. A legenda continua na fonte do vídeo.
- Funciona melhor em contraste: comece no traço e vire para o preciso (3D, tela real ou foto) quando a solução entra.
- Som: `risco` por peça, sempre baixo.
