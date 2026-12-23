#!/usr/bin/env python3
"""Locução para o filme: limpa a gravação, corta respiros, mede palavras e mixa.
voz.py limpar gravacao.m4a limpa.wav [--eco 8] [--denoiser CAMINHO]   tira ruído e eco sem mudar a duração; usa o deep-filter se já estiver instalado
voz.py cortar gravacao.m4a voz.wav [--vel 1.1] [--limiar -41] [--pausa .12]
voz.py palavras voz.wav palavras.json --modelo PASTA   (grava também dados.js com W e VOZ; sherpa-onnx, modelo transducer NeMo com pontuação)
voz.py tratar voz.wav tratada.wav [--estilo claro|perto|natural] [--ruido 0]     som de locução próxima: clareia, segura o "s" e nivela
voz.py mixar filme.mp4 voz.wav final.mp4 [--musica trilha.wav] [--fundo .45] [--abaixa 16] [--sfx .5]
   com --musica: a voz fica na frente; trilha e efeitos abrem espaço para ela e só sobem nas pausas de 0,6 s ou mais"""

import argparse, json, os, shutil, subprocess, sys, tempfile, wave, pathlib, glob
import numpy as np

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
s = a.add_subparsers(dest='c', required=True)
q = s.add_parser('limpar')
q.add_argument('ent')
q.add_argument('sai')
q.add_argument('--eco', type=float, default=8, help='quanto a cauda do eco pode baixar, em dB; 0 desliga')
q.add_argument('--denoiser', help='executável deep-filter; sem isso, procura em DEEP_FILTER e no PATH')
q = s.add_parser('cortar')
q.add_argument('ent')
q.add_argument('sai')
q.add_argument('--vel', type=float, default=1.1)
q.add_argument('--limiar', type=float, default=-41)
q.add_argument('--pausa', type=float, default=0.12)
q = s.add_parser('palavras')
q.add_argument('ent')
q.add_argument('sai')
q.add_argument('--modelo', required=True)
q = s.add_parser('mixar')
q.add_argument('video')
q.add_argument('voz')
q.add_argument('sai')
q.add_argument('--fundo', type=float, default=0.45)
q.add_argument('--musica')
q.add_argument('--abaixa', type=float, default=16)
q.add_argument('--sfx', type=float, default=0.5)
q = s.add_parser('tratar')
q.add_argument('ent')
q.add_argument('sai')
q.add_argument('--estilo', choices=['claro', 'perto', 'natural'], default='claro')
q.add_argument('--ruido', type=float, default=0, help='redução extra, só se a gravação não passou pelo limpar')
A = a.parse_args()
T = pathlib.Path(tempfile.mkdtemp())
ff = lambda *x: subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, x)], check=True)


def ler(f, sr):
    ff('-i', f, '-ar', sr, '-ac', 1, '-af', 'highpass=f=75', T / 'i.wav')
    w = wave.open(str(T / 'i.wav'))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0


dur = lambda f: float(
    subprocess.run(
        ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
        capture_output=True,
        text=True,
    ).stdout
)


def gravar(x, f, sr=48000):
    x = np.atleast_2d(x.T).T
    w = wave.open(str(f), 'wb')
    w.setparams((x.shape[1], 2, sr, 0, 'NONE', ''))
    w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    w.close()


def tirar_eco(x, sr, piso, n=2048):
    """Estima a cauda da sala pelo que soou 50 ms antes e atenua só ela, até `piso` dB."""
    passo = n // 4
    j = np.sin(np.pi * np.arange(n) / n) ** 2
    y = np.concatenate([np.zeros(n), x, np.zeros(2 * n)])
    q = (len(y) - n) // passo + 1
    Z = np.stack([np.fft.rfft(y[i * passo : i * passo + n] * j) for i in range(q)])
    pot = np.abs(Z) ** 2
    suave = pot.copy()
    for i in range(1, q):
        suave[i] = 0.72 * suave[i - 1] + 0.28 * pot[i]
    rt = np.interp(np.fft.rfftfreq(n, 1 / sr), [0, 300, 1000, 4000, 24000], [0.42, 0.40, 0.36, 0.30, 0.22])
    d = round(0.05 * sr / passo)
    cauda = np.zeros_like(pot)
    cauda[d:] = suave[:-d] * np.exp(-6 * np.log(10) / rt * 0.05)
    ganho = np.sqrt(np.clip(1 - cauda / np.maximum(pot, 1e-12), 10 ** (-piso / 10), 1))
    for eixo, r in ((0, 1), (1, 2)):  # sem isso, a atenuação borbulha
        largo = np.pad(ganho, [(r, r) if e == eixo else (0, 0) for e in (0, 1)], 'edge')
        ganho = sum(np.take(largo, range(k, k + ganho.shape[eixo]), eixo) for k in range(2 * r + 1)) / (2 * r + 1)
    out, peso = np.zeros(len(y)), np.zeros(len(y))
    for i in range(q):
        p = slice(i * passo, i * passo + n)
        out[p] += np.fft.irfft(Z[i] * ganho[i], n) * j
        peso[p] += j**2
    return (out / np.maximum(peso, 1e-6))[n : n + len(x)]


