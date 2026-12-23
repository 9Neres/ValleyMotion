#!/usr/bin/env python3
"""trilha.py saida.wav --dur 30 [--estilo cinema|pulso|batida] [--bpm N] [--tom -2] [--cresce 18.2-21,25-30] [--silencio 3.1-3.6]
Trilha original, sem direitos de terceiros, feita para ficar atrás de uma voz.
cinema: drone, acordes longos, piano esparso; no 'cresce' entram coro, cordas e percussão grave (história, produto, emoção)
pulso:  bumbo macio em toda batida, acorde quente e dedilhado abafado (tutorial, bastidor, narrativa rápida)
batida: bumbo e baixo juntos, palma no 2 e 4, chimbal (lançamento sem voz, app, esporte)
Os trechos em 'cresce' ficam cerca de 6 dB acima do resto. Ponha-os onde a voz para."""

import argparse, numpy as np
from sound import SR, TAU, osc, bp, norm, sat, reverb, save, add

rng = np.random.default_rng(11)
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def env(d, a, r):
    t = T(d)
    return np.minimum(1, t / a) * np.minimum(1, np.maximum(0, d - t) / r)


def pad(f, d, a=1.2, r=1.4, cut=1400, n=7):  # serra desafinada e filtrada: corda/sintetizador quente
    t = T(d)
    o = np.zeros((len(t), 2))
    for i in range(n):
        x = sum(
            np.sin(TAU * f * (1 + (i - n // 2) * 0.0021) * h * t + rng.random() * 7)
            / h
            * np.exp(-((f * h / cut) ** 1.5))
            for h in range(1, 9)
        )
        p = i / (n - 1)
        o[:, 0] += x * np.cos(p * np.pi / 2)
        o[:, 1] += x * np.sin(p * np.pi / 2)
    return o / n * env(d, a, r)[:, None]


def coro(f, d):  # "ah": formantes fixos, vibrato lento
    t = T(d)
    o = np.zeros((len(t), 2))
    N = int(4200 / f)
    for i in range(6):
        ph = (
            TAU
            * np.cumsum(f * (1 + 0.0035 * np.sin(TAU * (4.6 + 0.25 * i) * t + i) + (i - 2.5) * 0.0016))
            / SR
        )
        x = 0
        for h in range(1, min(N, 28)):
            q = f * h
            x = x + np.sin(h * ph + i) * sum(
                g * np.exp(-(((q - c) / w) ** 2))
                for c, w, g in ((700, 170, 1), (1150, 200, 0.5), (2700, 350, 0.18))
            )
        o[:, i % 2] += x
    return o / 3 * env(d, 0.5, 0.7)[:, None]


def piano(f, v=1, d=3.2):
    t = T(d)
    return (
        v
        * sum(
            np.sin(TAU * f * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * (1.1 + 0.75 * h)) / h**1.5
            for h in range(1, 8)
        )
        * np.minimum(1, t * 350)
    )


def dedo(f, v=1):
    t = T(0.7)
    return (
        v
        * (np.sin(TAU * f * t) + 0.35 * np.sin(TAU * 2 * f * t) * np.exp(-t * 14))
        * np.exp(-t * 7)
        * np.minimum(1, t * 300)
    )


def bumbo(f=46, q=20, d=0.42):
    t = T(d)
    return sat(osc(f + 210 * np.exp(-t * q * 1.6)) * np.exp(-t * 8), 1.7)


def tambor():
    t = T(1.6)
    return sat(osc(44 + 60 * np.exp(-t * 16)) * np.exp(-t * 3.2), 2.4) + 0.25 * norm(
        bp(rng.standard_normal(len(t)), 90, 900)
    ) * np.exp(-t * 11)


def palma():
    t = T(0.3)
    x = norm(bp(rng.standard_normal(len(t)), 900, 6500))
    return x * (
        np.exp(-t * 20) * 0.8
        + sum(np.exp(-np.maximum(0, t - a) * 190) * (t >= a) for a in (0, 0.011, 0.023)) * 0.5
    )


def chimbal(d=0.05):
    t = T(d)
    return norm(bp(rng.standard_normal(len(t)), 7500, 15000)) * np.exp(-t * 70)


AC = {
    'menor': [
        (-0, (0, 7, 12, 15, 19)),
        (-4, (0, 7, 12, 16, 19)),
        (3 - 12, (0, 7, 12, 16, 19)),
        (-2, (0, 7, 12, 16, 19)),
    ]
}  # i VI III VII


def put(b, x, t, g=1, pan=0):
    if x.ndim == 1:
        return add(b, x, t, g, pan)
    i = int(t * SR)
    j = max(0, -i)
    i = max(0, i)
    n = min(len(x) - j, len(b) - i)
    if n > 0:
        b[i : i + n] += x[j : j + n] * g


def faixa(s):
    return [tuple(map(float, p.split('-'))) for p in s.split(',') if p] if s else []


def curva(N, js, sobe=0.45, desce=0.8):
    t = np.arange(N) / SR
    g = np.zeros(N)
    for a, z in js:
        g = np.maximum(g, np.clip((t - a + 0.12) / sobe, 0, 1) * np.clip((z + desce * 0.5 - t) / desce, 0, 1))
    return g * g * (3 - 2 * g)


def fazer(dur, estilo='cinema', bpm=None, tom=0, cresce=(), silencio=()):
    N = int(dur * SR)
    bpm = bpm or dict(cinema=80, pulso=112, batida=111)[estilo]
    b = 60 / bpm
    R = 50 + tom
    C = AC['menor']
    L = np.zeros((N, 2))
    H = np.zeros((N, 2))
    S = np.zeros((N, 2))
    nb = int(dur / b) + 2
    bar = 4 * b if estilo != 'cinema' else 4 * b
    for i in range(int(dur / bar) + 1):
        r, iv = C[i % 4]
        t = i * bar
        d = min(bar + 1.2, dur - t + 1.2)
        root = R + r
        for k, m in enumerate(iv[:4]):
            put(
                L,
                pad(
                    hz(root + m),
                    d,
                    1.0 if estilo == 'cinema' else 0.3,
                    1.2,
                    1100 if estilo == 'cinema' else 800,
                ),
                t,
                0.16 if estilo == 'cinema' else 0.11,
            )
        put(
            L,
            osc(np.full(int(d * SR), hz(root - 12))) * env(d, 0.25, 1.0),
            t,
            0.3 if estilo == 'cinema' else 0.16,
        )
        if estilo == 'cinema':
            for k, (q, m) in enumerate(((0, 12), (1.5, 19), (2.5, 15), (3.25, 24))):
                if (i + k) % 3 != 2:
                    put(S, piano(hz(root + m), 0.8), t + q * b, 0.17, (-0.3, 0.3)[k % 2])
            for m in iv[2:]:
                put(H, coro(hz(root + m), d), t, 0.16)
            for m in iv:
                put(H, pad(hz(root + m + 12), d, 0.35, 1.0, 3200), t, 0.13)
            for q, g in ((0, 1), (1.5, 0.5), (2, 0.8), (3, 0.55), (3.5, 0.7)):
                put(H, tambor(), t + q * b, 0.42 * g)
        elif estilo == 'pulso':
            for k, (q, m) in enumerate(((0.5, 12), (1.5, 19), (2, 15), (2.75, 24), (3.5, 19))):
                put(S, dedo(hz(root + m), 0.7), t + q * b, 0.16, (-0.35, 0.35)[k % 2])
            for m in iv[2:]:
                put(H, pad(hz(root + m + 12), d, 0.2, 0.8, 2600), t, 0.14)
        else:
            for q, l in ((0, 1.4), (1.5, 0.9), (2.75, 0.9)):
                x = osc(np.full(int(l * b * SR), hz(root - 12)))
                put(L, sat(x * env(l * b, 0.006, 0.12), 1.5), t + q * b, 0.42)
            for k, (q, m) in enumerate(((0, 24), (0.75, 19), (1.5, 27), (2.5, 24), (3.25, 31))):
                put(S, dedo(hz(root + m), 0.8), t + q * b, 0.15, (-0.4, 0.4)[k % 2])
    for i in range(nb):
        t = i * b
        if estilo == 'pulso':
            put(L, bumbo(48, 16), t, 0.5)
            put(H, palma(), t, 0.16 * (i % 2))
            [put(H, chimbal(), t + q * b, 0.12, 0.3) for q in (0.5, 0.75)]
        if estilo == 'batida':
            if i % 4 in (0,):
                put(L, bumbo(), t, 0.8)
                put(L, bumbo(), t + 1.5 * b, 0.7)
                put(L, bumbo(), t + 2.75 * b, 0.7)
            if i % 2:
                put(S, palma(), t, 0.36)
            for q in (0, 0.25, 0.5, 0.75):
                put(L, chimbal(0.09 if q == 0.5 else 0.04), t + q * b, 0.09 + 0.05 * (q == 0.5), 0.25)
    g = curva(N, cresce)[:, None]
    molhado = lambda x, k: x + reverb(x, 2.6) * k
    y = molhado(L, 0.35) * (1 + 0.25 * g) + molhado(S, 0.8) + molhado(H, 0.7) * g
    z = np.ones(N)
    for a, q in silencio:
        i, j = max(0, int(a * SR)), min(N, int(q * SR))
        r = int(0.05 * SR)
        z[i:j] = 0
        z[max(0, i - r) : i] *= np.linspace(1, 0, min(r, i))
        k = min(r, N - j)
        z[j : j + k] *= np.linspace(0, 1, k)
    y *= z[:, None]
    f = min(N, int(1.6 * SR))
    y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    q = min(N, int(0.05 * SR))
    y[:q] *= np.linspace(0, 1, q)[:, None]
    return np.tanh(y / (np.percentile(np.abs(y), 99.9) * 1.35))  # folga antes da saturação: grave limpo


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    a.add_argument('sai')
    a.add_argument('--dur', type=float, required=True)
    a.add_argument('--estilo', choices=['cinema', 'pulso', 'batida'], default='cinema')
    a.add_argument('--bpm', type=float)
    a.add_argument('--tom', type=int, default=0)
    a.add_argument('--cresce', default='')
    a.add_argument('--silencio', default='')
    A = a.parse_args()
    save(fazer(A.dur, A.estilo, A.bpm, A.tom, faixa(A.cresce), faixa(A.silencio)), A.sai)
    print(A.sai)
