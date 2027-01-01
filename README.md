<div align="center">

# ValleyMotion

**Português** | [English](./README.en.md)

![Valley Motion: skill para edição de vídeo e animações](./assets/banner.jpeg)

</div>

Skill de agente para edição de vídeo e motion graphics. A ideia é gerar de forma rápida vídeos para as redes sociais: Instagram, TikTok, LinkedIn e X (Twitter).

Você manda um vídeo gravado, prints, fotos ou só a ideia. O agente corta, enquadra, aplica o filtro, anima os textos, monta as transições e entrega um MP4 pronto para postar. Serve para reels, anúncios, lançamentos, teasers de app, tutoriais e retrospectivas de fotos.

A edição é feita por código, sem abrir editor. Para mudar um corte, uma frase ou uma cor, é só pedir e renderizar de novo.

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge)](https://playwright.dev/python/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Blender](https://img.shields.io/badge/Blender-opcional-E87D0D?style=for-the-badge&logo=blender&logoColor=white)](https://www.blender.org/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-111111?style=for-the-badge)](https://agentskills.io/)
[![skills.sh](https://skills.sh/b/9Neres/ValleyMotion?style=for-the-badge)](https://www.skills.sh/9neres/valleymotion/valleymotion)

## Pré-requisitos

- Python 3 com `playwright` e `numpy`.
- Chromium, instalado pelo Playwright.
- FFmpeg.
- Node.js e npm, para as fontes e os logos.
- Um agente que leia `SKILL.md`: Claude Code, Cursor, Codex ou outro compatível com [Agent Skills](https://agentskills.io/).

Opcionais:

- Blender, para 3D realista. A skill só usa se já estiver instalado.
- `three`, pelo npm, para cenas 3D sem Blender. Não precisa de placa de vídeo.
- `sherpa-onnx` e um modelo de fala, para a legenda acompanhar quem fala no vídeo.
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet/releases), para tirar o ruído da voz. Baixe o `deep-filter` do seu sistema e deixe no PATH. Sem ele, a skill usa um filtro mais simples.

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

No Claude Code, também dá para instalar como plugin:

```text
/plugin marketplace add 9Neres/ValleyMotion
/plugin install valleymotion@valleymotion
```

Reinicie o agente depois de instalar. Skill nova só entra na sessão seguinte.

Para legendar vídeos com fala, instale também:

```bash
pip install sherpa-onnx
```

O modelo de transcrição testado é o `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`, nas [releases do sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models). Ele tem cerca de 490 MB e fica fora deste repositório.

## Atualizando

```bash
npx skills update valleymotion -g
```

As mudanças de cada versão ficam em [Releases](https://github.com/9Neres/ValleyMotion/releases).

## Produção com subagentes

Abra o repositório no **terminal ou no app de desktop** do Claude Code ou do Codex. Ambos oferecem subagentes nativos. O Orca é opcional para acompanhar sessões e coordenar despachos entre executores. [Subagentes do Claude Code](https://code.claude.com/docs/en/sub-agents) · [Subagentes do Codex](https://learn.chatgpt.com/docs/agent-configuration/subagents)

| Papel | Responsabilidade |
| --- | --- |
| Orquestrador | A sessão principal recebe o briefing, despacha as etapas, encaminha ajustes e entrega o resultado. |
| Roteirista | Cria o gancho, a mensagem e a sequência quando a narrativa nasce do zero. A edição de um vídeo-base começa no Diretor. |
| Diretor | Planeja as cenas, define ritmo e continuidade e revisa a prévia. |
| Designer | Define a linguagem visual, prepara os quadros-chave e seleciona os materiais de cada cena. |
| Compositor e Renderizador | Monta o filme, gera a prévia, aplica os ajustes e exporta o MP4. |

O [AGENTS.md](./AGENTS.md#fluxo-de-geração-em-equipe) define os repasses e aponta para os cards compartilhados. A sessão principal inclui o card no despacho. Os modelos e provedores disponíveis dependem do executor. Em uma sessão sem delegação, a sessão principal pode executar as etapas em ordem.

> Use a ValleyMotion e siga o fluxo multiagente do AGENTS.md para criar um Reel vertical de 20 segundos sobre como funciona um eclipse. Entregue o MP4 e o projeto editável.

## Executando

Peça ao agente em linguagem normal. Exemplos:

```text
Edite este vídeo que gravei em um reel de 30 segundos, com legenda e filtro.
Crie um teaser vertical para o meu app usando estas telas.
Monte um motion de lançamento para o LinkedIn com este texto.
Transforme estas 10 fotos em uma retrospectiva.
Transforme esta gravação de tela em um tutorial curto.
Faça a propaganda deste site: https://exemplo.com
Explique meu processo com desenho à mão.
Mostre estes passos numa mesa de tijolos de montar.
Faça a capa deste reel.
```

## O que cada parte faz

### Estilo

O padrão visual está em [estilo-da-casa.md](./skills/valleymotion/references/estilo-da-casa.md). Em resumo:

- **Corte:** plano curto, na palavra ou na batida, com uma montagem rápida por vídeo.
- **Filtro:** imagem escura, pouca cor, margem desfocada e grão.
- **Movimento:** câmera na mão, aproximação lenta e um elemento que passa de uma cena para a outra.
- **Legenda:** 1 a 3 palavras por vez, sempre no mesmo lugar e sem caixa.
- **Imagem:** o que é citado aparece de verdade, com vídeo, foto, logo ou tela real.
- **2D e 3D:** o mais simples ganha. O 3D fica em um objeto e em até 25% do tempo.
- **Som:** trilha e efeitos discretos, só para apoiar a edição.

### Scripts

| Script | Para que serve |
| --- | --- |
| `clipe.py` | Mostra os trechos de um vídeo gravado, corta e leva para a edição. |
| `motion.js` | Motor de edição e animação: corte, câmera, filtro, texto, legenda, transição, rabisco, partículas e 3D. |
| `tijolos.py` | Mesa de tijolos de montar no Blender: objetos, setas, onda da voz, mosaico e fotos. |
| `mundo3d.js` e `tres.py` | Cenas 3D de papel, maquete e tijolos, sem Blender. |
| `site.py` | Tira de um site as telas, textos, cores, fontes e logo para o vídeo. |
| `ritmo.py` | Mede a batida da música e confere se o vídeo tem ritmo. |
| `render.py` | Renderiza o vídeo em MP4 ou em uma folha de quadros para conferência. |
| `logos.py` | Baixa logos oficiais em SVG. |
| `capa.py` | Gera a capa do Reel e a prévia no corte do perfil. |
| `blender3d.py` | Procura o Blender instalado e renderiza objetos com fundo transparente. |
| `voz.py` | Tira ruído, eco e pausas de quem fala, mede as palavras para a legenda e mixa com a voz na frente. |
| `sound.py` e `trilha.py` | Efeitos sonoros e trilha de apoio. |

### Exemplos

| Arquivo | O que mostra |
| --- | --- |
| `exemplo-da-casa.html` | Modelo principal, 25 s na vertical, com foto, legenda, papel e 3D. Precisa de fala e fotos suas. |
| `exemplo.html` | Tipografia e interface, 9 s. |
| `exemplo-metamorfose.html` | Pontos de luz e um objeto que muda de forma, 10 s. |
| `exemplo-materiais.html` | O mesmo objeto em vários materiais, em 3D ou 2D, 9 s. |
| `exemplo-desenho.html` | Desenho à mão e arquivo do Excalidraw animados, 6 s. |
| `cena-papel.html` | Vale de papel que se levanta da folha, para o `tres.py`. |
| `cena-tijolos.py` | Mesa de tijolos com cinco estações, para o Blender, 8 s. |

## Privacidade

Os scripts rodam no seu ambiente e não enviam seus vídeos, fotos ou áudios para nenhum servidor. O que eles baixam: fontes, logos e `three` pelo npm. O `site.py` abre só o endereço que você passar. O agente que você usa vê o material que abrir, conforme a política dele.

## Estrutura

```text
ValleyMotion
├── README.md                  este arquivo
├── README.en.md               versão em inglês
├── AGENTS.md                  comandos e regras para a IA que abrir o projeto
├── CONTRIBUTING.md            como enviar melhorias
├── LICENSE e NOTICE           licença Apache 2.0 e créditos
├── .claude-plugin             dados do plugin para os diretórios
├── .github                    verificação, versões e doação
├── assets                     banner e ícone
└── skills/valleymotion
    ├── SKILL.md               fluxo que o agente segue
    ├── references             estilo, edição, transições, fotos, apps, 3D e som
    ├── scripts                corte, motor, render, 3D e som
    └── assets                 CSS base, exemplos e cenas 3D
```

## Ferramentas

| Peça | Papel |
| --- | --- |
| [Playwright](https://playwright.dev/python/) | Abre a página e captura os quadros |
| [FFmpeg](https://ffmpeg.org/) | Corta, codifica o vídeo e trata o áudio |
| [Blender](https://www.blender.org/) | Objetos 3D, opcional |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Tempo de cada palavra, para a legenda |
| [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | Limpeza do ruído da voz, opcional |
| [Fontsource](https://fontsource.org/) | Fontes dos exemplos |
| [Iconify](https://iconify.design/) e [Simple Icons](https://simpleicons.org/) | Logos em SVG |

## Como contribuir

Issues e pull requests são bem-vindos. O passo a passo está em [CONTRIBUTING.md](./CONTRIBUTING.md).

## Licença

[Apache 2.0](./LICENSE). Você pode usar, modificar e distribuir, inclusive em trabalho comercial, desde que mantenha a licença e os créditos do arquivo [NOTICE](./NOTICE). Os vídeos que você criar são seus.
