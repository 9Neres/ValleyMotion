# 3D com Blender (opcional)

## Regra: só se já estiver instalado
1. Rode `python3 <skill>/scripts/blender3d.py --checar` **antes do roteiro**, na máquina onde o filme será renderizado.
2. **Código 0:** pode planejar cenas em 3D.
3. **Código 3:** faça tudo em 2D (`put3`, degradês, SVG, `slices`, `popart`, `tunnel`, `pixelart`). Não instale Blender nem `bpy`, não interrompa o trabalho; diga em uma linha no fim que o filme saiu sem 3D.
4. Blender instalado não obriga a usar. Vale quando o objeto gira, reflete, tem material ou é atravessado pela câmera. Texto, interface e gráfico ficam melhores e mais rápidos em 2D.

**Onde a skill roda importa.** Num agente que roda na nuvem, o comando procura naquele ambiente, não no computador do usuário: o Blender dele não aparece. Se ele disser que tem Blender e a checagem der 3:
- com um agente no computador dele, a skill acha e usa sozinha;
- na nuvem, entregue o filme em 2D com `fallback` (ou em three.js, por `mundos-3d.md`) e ofereça `cena.py` + `blender3d.py` e o comando pronto. Ele roda, manda a pasta de PNGs em zip, e o mesmo film.html passa a usar o 3D sem mudar código.

Instalado em lugar incomum: `BLENDER=/caminho/do/blender`.

## Fluxo
`cena.py` segue a regra do filme: `build(k,var)` monta, `seek(t,k,var)` posiciona tudo em função de t. Sem keyframes, sem `random` solto.
```python
DURATION=2
def build(k,var):
    k.box('corpo',(1.2,.3,2.2),mat=k.mat('metal','#2b2f3a',bump=.04),bevel=.12)
    k.studio('drama','#ff5a36'); k.cam((0,-7,1),lens=70)
def seek(t,k,var): k.rot(z=-30+t*60,x=5)
```
```bash
python3 <skill>/scripts/blender3d.py cena.py r/corpo --still 0.2,1.4 --size 600 --samples 16   # aprove a luz primeiro
python3 <skill>/scripts/blender3d.py cena.py r/corpo --fps 15 --size 900 --samples 24 [--gpu]
```
```js
const corpo=frames('r/corpo',{fallback:(ctx,t)=>{/* desenho 2D em 640x640 */}});
FILM.ready=Promise.all([corpo.ready]);          // o render espera carregar
image(cv,corpo.at(t),{s:1.4,x:0,y:0});          // cv: canvas; chame wipe(cv) no começo do seek
```
Sempre escreva `fallback`: o filme roda em qualquer máquina.

**Kit:** `box` `sphere` `lathe` (perfil girado: garrafa, copo, botão) `text(nome,'A',mat,font='x.ttf')` `mesh` `load('modelo.glb')` (também obj, stl, fbx) · `mat(kind,cor,bump)` com plastico, fosco, cromo, metal, borracha, vidro, cera, luz · `studio('suave'|'drama'|'cromo',acento)` · `cam(loc,alvo,lens,fstop)` · `rot(obj,x,y,z)` · `k.obj['nome']` para mover peças soltas. O que faltar, use `bpy` direto dentro de `build`.

## O que faz parecer caro
- **Luz desenha a forma, não ilumina por igual.** Uma principal grande de lado, um contraluz na cor de destaque, sombra de verdade.
- **Metal é o que ele reflete.** Em ambiente liso fica cinza chapado: use `studio('cromo')`, que põe manchas e faixas de luz para refletir.
- **Canto vivo não existe:** todo `box` com bevel. Imperfeição leve com `bump`.
- **Lente longa (70-100)** para produto; curta (24-35) só para entrar no objeto.
- **Um objeto, vários enquadramentos:** renderize também um macro. Ampliar o PNG no filme borra.
- Fundo transparente: cor de fundo e letras ficam no HTML, e você muda sem renderizar de novo.

## Tempo de render
Quadros × segundos por quadro; o script mostra a estimativa depois do 1º e do 3º. Referência medida: 640 px e 16 amostras, 2,5-4 s por quadro em CPU de 2 núcleos. Para reduzir, nesta ordem: `--gpu`, 15 fps (cada pose por 2 quadros, ar de stop motion), só o trecho usado (`--ini`, `--dur`), menos amostras. `--continua` retoma um render interrompido. Acima de 10 minutos, avise o usuário antes.
Licença: modelos baixados precisam permitir o uso; não recrie brinquedos, personagens ou produtos de marca.
