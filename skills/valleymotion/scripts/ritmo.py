#!/usr/bin/env python3
"""Ritmo: mede a batida de uma música e confere se um vídeo tem ritmo ou parece slide.
ritmo.py musica musica.mp3 [batidas.js]      BPM e instante de cada batida; grava const BATIDAS=[...] para o film.html
ritmo.py conferir filme.mp4 [--bpm 120] [--ini 0]   movimento, pausas, cortes e quanto do vídeo cai na batida
Requer só numpy e FFmpeg."""

import argparse, json, pathlib, subprocess, sys
import numpy as np

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
s = a.add_subparsers(dest='c', required=True)
q = s.add_parser('musica')
q.add_argument('ent')
q.add_argument('sai', nargs='?')
q.add_argument('--min', type=float, default=80)
q.add_argument('--max', type=float, default=170)
q = s.add_parser('conferir')
q.add_argument('ent')
q.add_argument('--bpm', type=float)
q.add_argument('--ini', type=float, default=0, help='instante da primeira batida')
A = a.parse_args()


def bruto(*x):
    return subprocess.run(['ffmpeg', '-loglevel', 'error', *map(str, x)], capture_output=True, check=True).stdout


def ataques(f, sr=22050, passo=256):
    """Força de ataque por janela: soma do que cresceu em cada faixa do espectro."""
    x = np.frombuffer(bruto('-i', f, '-ac', 1, '-ar', sr, '-f', 'f32le', '-'), np.float32)
    n = 1024
    if len(x) < sr:
        sys.exit('Áudio curto demais para medir a batida')
    q = (len(x) - n) // passo
    j = np.hanning(n)
    M = np.log1p(80 * np.abs(np.fft.rfft(np.stack([x[i * passo : i * passo + n] * j for i in range(q)]))))
    grave = np.maximum(0, np.diff(M[:, :9], axis=0)).sum(1) * 2.5  # bumbo pesa mais
    tudo = np.maximum(0, np.diff(M, axis=0)).sum(1)
    o = grave / (grave.max() + 1e-9) + tudo / (tudo.max() + 1e-9)
    o -= np.convolve(o, np.ones(43) / 43, 'same')
    return np.maximum(o, 0), sr / passo


def batida(o, fr, lo, hi):
    """BPM pela soma dos ataques em cada pente de batidas; devolve bpm e fase."""
    melhor = (0, 0, 0)
    t = np.arange(len(o))
    for passada in (np.arange(lo, hi, 0.5), None):
        if passada is None:
            passada = np.arange(melhor[1] - 0.6, melhor[1] + 0.6, 0.02)
        for bpm in passada:
            p = 60 / bpm * fr
            for f in np.arange(0, p, max(1, p / 24)):
                i = np.arange(f, len(o) - 2, p)
                k = i.astype(int)
                v = np.maximum(o[k], o[k + 1]).mean() * (1 - 0.12 * abs(np.log2(bpm / 120)))
                if v > melhor[0]:
                    melhor = (v, bpm, f / fr)
    return melhor[1], melhor[2]


if A.c == 'musica':
    o, fr = ataques(A.ent)
    bpm, ini = batida(o, fr, A.min, A.max)
    B = [round(ini + i * 60 / bpm, 3) for i in range(int((len(o) / fr - ini) * bpm / 60) + 1)]
    forca = [float(o[int(b * fr) : int(b * fr) + 3].max(initial=0)) for b in B]
    topo = int(np.argmax([sum(forca[i::4]) for i in range(4)]))
    print(f'{bpm:.1f} BPM, primeira batida em {ini:.2f}s, primeiro compasso em {B[topo] if topo < len(B) else ini:.2f}s, {len(B)} batidas')
    if A.sai:
        pathlib.Path(A.sai).write_text(f'const BPM={bpm:.2f},COMPASSO={topo},BATIDAS={json.dumps(B)};')
else:
    W, H, FPS = 54, 96, 30
    x = np.frombuffer(bruto('-i', A.ent, '-vf', f'fps={FPS},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'), np.uint8)
    x = x.reshape(-1, H, W).astype(np.float32)
    d = np.abs(np.diff(x, axis=0)).mean((1, 2))
    n = len(d)
    parado = d < 0.35
    # corte: salto isolado, muito maior que os vizinhos
    viz = np.array([np.median(np.r_[d[max(0, i - 4) : i], d[i + 1 : i + 5], 0.0]) for i in range(n)])
    cortes = [i for i in range(n) if d[i] > 14 and d[i] > 5 * viz[i] + 2]
    # respiro: trecho parado
    seg, i = [], 0
    while i < n:
        j = i
        while j < n and parado[j] == parado[i]:
            j += 1
        if parado[i] and j - i >= 5:
            seg.append((i / FPS, (j - i) / FPS))
        i = j
    maior = max((b for _, b in seg), default=0)
    print(f'{n / FPS:.1f}s | parado {parado.mean() * 100:.0f}% | maior pausa {maior:.1f}s | {len(cortes)} cortes secos')
    k = np.convolve(d, np.ones(FPS // 2) / (FPS // 2), 'same')[:: FPS // 2]
    print('movimento a cada 0,5 s: ' + ''.join(' ▁▂▃▄▅▆▇█'[min(8, int(v / (np.percentile(k, 95) + 1e-6) * 8))] for v in k))
    aviso = []
    if len(cortes) > 3:
        p = np.diff([0, *cortes, n]) / FPS
        if p.std() / p.mean() < 0.3:
            aviso.append('planos quase do mesmo tamanho: varie de 0,3 a 2,5 s, senão parece slide')
    if parado.mean() < 0.03 and n > 8 * FPS:
        aviso.append('nunca para: sem respiro, nada ganha destaque')
    if parado.mean() > 0.55:
        aviso.append('parado mais da metade do tempo')
    if np.percentile(k, 90) < 3 * max(np.percentile(k, 25), 0.15):
        aviso.append('intensidade igual do começo ao fim: falta contraste entre calma e pico')
    if A.bpm:
        m = np.maximum(0, np.diff(d, prepend=d[0]))
        pic = [i for i in range(2, n - 2) if m[i] > np.percentile(m, 90) and m[i] == m[i - 2 : i + 3].max()]
        meia = 30 / A.bpm
        e = [abs(((i + 1) / FPS - A.ini + meia / 2) % meia - meia / 2) for i in pic]
        na = np.mean([v <= 0.05 for v in e]) if e else 0
        acaso = min(1, 0.1 / meia)
        print(f'arrancadas na batida: {na * 100:.0f}% de {len(pic)} (ao acaso seriam {acaso * 100:.0f}%)')
        if na < acaso + 0.15:
            aviso.append('o movimento não segue a música: comece os gestos em beat(n)')
    print('\n'.join('ATENÇÃO: ' + v for v in aviso) or 'ritmo: ok')
