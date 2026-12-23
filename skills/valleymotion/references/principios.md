# Princípios de motion

Leia ao escrever o roteiro e sempre que o resultado parecer "animado, mas sem vida".

## 1. Movimento é significado
Antes de animar, complete a frase: "isto se move **porque**...". Cresce porque importa, cai porque pesa, some porque foi resolvido. Sem resposta, deixe parado.

## 2. Um objeto que vira tudo
Em vez de uma cena por assunto, escolha **um objeto do tema** e faça-o se transformar em cada coisa dita:
1. Escreva a fala ou o texto e sublinhe os substantivos e verbos concretos.
2. Para cada um, uma silhueta que se reconhece em 0,3 s, só em preto.
3. Ordene para que formas vizinhas se pareçam (gota → coração → raio), ou use o contraste como piada ou susto.
4. A troca começa junto da palavra, com o som daquela coisa.
Ferramenta: `morph()`. Exemplo completo: `assets/exemplo-metamorfose.html`.

## 3. Tempo e espaçamento
- **Tempo** é quantos quadros dura; **espaçamento** é como a distância se divide entre eles. O peso está no segundo.
- Leve: chega rápido, flutua, overshoot. Pesado: demora a sair, chega sem quicar, a câmera treme.
- A curva é a personalidade: `outExpo` preciso · `outBack` simpático · `outElastic` brincalhão (um por filme) · `inExpo` some com força · `anticipate` decidido. Use 2 ou 3 no filme todo.
- Quase nunca use `lin` em posição ou escala; ele serve para contagem, rotação contínua e deriva.

## 4. Nada começa nem termina junto
- **Escalonar:** 2-4 quadros entre itens. A ordem conta algo: `order(n,'center')` explode, `'start'` lê, `'random'` é caos.
- **Sobrepor:** a próxima ação começa quando a anterior está em 60-70%.
- **Continuidade:** partes soltas (sombra, rótulo, cauda) chegam 2-3 quadros depois do corpo.

## 5. Olho
- Um único protagonista por instante. Se dois se movem, um é resposta do outro.
- No corte, o próximo ponto de interesse nasce onde o olho já está (até uns 10% da largura).
- Movimento atrai mais que cor, que atrai mais que tamanho: não anime o fundo enquanto há texto para ler.
- Coisas vivas andam em arco (`arc()`); linha reta parece máquina, e às vezes é isso que se quer.

## 6. Câmera e profundidade
- Trate a cena como espaço: fundo lento, meio, frente rápida. Três planos bastam.
- Câmera tem motivo: entra para focar, sai para revelar, treme no impacto (`shake`, 0,3-0,5 s, uma ou duas vezes).
- `put3()` dá volume a cartão e tela: 8-25° de inclinação; mais que isso atrapalha a leitura.

## 7. Ritmo do filme
- Varie a duração dos planos: curto, curto, longo. Tudo igual vira metrônomo.
- Desenhe a curva de energia de 0 a 10 por segundo antes de animar. Ela precisa de um vale antes do pico e um só pico.
- O gancho promete e o final cumpre: volte à forma, palavra ou som do início.

## Escala épica: pontos de luz
`particles()` faz os mesmos milhares de pontos virarem texto, número, gráfico, mapa ou objeto. Funciona para abertura, virada e assinatura; cansa como linguagem única. Fundo escuro, uma cor, 15-40 mil pontos em 1080p; formas cheias e fontes pesadas leem melhor que linha fina. Cada forma fica reconhecível, parada, por 0,5 s ou mais.

## Partir de uma referência
Meça antes de imitar, e copie **ritmo e técnica**, não composição, texto ou marca:
```bash
ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -o 'pts_time:[0-9.]*'   # cortes
ffmpeg -i ref.mp4 -af ebur128 -f null - 2>&1 | tail -8                                               # volume
ffmpeg -ss 2 -t 1 -i ref.mp4 -vf "fps=15,scale=320:-1,tile=5x3" -frames:v 1 passagem.png              # quadro a quadro
```
Anote: duração média do plano, quantos planos no gancho, cores, tamanho do texto, onde caem os impactos. No fim, meça o seu filme do mesmo jeito e compare os números.

## Diagnóstico
| Parece... | Causa provável | Ajuste |
|---|---|---|
| slideshow | nada atravessa o corte | elemento sobrevivente ou `morph` |
| flutuando | sem aceleração, sem impacto | curva mais forte, squash, `punch` |
| amador | tudo com a mesma curva e duração | defina 2-3 curvas, escalone |
| cansativo | energia sempre alta | abra um vale de 0,5-1 s |
| confuso | dois protagonistas | anime um, segure o outro |
| vazio de som | só música | um SFX por gesto principal |
