<p align="center">
  <img
    src="./assets/banner.jpeg"
    alt="Banner do ValleyMotion"
    width="550"
    style="max-width: 90%; border-radius: 30px;"
  >
</p>

# ValleyMotion

**Versão:** 1.0

Skill de agente que transforma uma fala em vídeo curto com motion design. O agente escreve o roteiro, monta uma página HTML, renderiza quadro a quadro e entrega um MP4 com legenda, trilha e efeitos sonoros.

Tudo é código. Cada quadro depende só do tempo, então imagem e som não saem de sincronia e qualquer ajuste pode ser refeito.

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge)](https://playwright.dev/python/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Blender](https://img.shields.io/badge/Blender-opcional-E87D0D?style=for-the-badge&logo=blender&logoColor=white)](https://www.blender.org/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-111111?style=for-the-badge)](https://agentskills.io/)

<p align="center">
  <img src="./assets/preview.gif" alt="Trecho de um vídeo gerado pela skill" width="260">
</p>

<p align="center">
  <a href="./assets/exemplo.mp4">Ver o exemplo completo, com som</a>
</p>

## Pré-requisitos

- Python 3 com `playwright` e `numpy`.
- Chromium, instalado pelo Playwright.
- FFmpeg.
- Node.js e npm, para as fontes e os logos.
- Um agente que leia `SKILL.md`: Claude Code, Cursor, Codex ou outro compatível com [Agent Skills](https://agentskills.io/).

Opcionais:

- Blender, para objetos 3D. A skill só usa se já estiver instalado. Sem ele, o vídeo sai em 2D.
- `sherpa-onnx` e um modelo de fala, para medir o tempo de cada palavra.
- `kokoro-onnx`, para gerar uma narração guia em português.

Confira as ferramentas:

```bash
python3 --version
node -v
ffmpeg -version
```

## Configuração

Instale as dependências:

```bash
pip install playwright numpy
python3 -m playwright install chromium
```

Instale a skill em todos os projetos:

```bash
npx skills add 9Neres/ValleyMotion --skill valleymotion --global -y
```

Se preferir copiar a pasta para o Claude Code:

```bash
git clone https://github.com/9Neres/ValleyMotion.git
mkdir -p ~/.claude/skills
cp -r ValleyMotion/skills/valleymotion ~/.claude/skills/
```

Reinicie o agente depois de instalar. Skill nova só entra na sessão seguinte.

Para trabalhar com voz, instale também:

```bash
pip install sherpa-onnx kokoro-onnx
```

O modelo de transcrição testado é o `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`, nas [releases do sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models). Ele tem cerca de 490 MB e fica fora deste repositório.

## Executando

Peça ao agente em linguagem normal. Exemplos:

```text
Faça um reel de 25 segundos com esta gravação da minha voz.
Crie um teaser vertical para o meu app usando estas telas.
Transforme estas 10 fotos em uma retrospectiva com música.
```

Para testar o motor sem o agente, rode um dos exemplos a partir da raiz do repositório:

```bash
mkdir teste && cd teste
cp ../skills/valleymotion/scripts/motion.js ../skills/valleymotion/assets/base.css .
cp ../skills/valleymotion/assets/exemplo-metamorfose.html film.html
npm init -y && npm i @fontsource-variable/archivo
python3 ../skills/valleymotion/scripts/render.py film.html filme.mp4
```

> [!WARNING]
> Fotos, logos, músicas e telas de terceiros têm dono. Confira a licença antes de publicar, principalmente em anúncio pago. A narração gerada é sintética e serve como guia: use a sua voz na versão final.

## O que cada parte faz

### Estilo

O padrão visual está em [estilo-da-casa.md](./skills/valleymotion/references/estilo-da-casa.md). Em resumo:

- **Legenda:** 1 a 3 palavras por vez, sempre no mesmo lugar e sem caixa.
- **Imagem:** o que a fala cita aparece de verdade, com foto, logo ou tela real.
- **Filtro:** fotos escuras, pouca cor, margem desfocada e grão.
- **2D e 3D:** o mais simples ganha. O 3D fica em um objeto e em até 25% do tempo.
- **Som:** a voz é constante e a música cresce onde ela para.

### Scripts

| Script | Para que serve |
| --- | --- |
| `render.py` | Renderiza o HTML em MP4 ou em uma folha de quadros para conferência. |
| `motion.js` | Motor de animação: texto, câmera, legenda, filtro, rabisco, partículas e 3D. |
| `sound.py` | 41 efeitos sonoros sintetizados, com o ponto forte no quadro exato. |
| `trilha.py` | Trilha original em três estilos: `cinema`, `pulso` e `batida`. |
| `voz.py` | Corta, trata, mede, gera e mixa a locução. |
| `blender3d.py` | Procura o Blender instalado e renderiza objetos com fundo transparente. |
| `logos.py` | Baixa logos oficiais em SVG. |
| `capa.py` | Gera a capa do Reel e a prévia no corte do perfil. |

### Exemplos

| Arquivo | O que mostra |
| --- | --- |
| `exemplo-da-casa.html` | Modelo principal, 25 s na vertical, com voz, foto, papel e 3D. Precisa de fala e fotos suas. |
| `exemplo.html` | Tipografia e interface, 9 s. |
| `exemplo-metamorfose.html` | Pontos de luz e um objeto que muda de forma, 10 s. |
| `exemplo-materiais.html` | O mesmo objeto em vários materiais, em 3D ou 2D, 9 s. |

## Comandos para entendimento

Rode dentro da pasta do filme. `S` é o caminho dos scripts, por exemplo `S=~/.claude/skills/valleymotion/scripts`.

| Comando | Descrição |
| --- | --- |
| `python3 $S/render.py film.html folha.png --stills 0.5,1.2,3` | Gera uma folha com os quadros pedidos, sem renderizar o vídeo. |
| `python3 $S/render.py film.html filme.mp4` | Renderiza o vídeo com efeitos e base sonora. |
| `python3 $S/render.py film.html base.mp4 --no-base` | Renderiza só com efeitos, para mixar voz e trilha depois. |
| `python3 $S/render.py film.html novo.mp4 --som-em filme.mp4` | Refaz só o som de um vídeo pronto. |
| `python3 $S/sound.py --catalogo sons.wav` | Grava todos os efeitos em sequência, para ouvir. |
| `python3 $S/trilha.py trilha.wav --dur 30 --estilo cinema` | Cria uma trilha de 30 segundos. |
| `python3 $S/voz.py cortar gravacao.m4a voz.wav` | Tira respiros e pausas da gravação. |
| `python3 $S/voz.py tratar voz.wav tratada.wav` | Limpa, encorpa e nivela a voz. |
| `python3 $S/voz.py palavras voz.wav palavras.json --modelo PASTA` | Mede o instante de cada palavra. |
| `python3 $S/voz.py mixar base.mp4 voz.wav final.mp4 --musica trilha.wav` | Junta voz, trilha e efeitos. |
| `python3 $S/blender3d.py --checar` | Diz se há Blender instalado. |

## Estrutura

```text
ValleyMotion
├── README.md
├── assets                     banner, prévia e exemplo do README
└── skills/valleymotion
    ├── SKILL.md               fluxo que o agente segue
    ├── references             estilo, som, voz, fotos, apps, transições e 3D
    ├── scripts                motor, render, som, trilha e voz
    └── assets                 CSS base, exemplos e cenas 3D
```

## Referências

| Peça | Papel |
| --- | --- |
| [Playwright](https://playwright.dev/python/) | Abre a página e captura os quadros |
| [FFmpeg](https://ffmpeg.org/) | Codifica o vídeo e trata o áudio |
| [Blender](https://www.blender.org/) | Objetos 3D, opcional |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Transcrição com tempo por palavra |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Narração guia em português |
| [Fontsource](https://fontsource.org/) | Fontes dos exemplos |
| [Iconify](https://iconify.design/) e [Simple Icons](https://simpleicons.org/) | Logos em SVG |
