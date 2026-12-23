<p align="center">
  <img
    src="./assets/banner.jpeg"
    alt="Banner do ValleyMotion"
    width="550"
    style="max-width: 90%; border-radius: 30px;"
  >
</p>

# ValleyMotion

Skill de agente para criar vídeos de forma rápida para as redes sociais: Instagram, TikTok, LinkedIn e X (Twitter).

Você manda uma ideia, um texto ou a gravação da sua voz. O agente faz o roteiro, a animação, a legenda, a trilha e os efeitos sonoros, e entrega um MP4 pronto para postar. Serve para reels, anúncios, lançamentos, teasers de app, vídeos explicativos e retrospectivas de fotos.

O vídeo é feito por código, sem abrir editor. Para mudar uma frase, uma cor ou a música, é só pedir e renderizar de novo.

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge)](https://playwright.dev/python/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Blender](https://img.shields.io/badge/Blender-opcional-E87D0D?style=for-the-badge&logo=blender&logoColor=white)](https://www.blender.org/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-111111?style=for-the-badge)](https://agentskills.io/)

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

## Estrutura

```text
ValleyMotion
├── README.md
├── AGENTS.md                  comandos e regras para a IA que abrir o projeto
├── assets                     banner do README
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
