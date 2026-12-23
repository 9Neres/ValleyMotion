# Filme em cima da voz do usuário

Leia só quando houver áudio gravado ou alguém falando no vídeo. A voz define a duração, as cenas e os instantes. Para a imagem da pessoa falando, siga `edicao.md`.

## Ordem
1. **Limpar:** `python3 <skill>/scripts/voz.py limpar gravacao.m4a limpa.wav`. Tira ruído e eco sem mudar a duração, então os cortes continuam valendo para a imagem. Faça sempre antes de cortar.
2. **Cortar:** `voz.py cortar limpa.wav voz.wav --vel 1.1`. Tira respiros, pausas e estalos com emendas suaves. 1.1x soa natural; acima de 1.15x, pergunte.
3. **Medir palavras:** `voz.py palavras voz.wav palavras.json --modelo PASTA`. Requer `sherpa-onnx` e um modelo, instalados pelo usuário: não baixe nem execute modelo por conta própria. Testado em português: `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`, nas releases `asr-models` do GitHub k2-fsa/sherpa-onnx (cerca de 490 MB). Sem rede para isso, peça ao usuário a legenda com tempos exportada do CapCut.
4. **Conferir o corte:** a transcrição da voz cortada precisa trazer todas as palavras da original. Sumiu sílaba no fim de frase? Use `--limiar -46`.
5. **Roteiro em batidas** com os tempos da voz já cortada. Nunca com os da gravação original.
6. **Render** com `--no-base` (só efeitos), trilha com `trilha.py`, depois `voz.py mixar base.mp4 voz.wav final.mp4 --musica trilha.wav`.
7. **Transcrever o vídeo final** e comparar com a voz cortada: confirma sincronia e se a fala continua inteligível sobre os efeitos.

## Som da voz
Alvo: voz **clara e perto**, conversada, que se entende no alto-falante do celular. Pouco grave embolado em 200-600 Hz, presença em 2-4 kHz, quase nada abaixo de 80 Hz, nível que varia pouco (cerca de 2 dB de um segundo para outro), sem eco.
`voz.py tratar voz.wav tratada.wav` faz isso: corta o ronco, tira o que abafa, abre a presença, segura o "s" e nivela. `--estilo perto` se a voz é fina e pede corpo; `--estilo natural` se ficou aguda demais; `--ruido 10` só se a gravação não passou pelo `limpar`.
**Ruído e eco:** `limpar` usa o DeepFilterNet (`deep-filter`) quando o usuário já tem o programa; sem ele, cai num filtro mais simples e avisa. Não baixe nem execute o programa por conta própria. O eco padrão é 8 dB; acima de 10, palavras começam a sumir, então compare a transcrição antes e depois. Voz seca ou artificial: `--eco 4`.
Peça ao usuário para gravar: microfone a um palmo, sala com tecido, uma frase por fôlego, como quem conta a um amigo. A limpeza encurta o eco comum de quarto e sala, mas não conserta cômodo vazio.
**Sem gravação:** não invente narração. Faça o vídeo com texto na tela e trilha, ou peça ao usuário para gravar. Não imite a voz de uma pessoa.
Escreva como se fala: frase de 5 a 12 palavras, uma ideia, ordem direta. `[2.5]` numa linha deixa espaço para a montagem.

## Regras
- **Nome próprio e marca saem errados na transcrição** ("cap cut" no lugar de "CapCut"). Corrija pelo contexto antes de pôr na tela. Trecho duvidoso: escreva o provável e avise o usuário.
- **Legenda e imagem têm papéis separados.** A legenda acompanha a voz, 1 a 3 palavras por vez, sempre no mesmo lugar (`grupos` + `legenda`). A imagem mostra o que a palavra significa. Título ou número grande na tela: esconda a legenda naquele trecho.
- **Som desligado:** o vídeo precisa ser entendido só pela tela. Nome, benefício e preço sempre escritos.
- Texto que troca no mesmo lugar: a saída do anterior termina antes da entrada do próximo (0,15 s de folga).
- O que a tela mostra e a voz não diz (um caso, "a partir de") precisa ser verdade; liste isso na entrega.
- A fala passou do tempo pedido? Entregue no tempo da fala e diga quantos segundos sobram. Não corte frases sem perguntar.
- Impacto cai no respiro ou na primeira sílaba da palavra-chave, nunca no meio dela.
