# Mundos em 3D

Para uma cena com lugar, luz e câmera. Objeto isolado continua em `blender.md`.

## Qual caminho
| Situação | Use |
|---|---|
| Papel, maquete simples, sem Blender | `mundo3d.js` + `tres.py` (three.js, roda sem placa de vídeo) |
| Plástico, tijolo, vidro, luz realista | Blender, se estiver instalado (`blender.md`) |
| Blender só no computador do usuário | entregue a cena e o comando pronto; não ocupe a tela dele |

`tres.py` precisa de `npm i three` na pasta do filme. Copie `mundo3d.js` para lá.
```bash
python3 <skill>/scripts/tres.py cena3d.html r/mundo --so .5,2,4      # confira antes
python3 <skill>/scripts/tres.py cena3d.html r/mundo --dur 7 --borrao 3.3-4.1
```
No filme: `const m=clip('r/mundo')` e `m.at(t-inicio)`. O que `quadro(t)` devolver vira `r/mundo/marcas.js`: posição e tamanho na tela, para um elemento 2D pousar em cima do 3D sem salto. `assets/cena-papel.html` é o ponto de partida.

## Antes de modelar, decida
1. **Lugar e hora**, em uma frase ("vale de papel no fim da tarde").
2. **O quadro principal**: onde a câmera para e o que se vê perto, no meio e longe.
3. **Uma luz.** Um sol só, com altura e cor; o resto é preenchimento. Presets em `LUZ`: `hora-dourada`, `manha`, `nublado`, `noite`, `estudio`.
4. **De 4 a 6 cores**, com a cor da marca no objeto que conta a história.

## Papel
- Folha fosca, com espessura e quina mais escura. `recorte([{d,cor}])` transforma caminho SVG em cartolina.
- Peça de papel **se levanta pela dobra** (`empe`), passa do ponto e assenta. Não cresce, não aparece por transparência.
- Árvore é carta cruzada (`arvore`), casa é caixa que se fecha (`casa`), montanha é camada (`serra`).
- Comece com a câmera a pino, sobre a folha, e desça até o horizonte enquanto tudo sobe.

## Tijolos de montar
Quando pedirem "estilo Lego" ou algo de blocos. Bom para listar passos: cada um vira um objeto montado numa mesa, e a câmera viaja de um ao outro.

**Com Blender**, use `scripts/tijolos.py`; a cena fica curta. Copie `assets/cena-tijolos.py` e troque os objetos:
```python
from tijolos import INTERROGACAO, Mesa
def build(k, var):
    global M; M = Mesa(k, estacoes=4)
    M.desenho(0, INTERROGACAO, at=.2)                  # figura em pé, desenhada em texto
    M.seta(0, at=1.2)                                  # aponta para a próxima estação
    M.pilha(1, [(4, 5, '#3f8f45', 0, .5, 0, .1)], at=1.6)   # objeto livre, tijolo por tijolo
    M.onda(2, at=3, voz=VOZ, ini=12.4)                 # segue a fala que começa em 12,4 s
    M.mosaico(3, imagem='logo.png', at=4.4)            # imagem vira painel de pinos
    M.camera([(0, 0), (1.3, 1), (2.8, 2), (4.2, 3)])   # (instante, estação)
def seek(t, k, var): return M.em(t)
```
`M.fotos(est, arquivos, at)` põe até 4 fotos em molduras; `M.foco(at)` traz a última até encher a tela. `M.encaixa(malha, (x,y,z), at)` solta qualquer peça sua.
```bash
python3 <skill>/scripts/blender3d.py cena.py r/mesa --still .5,2,4 --size 324x576 --samples 8    # aprove antes
python3 <skill>/scripts/blender3d.py cena.py r/mesa --jpg --fps 15 --size 1080x1920 --samples 32 --gpu
```
No filme: `clip('r/mesa')` e `m.at(t-inicio)`. As marcas de `M.foco` (x, y, largura, altura da foto) ficam em `r/mesa/marcas.js` e servem para o corte seguinte começar no mesmo lugar.

**Sem Blender**, `mundo3d.js` tem `tijolo`, `bloco`, `mesa`, `foto` e `contato`, e `estudio(M)` liga `M.foto({n:6,foco,abertura})`, com sombra macia e desfoque de lente. O resultado é mais simples; diga isso ao usuário.

**Só o usuário tem Blender:** grave a cena com `--blend mesa.blend` onde houver Blender ou mande `cena.py`, `tijolos.py` e `blender3d.py`, com o comando pronto. Full HD em CPU leva mais de um minuto por quadro: com placa de vídeo é outra história. `--continua` retoma de onde parou.

Regras do visual:
- **Tudo é tijolo**, inclusive a mesa e a parede. Um chão liso denuncia o truque.
- **Um objeto por ideia da fala**, encaixando na palavra. Nada de boneco, a não ser que peçam.
- O tijolo cai girando, encaixa seco e dá um tranco curto. A câmera viaja em 0,45 s e para.
- Sol baixo por trás, luz quente na frente, fundo bem desfocado.
- 15 fps dá cara de stop motion. Som: `click` por encaixe, baixo e com tom variando.
- Legenda sobre a borda escura da mesa, na parte de baixo.
- Formas próprias: não copie logo, boneco ou conjunto de marca, e não escreva o nome da marca no vídeo.

## Defeitos comuns
- Objeto flutuando: falta sombra de contato (`contato`) ou apoio.
- Tudo em foco: parece jogo, não filme.
- Viagem rápida com imagem dupla: use `--borrao` no `tres.py`, não o `FILM.borrao` por cima de uma sequência pronta.
- Quadro branco ou preto no começo: a câmera nasceu dentro de uma peça.