if A.c == 'limpar':
    SR = 48000
    ff('-i', A.ent, '-vn', '-ac', 1, '-ar', SR, T / 'voz.wav')
    dn = A.denoiser or os.environ.get('DEEP_FILTER') or shutil.which('deep-filter')
    if dn:
        if not shutil.which(dn):
            sys.exit(f'Denoiser não encontrado: {dn}')
        r = subprocess.run([dn, '-D', '-o', str(T / 'dn'), str(T / 'voz.wav')], capture_output=True, text=True)
        limpa = T / 'dn/voz.wav'
        if r.returncode or not limpa.exists():
            sys.exit('O deep-filter falhou: ' + (r.stderr or r.stdout)[-400:])
        como = 'deep-filter'
    else:
        limpa = T / 'simples.wav'
        ff('-i', T / 'voz.wav', '-af', 'afftdn=nr=8:nf=-50', limpa)
        como = 'filtro simples do FFmpeg (sem deep-filter instalado)'
    abrir = lambda f: np.frombuffer(wave.open(str(f)).readframes(-1), np.int16) / 32768.0
    n = len(abrir(T / 'voz.wav'))
    x = abrir(limpa)[:n]
    x = np.pad(x, (0, n - len(x)))  # o deep-filter come alguns milissegundos do fim
    if A.eco > 0:
        x = tirar_eco(x, SR, A.eco)
    gravar(x, A.sai)
    print(f'{A.sai}: ruído com {como}; ' + (f'eco até -{A.eco:g} dB' if A.eco > 0 else 'eco intacto'))
elif A.c == 'cortar':
    SR = 48000
    x = ler(A.ent, SR)
    h = 480
    n = len(x) // h
    on = 20 * np.log10(np.sqrt((x[: n * h].reshape(n, h) ** 2).mean(1)) + 1e-6) > A.limiar

    def trechos():
        i = 0
        while i < n:
            j = i
            while j < n and on[j] == on[i]:
                j += 1
            yield bool(on[i]), i, j
            i = j

    for v, i, j in list(trechos()):
        if not v and j - i < 10:
            on[i:j] = True  # oclusão dentro da palavra não é pausa
    for v, i, j in list(trechos()):
        if v and j - i < 9:
            on[i:j] = False  # estalo de boca
    sp = [(i / 100, j / 100) for v, i, j in trechos() if v]
    if not sp:
        sys.exit('Nenhuma fala acima do limiar: tente --limiar -50')
    out = np.zeros(0)
    X = int(0.008 * SR)
    r = np.linspace(0, 1, X)
    m = []
    for k, (i, j) in enumerate(sp):
        ga = i - sp[k - 1][1] if k else 9
        gb = sp[k + 1][0] - j if k + 1 < len(sp) else 9
        i, j = max(0, i - min(0.035, ga / 2)), j + min(A.pausa if gb > 0.4 else 0.05, gb / 2)
        c = x[int(i * SR) : int(j * SR)].copy()
        c[:X] *= r
        c[-X:] *= r[::-1]
        p = max(0, len(out) - X)
        m.append({'de': round(i, 3), 'ate': round(j, 3), 'novo': round(p / SR / A.vel, 3)})
        o = np.zeros(p + len(c))
        o[: len(out)] = out
        o[p:] += c
        out = o
    w = wave.open(str(T / 'c.wav'), 'wb')
    w.setparams((1, 2, SR, 0, 'NONE', ''))
    w.writeframes((np.clip(out, -1, 1) * 32767).astype('<i2').tobytes())
    w.close()
    ff(
        '-i',
        T / 'c.wav',
        '-af',
        f'atempo={A.vel},acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5,loudnorm=I=-15:TP=-1.5:LRA=7',
        '-ar',
        SR,
        A.sai,
    )
    pathlib.Path(A.sai).with_suffix('.mapa.json').write_text(json.dumps(m))
    print(f'{dur(A.ent):.1f}s -> {dur(A.sai):.1f}s, {len(sp)} trechos')
