# Filme em cima da voz do usuário

Leia só quando houver áudio gravado ou alguém falando no vídeo. A voz define a duração, as cenas e os instantes. Para a imagem da pessoa falando, siga `edicao.md`.

## Ordem
1. **Cortar:** `python3 <skill>/scripts/voz.py cortar gravacao.m4a voz.wav --vel 1.1`. Tira respiros, pausas e estalos com emendas suaves. 1.1x soa natural; acima de 1.15x, pergunte.
2. **Medir palavras:** `voz.py palavras voz.wav palavras.json --modelo PASTA`. Requer `pip install sherpa-onnx` e um modelo. Testado em português: `sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`, nas releases `asr-models` do GitHub k2-fsa/sherpa-onnx (cerca de 490 MB). Sem rede para isso, peça ao usuário a legenda com tempos exportada do CapCut.
3. **Conferir o corte:** a transcrição da voz cortada precisa trazer todas as palavras da original. Sumiu sílaba no fim de frase? Use `--limiar -46`.
4. **Roteiro em batidas** com os tempos da voz já cortada. Nunca com os da gravação original.
5. **Render** com `--no-base` (só efeitos), trilha com `trilha.py`, depois `voz.py mixar base.mp4 voz.wav final.mp4 --musica trilha.wav`.
6. **Transcrever o vídeo final** e comparar com a voz cortada: confirma sincronia e se a fala continua inteligível sobre os efeitos.

## Som da voz
Alvo: corpo forte em 250-500 Hz, queda suave acima de 1 kHz, quase nada abaixo de 80 Hz, nível que varia pouco (cerca de 2 dB de um segundo para outro), sem eco. É voz **perto**, conversada.
`voz.py tratar voz.wav tratada.wav` faz isso: corta o ronco, reduz ruído, encorpa, abre a presença em 3 kHz, segura o "s" e nivela. `--ruido 0` se a gravação já é limpa; `--estilo natural` se ficou abafada.
Peça ao usuário para gravar: microfone a um palmo, sala com tecido, uma frase por fôlego, como quem conta a um amigo. Tratamento não conserta eco de cômodo vazio.
**Narração sintética, só se o usuário pedir:** `voz.py falar fala.txt voz.wav --modelo PASTA` gera uma guia em português (vozes `pm_alex`, `pm_santa`, `pf_dora`). Serve para rascunho e demonstração; avise que é sintética e ofereça trocar pela voz real. Não imite a voz de uma pessoa.
Escreva como se fala: frase de 5 a 12 palavras, uma ideia, ordem direta. `[2.5]` numa linha deixa espaço para a montagem.

## Regras
- **Nome próprio e marca saem errados na transcrição** ("Cloud" no lugar de "Claude"). Corrija pelo contexto antes de pôr na tela. Trecho duvidoso: escreva o provável e avise o usuário.
- **Legenda e imagem têm papéis separados.** A legenda acompanha a voz, 1 a 3 palavras por vez, sempre no mesmo lugar (`grupos` + `legenda`). A imagem mostra o que a palavra significa. Título ou número grande na tela: esconda a legenda naquele trecho.
- **Som desligado:** o vídeo precisa ser entendido só pela tela. Nome, benefício e preço sempre escritos.
- Texto que troca no mesmo lugar: a saída do anterior termina antes da entrada do próximo (0,15 s de folga).
- O que a tela mostra e a voz não diz (um caso, "a partir de") precisa ser verdade; liste isso na entrega.
- A fala passou do tempo pedido? Entregue no tempo da fala e diga quantos segundos sobram. Não corte frases sem perguntar.
- Impacto cai no respiro ou na primeira sílaba da palavra-chave, nunca no meio dela.
