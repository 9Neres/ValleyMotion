# Tomada única

O filme inteiro parece uma câmera só. Bom para propaganda sem voz, de 15 a 30 s, guiada pela música.

## Regras
1. **Um sobrevivente.** Escolha uma forma simples (ponto, linha, cartão) presente do primeiro ao último quadro. Escreva uma função só para ela, `ponto(t)`, que devolve posição e tamanho em todo o filme.
2. **Toda mudança de mundo tem causa na tela.** O ponto vira o ponto da interrogação, sai voando, desenha o logo, vira botão, vira sol, vira ponto final. Sem fusão para esconder a troca.
3. **Origem e destino batem.** No quadro da troca, mesma posição, mesmo tamanho, mesma cor. Entre 3D e 2D, use as marcas do `tres.py`.
4. **Varie o tempo.** Trechos de 0,5 a 4 s. Acelere até o pico, pare tudo e só então vire.
5. **Pausa vale.** Meio segundo de silêncio antes da virada rende mais que qualquer efeito.

## Música primeiro
```bash
python3 <skill>/scripts/ritmo.py musica trilha.mp3 batidas.js     # BPM e instante de cada batida
python3 <skill>/scripts/ritmo.py conferir filme.mp4 --bpm 120     # depois do render
```
`batidas.js` traz `BPM`, `COMPASSO` (primeira batida forte) e `BATIDAS`. No filme, `pulso(t,BATIDAS)` dá 1 na batida e cai até 0. Vire de mundo no começo do compasso; encaixe, carimbo e passo caem na batida.

`conferir` mostra o movimento ao longo do tempo, a maior pausa, os cortes e quanto do movimento cai na batida. Avisa quando os planos têm todos o mesmo tamanho ou quando nada descansa. É um alerta, não uma nota: olhe o trecho antes de mudar.

## Velocidade sem tremor
Passagens rápidas pedem borrão de verdade: `FILM.borrao=[[7.5,8]]` soma 8 instantes por quadro. Ligue só no trecho rápido; deixa o render mais lento.