elif A.c == 'palavras':
    try:
        import sherpa_onnx
    except ImportError:
        sys.exit('Falta sherpa-onnx: pip install sherpa-onnx')
    d = next(iter(glob.glob(A.modelo + '/**/tokens.txt', recursive=True)), None) or sys.exit(
        'tokens.txt não encontrado em ' + A.modelo
    )
    d = pathlib.Path(d).parent
    f = lambda k: str(next(iter(sorted(d.glob(k + '*.onnx')))))
    R = sherpa_onnx.OfflineRecognizer.from_transducer(
        encoder=f('encoder'),
        decoder=f('decoder'),
        joiner=f('joiner'),
        tokens=str(d / 'tokens.txt'),
        model_type='nemo_transducer',
        num_threads=2,
    )
    x = ler(A.ent, 16000).astype(np.float32)
    W = []
    p = 0
    while p < len(x):
        fim = min(len(x), p + 20 * 16000)
        if fim < len(x):  # quebra no ponto mais quieto dos últimos 4 s
            z = x[fim - 64000 : fim]
            e = np.convolve(z**2, np.ones(1600), 'valid')
            fim = fim - 64000 + int(e.argmin()) + 800
        st = R.create_stream()
        st.accept_waveform(16000, np.concatenate([x[p:fim], np.zeros(8000, np.float32)]))
        R.decode_stream(st)
        novo = True
        for k, t in zip(st.result.tokens, st.result.timestamps):
            if novo or k[:1] in ' ▁':
                W.append([round(p / 16000 + t, 2), k.strip(' ▁')])
            else:
                W[-1][1] += k
            novo = False
        p = fim
    pathlib.Path(A.sai).write_text(json.dumps(W, ensure_ascii=False))
    y = ler(A.ent, 48000)
    n = len(y) // 800
    e = np.sqrt((y[: n * 800].reshape(n, 800) ** 2).mean(1))
    e = np.convolve(e / (e.max() + 1e-9), np.ones(3) / 3, 'same')
    pathlib.Path(A.sai).with_name('dados.js').write_text(
        'const VOZ='
        + json.dumps([round(float(q), 3) for q in e])
        + ';const W='
        + json.dumps(W, ensure_ascii=False)
        + ';'
    )  # para o film.html
    print(' '.join(f'{w}@{t}' for t, w in W))
elif A.c == 'tratar':
    # claro: tira o grave que abafa e abre 2-4 kHz, onde a fala se entende. perto: encorpa voz fina. natural: quase nada.
    eq = {
        'claro': 'equalizer=f=150:t=q:w=1:g=-2.5,equalizer=f=320:t=q:w=1:g=-4,equalizer=f=600:t=q:w=1.2:g=-2,equalizer=f=2200:t=q:w=1:g=4,equalizer=f=3800:t=q:w=1:g=5,highshelf=f=8500:g=4',
        'perto': 'equalizer=f=220:t=q:w=1:g=2,equalizer=f=430:t=q:w=1.2:g=-1.5,equalizer=f=3300:t=q:w=1:g=2.5,highshelf=f=9500:g=-2.5',
        'natural': 'equalizer=f=300:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1:g=1.5',
    }[A.estilo]
    sibilo = 0.55 if A.estilo == 'claro' else 0.35  # mais agudo pede mais controle do "s"
    ff(
        '-i',
        A.ent,
        '-af',
        f'aformat=channel_layouts=mono,highpass=f=80:p=2,'
        + (f'afftdn=nr={A.ruido}:nf=-45,' if A.ruido > 0 else '')
        + eq
        + f',deesser=i={sibilo}:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=3:attack=6:release=110:makeup=2,acompressor=threshold=-12dB:ratio=6:attack=2:release=60,loudnorm=I=-16:TP=-1.5:LRA=5',
        '-ar',
        48000,
        A.sai,
    )
    print(A.sai)
