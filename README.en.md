<div align="center">

# ValleyMotion

[Português](./README.md) | **English**

![Valley Motion: a skill for video editing and animation](./assets/banner.jpeg)

</div>

Agent skill for video editing and motion graphics. The goal is to quickly create videos for social media: Instagram, TikTok, LinkedIn and X (Twitter).

You send footage, screenshots, photos or just an idea. The agent cuts, reframes, grades, animates the text, builds the transitions and delivers an MP4 ready to post. Use it for reels, ads, launches, app teasers, tutorials and photo recaps.

Editing is done in code, with no editor to open. To change a cut, a line or a color, just ask and render again.

The skill files are written in Portuguese, but the agent talks to you and writes the video text in your language.

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
[![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge)](https://playwright.dev/python/)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Blender](https://img.shields.io/badge/Blender-optional-E87D0D?style=for-the-badge&logo=blender&logoColor=white)](https://www.blender.org/)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-111111?style=for-the-badge)](https://agentskills.io/)
[![skills.sh](https://skills.sh/b/9Neres/ValleyMotion?style=for-the-badge)](https://www.skills.sh/9neres/valleymotion/valleymotion)

## Requirements

- Python 3 with `playwright` and `numpy`.
- Chromium, installed by Playwright.
- FFmpeg.
- Node.js and npm, for fonts and logos.
- An agent that reads `SKILL.md`: Claude Code, Cursor, Codex or any other compatible with [Agent Skills](https://agentskills.io/).

Optional:

- Blender, for realistic 3D. The skill only uses it if it is already installed.
- `three`, from npm, for 3D scenes without Blender. No graphics card needed.
- `sherpa-onnx` and a speech model, so captions follow the person speaking in the video.
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet/releases), to remove noise from the voice. Download `deep-filter` for your system and put it on your PATH. Without it, the skill uses a simpler filter.

## Setup

Install the dependencies:

```bash
pip install playwright numpy
python3 -m playwright install chromium
```

Install the skill for all projects:

```bash
npx skills add 9Neres/ValleyMotion --skill valleymotion --global -y
```

In Claude Code, you can also install it as a plugin:

```text
/plugin marketplace add 9Neres/ValleyMotion
/plugin install valleymotion@valleymotion
```

Restart your agent after installing. New skills only load in the next session.

To caption videos with speech, also install:

```bash
pip install sherpa-onnx
```

The tested transcription model is `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`, from the [sherpa-onnx releases](https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models). It is about 490 MB and is not included in this repository.

## Updating

```bash
npx skills update valleymotion -g
```

Changes in each version are listed in [Releases](https://github.com/9Neres/ValleyMotion/releases).

## Production with subagents

Open the repository in the **terminal or desktop app** for Claude Code or Codex. Both offer native subagents. Orca is optional for monitoring sessions and coordinating work across agent tools. [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) · [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)

| Role | Responsibility |
| --- | --- |
| Orchestrator | The main session takes the brief, delegates each stage, routes revisions, and delivers the result. |
| Scriptwriter | Develops the hook, message, and sequence for an original story. Edits built around existing footage start with the Director. |
| Director | Plans the scenes, sets pacing and continuity, and reviews the preview. |
| Designer | Defines the visual style, prepares key frames, and selects the material for each scene. |
| Compositor and Renderer | Assembles the film, generates the preview, applies revisions, and exports the MP4. |

[AGENTS.md](./AGENTS.md#fluxo-de-geração-em-equipe) defines the handoffs and points to the shared role cards. The main session includes the card when delegating. Available models and providers depend on the agent tool. In a session without delegation, the main session can run the stages in order.

> Use ValleyMotion and follow the multi-agent workflow in AGENTS.md to create a 20-second vertical Reel explaining how an eclipse works. Deliver the MP4 and the editable project.

## Usage

Ask your agent in plain language. Examples:

```text
Edit this video I recorded into a 30-second reel with captions and grading.
Create a vertical teaser for my app using these screens.
Make a launch motion video for LinkedIn from this copy.
Turn these 10 photos into a recap video.
Turn this screen recording into a short tutorial.
Make an ad for this website: https://example.com
Explain my process with hand-drawn sketches.
Show these steps on a table made of toy bricks.
Design the cover for this reel.
```

## What each part does

### Style

The visual standard is in [estilo-da-casa.md](./skills/valleymotion/references/estilo-da-casa.md) (in Portuguese). In short:

- **Cuts:** short shots, on the word or on the beat, with one fast montage per video.
- **Grading:** dark image, low saturation, blurred edges and grain.
- **Movement:** handheld camera, slow push-in and one element that carries over from scene to scene.
- **Captions:** 1 to 3 words at a time, always in the same place and without a box.
- **Images:** what is mentioned actually appears, as footage, a photo, a logo or a real screen.
- **2D and 3D:** the simplest option wins. 3D is limited to one object and up to 25% of the time.
- **Sound:** subtle music and effects, only to support the edit.

### Scripts

| Script | What it does |
| --- | --- |
| `clipe.py` | Shows the parts of a recorded video, cuts them and brings them into the edit. |
| `motion.js` | Editing and animation engine: cuts, camera, grading, text, captions, transitions, sketches, particles and 3D. |
| `tijolos.py` | Toy brick table in Blender: objects, arrows, voice wave, mosaic and photos. |
| `mundo3d.js` and `tres.py` | 3D scenes in paper, scale models and bricks, without Blender. |
| `site.py` | Takes screens, copy, colors, fonts and logo from a website for the video. |
| `ritmo.py` | Measures the beat of a track and checks whether the video has rhythm. |
| `render.py` | Renders the video to MP4 or to a sheet of frames for review. |
| `logos.py` | Downloads official logos as SVG. |
| `capa.py` | Creates the Reel cover and a preview of the profile crop. |
| `blender3d.py` | Finds an installed Blender and renders objects with a transparent background. |
| `voz.py` | Removes noise, echo and pauses from speech, times the words for captions and mixes with the voice up front. |
| `sound.py` and `trilha.py` | Sound effects and supporting music. |

### Examples

| File | What it shows |
| --- | --- |
| `exemplo-da-casa.html` | Main template, 25 s vertical, with photos, captions, paper and 3D. Needs your own speech and photos. |
| `exemplo.html` | Typography and interface, 9 s. |
| `exemplo-metamorfose.html` | Points of light and an object that changes shape, 10 s. |
| `exemplo-materiais.html` | The same object in several materials, in 3D or 2D, 9 s. |
| `exemplo-desenho.html` | Animated hand-drawn sketch and Excalidraw file, 6 s. |
| `cena-papel.html` | Paper valley that rises from the sheet, for `tres.py`. |
| `cena-tijolos.py` | Toy brick table with five stops, for Blender, 8 s. |

## Privacy

The scripts run in your environment and do not send your videos, photos or audio to any server. What they download: fonts, logos and `three` from npm. `site.py` opens only the address you give it. The agent you use sees the material it opens, under its own policy.

## Structure

```text
ValleyMotion
├── README.md                  Portuguese version
├── README.en.md               this file
├── AGENTS.md                  commands and rules for the AI that opens the project
├── CONTRIBUTING.md            how to contribute
├── LICENSE and NOTICE         Apache 2.0 license and credits
├── .claude-plugin             plugin data for the directories
├── .github                    checks, releases and funding
├── assets                     banner and icon
└── skills/valleymotion
    ├── SKILL.md               workflow the agent follows
    ├── references             style, editing, transitions, photos, apps, 3D and sound
    ├── scripts                cutting, engine, rendering, 3D and sound
    └── assets                 base CSS, examples and 3D scenes
```

## Tools

| Tool | Role |
| --- | --- |
| [Playwright](https://playwright.dev/python/) | Opens the page and captures the frames |
| [FFmpeg](https://ffmpeg.org/) | Cuts, encodes the video and processes audio |
| [Blender](https://www.blender.org/) | 3D objects, optional |
| [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Word timing for captions |
| [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | Voice noise removal, optional |
| [Fontsource](https://fontsource.org/) | Fonts used in the examples |
| [Iconify](https://iconify.design/) and [Simple Icons](https://simpleicons.org/) | Logos as SVG |

## Contributing

Issues and pull requests are welcome, in Portuguese or English. See [CONTRIBUTING.md](./CONTRIBUTING.md).

## License

[Apache 2.0](./LICENSE). You can use, modify and distribute it, including for commercial work, as long as you keep the license and the credits in [NOTICE](./NOTICE). The videos you create are yours.
