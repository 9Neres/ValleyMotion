# Transições e movimentos

Escolha 3-4 por filme e repita. O porquê de cada escolha está em `principios.md`. Variedade demais apaga a identidade.

| Receita | Duração | Quando | Como fazer |
|---|---|---|---|
| **Sobrevivente** | 0,3-0,5 s | padrão | O fundo troca, um elemento continua. Ele fica numa camada acima das cenas |
| **Colapso em ponto** | 0,3-0,4 s | fim de bagunça | Tudo vai ao centro com `inExpo`, escala 0,12, giro 90°; no quadro seguinte nasce o ponto com `outBack` |
| **Relé de letras** | 0,08-0,125 s por peça | revelar palavra | Cada bloco/imagem vira uma letra na mesma posição; onda vertical amortecida |
| **Atravessar** | 0,35-0,45 s | virada grande | Zoom `inExpo` para dentro de uma forma (contraforma do O, lente, olho, tela); o interior já é a cor da próxima cena |
| **Dissolve em pixels** | 0,2-0,35 s | corte gráfico | `pixels()` com origem no objeto principal; elementos em primeiro plano ficam |
| **Retícula → foto** | 0,6-0,8 s | revelar imagem | `halftone()` cresce em cor única, depois a foto entra por cima |
| **Chicote** | 0,4-0,5 s | mudar de assunto | Cena sai e a próxima entra na mesma direção e curva, com `moveBlur` |
| **Faixa** | 0,3-0,5 s | condensar | A cena fecha em faixa horizontal, que vira a linha/barra da próxima |
| **Flash de recortes** | 2-3 quadros cada | montagem | Mesma caixa, 4-8 imagens; a última cresce e vira o fundo |
| **Onda de forma** | 0,4 s | marca | Faixas curvas varrem a tela e trocam a paleta |
| **Onda de choque** | 0,5 s | impacto | Anel sai do ponto de contato quando o personagem pousa |
| **Metamorfose** | 0,25-0,4 s | o assunto muda, o objeto fica | `morph()` entre silhuetas de um contorno; detalhes internos (lente, janela) entram depois e saem antes |
| **Pontos → forma** | 0,6-1 s | abertura, virada, assinatura | `particles()` leva os mesmos pontos de uma forma à outra; condense num círculo para passar à cena seguinte |
| **Íris** | 0,3-0,4 s | entrar na cor e sair dela | zoom até a cor encher a tela; na cena nova, `clip-path: circle()` fecha essa cor no protagonista |
| **Leque 3D** | 0,35 s | abrir opções | cartões saem de trás do central com `put3()`, z negativo e ±24° |
| **Riscas** | 0,2-0,25 s | trocar foto | `swap` + `smear`, direção conforme a composição |
| **Encaixe** | corte seco | rajada, rima de forma | `photo()` com o mesmo ponto focal e tamanho |
| **Rasgo** | 0,3 s | fim, ruptura | `shred()` e corte para preto |
| **Atravessar em anéis** | 0,6-0,8 s | virada grande | zoom no objeto + `tunnel()`; o miolo é a cor da próxima cena |
| **Troca de matéria** | corte na batida | mesmo objeto, novo material | `frames()` por variação, giro contínuo |
| **Disparo** | 2-3 quadros | corte seco motivado | clarão curto + `foto`; o objeto novo já está lá quando clareia |

## Texto
- **Padrão:** letra a letra, 25-35 ms entre letras, cada uma em 0,25-0,3 s, de 14 px abaixo, blur 12→0. Saída pela mesma ordem em metade do tempo.
- **Rolo:** palavras empilhadas passam na vertical; a ativa em 100%, vizinhas em 25-35%.
- **Digitação:** 14-24 caracteres/s com cursor. Use quando alguém está pedindo algo, não como enfeite geral.

## Som de cada passagem
Sobrevivente `swish` · Colapso `colapso` · Relé `tick` com `pitch` subindo · Atravessar `zoom` · Pixels `glitch` · Retícula `scan` · Chicote `whoosh` com `pan:[-.7,.7]` · Flash de recortes `shutter` baixo · Onda de choque `boom` · Metamorfose: o som da coisa nova · Pontos `sparkle` + `reverse` · Leque `cartao`

## Física
- Blur sempre na direção do movimento e só enquanto há velocidade (`moveBlur`). Blur uniforme em objeto andando parece desfoque de lente.
- Aterrissagem: achatar 25-35% na largura por 2-3 quadros, voltar com overshoot pequeno. Preserve o volume (sx sobe, sy desce).
- Antecipação de 2-4 quadros no sentido contrário antes de um salto.
- Nada fica 100% parado mais de 0,6 s, exceto a assinatura: uma deriva de 5-10 px/s basta.

## Armadilhas
- Zoom gigante em texto DOM: anime `transform` com `transform-origin` no centro exato da forma e confira o still do meio.
- Sobrevivente com cópias em duas cenas: um quadro de diferença já aparece. Use um só elemento global.
- `clip-path` em elemento com sombra corta a sombra; ponha a sombra num irmão.