elif A.musica:
    import re

    d = dur(A.video)
    SR = 48000
    N = int(d * SR)

    def st(f):
        r = subprocess.run(
            ['ffmpeg', '-loglevel', 'error', '-i', str(f), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
            capture_output=True,
        ).stdout
        x = np.frombuffer(r, np.float32).reshape(-1, 2).astype(float)[:N]
        o = np.zeros((N, 2))
        o[: len(x)] = x
        return o

    lufs = lambda f: float(
        re.findall(
            r'I:\s+(-?[\d.]+) LUFS',
            subprocess.run(
                ['ffmpeg', '-hide_banner', '-i', str(f), '-af', 'ebur128', '-f', 'null', '-'],
                capture_output=True,
                text=True,
            ).stderr,
        )[-1]
    )
    niv = lambda x, f, alvo: x * 10 ** ((alvo - lufs(f)) / 20)
    v = niv(st(A.voz), A.voz, -16)
    m = niv(st(A.musica), A.musica, -15.5)
    fx = st(A.video) * A.sfx
    h = 480
    n = N // h
    e = np.sqrt((v[: n * h].mean(1).reshape(n, h) ** 2).mean(1))
    on = e > 10 ** (-42 / 20)
    g = np.ones(n)
    i = 0
    while i < n:  # presença de voz com pausas curtas preenchidas
        j = i
        while j < n and on[j] == on[i]:
            j += 1
        if on[i] or j - i < 60:
            g[i:j] = 0
        i = j
    k = np.concatenate([np.linspace(0, 1, 40), np.linspace(1, 0, 25)])
    k /= k.sum()
    g = np.clip(np.convolve(np.pad(g, 40, 'edge'), k, 'same')[40:-40], 0, 1)
    fala = 1 - np.interp(np.arange(N), np.arange(n) * h, g)[:, None]
    fq = np.fft.rfftfreq(N, 1 / SR)
    lado = lambda c, s: 1 / (1 + (np.maximum(fq, 1) / c) ** (4 * s))
    faixa = (lado(900, -1) * lado(4500, 1))[:, None]  # 900-4500 Hz: onde a fala se entende
    na_faixa = lambda x: np.fft.irfft(np.fft.rfft(x, axis=0) * faixa, N, axis=0)

    def fundo(x, db, buraco):  # sob a fala: mais baixo e com um vão na faixa dela
        return (x - na_faixa(x) * fala * buraco) * 10 ** (-db * fala / 20)

    m = fundo(m, A.abaixa, 0.6)
    fx = fundo(fx, 5, 0.45)
    pico = np.abs(fx).max(1)
    fx *= np.minimum(1, (0.16 + (pico - 0.16) * 0.3) / np.maximum(pico, 1e-9))[:, None]  # impacto não encobre palavra
    y = v + m + fx
    sob = fala[:, 0] > 0.95
    if sob.any():
        nivel = lambda x: 10 * np.log10((x[sob] ** 2).mean() + 1e-12)
        folga = nivel(v) - nivel(m + fx)
        aviso = '' if folga >= 9 else '  ATENÇÃO: suba --abaixa ou baixe --sfx'
        print(f'voz {folga:.0f} dB acima do fundo (alvo: 10 ou mais){aviso}')
    y /= max(1, np.abs(y).max())
    w = wave.open(str(T / 'm.wav'), 'wb')
    w.setparams((2, 2, SR, 0, 'NONE', ''))
    w.writeframes((y * 32767).astype('<i2').tobytes())
    w.close()
    q = -14 - lufs(T / 'm.wav')
    ff(
        '-i',
        A.video,
        '-i',
        T / 'm.wav',
        '-map',
        '0:v',
        '-map',
        '1:a',
        '-c:v',
        'copy',
        '-af',
        f'volume={q:.2f}dB,aresample=192000,alimiter=limit=0.82:level=disabled:attack=2:release=80,aresample=48000',
        '-c:a',
        'aac',
        '-b:a',
        '256k',
        '-t',
        d,
        '-movflags',
        '+faststart',
        A.sai,
    )
    print(A.sai)
else:
    d = dur(A.video)
    ff(
        '-i',
        A.video,
        '-i',
        A.voz,
        '-filter_complex',
        f'[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur={d},asplit[v][k];[0:a]volume={A.fundo}[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=15:release=220[b];[v][b]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=48000[a]',
        '-map',
        '0:v',
        '-map',
        '[a]',
        '-c:v',
        'copy',
        '-c:a',
        'aac',
        '-b:a',
        '256k',
        '-t',
        d,
        '-movflags',
        '+faststart',
        A.sai,
    )
    print(A.sai)
