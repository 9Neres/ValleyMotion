# Som

Três camadas, nesta ordem de importância: **voz**, **trilha**, **efeitos**. O som convence de que o movimento tem peso.

## Regras de base
- **Voz constante** do começo ao fim. A trilha é que se mexe.
- **A música cresce onde a voz para:** 6 a 7 dB nos trechos sem fala, e volta a descer. Esses trechos são as montagens.
- **Queda grave na virada:** um glissando de cerca de 110 para 30 Hz, de 1,5 a 2 s, de preferência logo depois de meio segundo de vazio.
- **Silêncio de 0,5 a 1,5 s** nos graves antes da frase importante.
- **Tutorial:** só um bumbo macio a cada batida (97 a 126 BPM), acorde baixo, quase sem agudo. Também funciona sem trilha, com voz e sopros graves nas mudanças de capítulo.
- **Sem voz:** batida cheia, e cada troca de tela cai nela.
- Efeitos são curtos e ficam **abaixo** da voz. Sente-se falta deles, não a presença.

## Trilha original
`python3 <skill>/scripts/trilha.py trilha.wav --dur 30 --estilo cinema --cresce 18-21 --silencio 13.4-13.7`
| Estilo | Para |
|---|---|
| `cinema` | história, produto, emoção: drone, acordes, piano; coro e tambores só no `--cresce` |
| `pulso` | tutorial, bastidor, narrativa rápida |
| `batida` | lançamento sem voz, app, esporte |
`--cresce` recebe os trechos sem voz; `--tom` muda a altura; `--bpm` o andamento. O corte da montagem deve ser divisor da batida.
Música conhecida precisa de licença, ou é posta no app do Instagram depois: entregue uma versão só com voz e efeitos.

## Mixagem
`voz.py mixar base.mp4 voz.wav final.mp4 --musica trilha.wav [--abaixa 16] [--sfx .5]`
**A voz é o centro; o resto é suporte.** Sob a fala, a trilha fica 16 dB abaixo do nível cheio, e trilha e efeitos perdem força entre 900 e 4500 Hz, onde a fala se entende. Tudo sobe sozinho em pausas de 0,6 s ou mais. O comando mostra a folga da voz: mire 10 dB ou mais. Abaixo de 9, suba `--abaixa` ou reduza `--sfx`; se a sobra vem de um impacto (`queda`, `boom`), baixe o `gain` dele. Renderize a imagem com `--no-base`.

## Paleta padrão (5 a 7 sons)
`sopro` toda mudança de cena · `clique` corte de foto · `queda` virada ou revelação · `risco` rabisco · `pop` elemento que nasce · `tick` lista e contagem · `swell` + `subdrop` abertura da montagem.
Um impacto grande (`queda`, `trailer`, `revelacao`) a cada 8 s, no máximo.

Para ouvir tudo: `python3 <skill>/scripts/sound.py --catalogo sons.wav` (imprime o instante de cada um).

## Cue
`{t, type, gain:1, pan:0, pitch:0, dur, space}` ou `{t, file:'sons/porta.wav', at:.12}`
- `t`: instante do evento visual. O motor já recua o som para o ponto forte cair ali (whoosh, reverse, riser e powerup começam antes).
- `pan`: -1 a 1, ou `[de, para]` para acompanhar algo que cruza a tela.
- `pitch`: semitons. Em série, suba 1-3 por item: vira escala, não repetição.
- `space`: 0-1 de reverb. Seco = perto, interface; molhado = grande, cinema.
- `file`: som do usuário ou de banco com licença, relativo ao film.html; `at` é o segundo do pico dentro do arquivo.
- `FILM.mute=[[1.7,2]]` cala a base nesse trecho (SFX continuam).

## Efeitos
| Família | Tipos | Use quando |
|---|---|---|
| Ar | `whoosh` zoom, chicote · `swish` elemento pequeno · `flyby` algo cruza a câmera · `reverse` sucção que termina no evento | há deslocamento |
| Impacto | `hit` virada · `punch` golpe curto · `boom` grave longo · `braam` metal de trailer · `slam` porta, metal · `thunder` raio, revelação · `shatter` quebra | algo pousa, bate ou parte |
| Tensão | `riser` sobe até t · `downer` desaba · `heartbeat` · `drone` cama escura · `clock` prazo | antes da virada |
| Interface | `click` `tick` `key` `pop` `notify` `success` `error` | a tela responde |
| Brilho | `shimmer` · `sparkle` partículas · `chime` sino, assinatura | logo, confirmação |
| Digital | `glitch` `scan` `data` contagem `powerup` `powerdown` | dado, IA, sistema |
| Cinema | `subdrop` queda grave longa · `sopro` ar grave e macio · `swell` cresce até t · `risco` lápis no papel · `filme` projetor | estilo da casa |
| Objeto | `shutter` `drop` `paper` `coin` `boing` | o objeto está em cena |

**Combos** (um cue, camadas já alinhadas): `virada` `zoom` `revelacao` `logo` `trailer` `foto` `toque` `cartao` `estilhaco` `colapso` `corte` `queda` `traco` `clique`.

## Como escolher
1. **Pergunte do que a coisa é feita e quanto pesa**, não "que efeito fica legal". Cartão leve = swish + pop; bloco grande = whoosh + punch.
2. **Literal nos momentos-chave, abstrato no resto.** Câmera em cena dispara `shutter`; as passagens usam ar.
3. **Camadas ocupam faixas diferentes:** corpo grave + ataque médio + detalhe agudo. Dois graves juntos embolam.
4. **Tamanho na tela = ganho e grave.** Elemento a 5% da tela não merece `boom`.
5. **Direção do som = direção do movimento.** Subiu, o tom sobe; foi para a direita, `pan:[-.7,.7]`.

## Regras
- Até 4 impactos em 10 s. Se tudo bate, nada bate. O render avisa sobre excesso, buraco longo e camadas demais; decida, não obedeça cegamente.
- Antes da virada mais forte, 0,2-0,3 s de `mute`. O silêncio faz o impacto parecer maior sem aumentar o volume.
- `thunder`, `braam` e `boom`: no máximo um momento de cada por filme curto.
- Escolha uma paleta de 5-7 sons e repita: mesmo gesto, mesmo som. É a identidade sonora.
- A base abaixa sozinha depois de cada impacto (ducking).
- Os graves têm harmônicos para celular, mas confira no alto-falante de um: se a virada sumir, some um `punch`.
- Final: cauda curta, sem corte seco. O render entrega em -14 LUFS com ganho único e limitador, para manter o contraste entre silêncio e impacto.

## Iterar só o som
Mudou `cues`, `mute` ou trilha? Não renderize a imagem de novo:
`python3 <skill>/scripts/render.py film.html novo.mp4 --som-em filme.mp4`

## Trilha pronta
A base sintetizada marca o tempo. Para publicar, uma trilha licenciada costuma render mais: passe `--music`, ajuste `bpm` e alinhe a primeira batida forte a t=0. Se o usuário vai pôr áudio em alta no app do Instagram, renderize com `--no-base` (só SFX).

## Locução
Ela manda no tempo: grave antes, marque o início de cada palavra-chave e use esses instantes em `at`, `captions` e `cues`. Tire `key`, reduza a base e evite impacto em cima de sílaba: ponha no respiro entre frases.
