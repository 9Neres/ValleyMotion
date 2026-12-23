#!/usr/bin/env python3
"""clipe.py — traz vídeo filmado ou gravação de tela para o film.html.
clipe.py ver bruto.mp4 folha.png [--cada 2]            folha com quadros e tempo, mais a lista de trocas de plano: use para escolher os trechos
clipe.py cortar bruto.mp4 v/cena1 --de 3.2 --ate 6 [--vel 1] [--fps 30]     trecho em quadros, para clip('v/cena1'); grava também v/cena1/som.wav
clipe.py cortar bruto.mp4 v/fala --mapa voz.mapa.json --vel 1.1             mesmos cortes que o voz.py cortar fez na fala: imagem e voz continuam juntas (use a mesma --vel)
--lado 1920  maior lado do quadro (não amplia além do original)"""

import argparse, json, pathlib, re, shutil, subprocess, sys

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
s = a.add_subparsers(dest='c', required=True)
q = s.add_parser('ver')
q.add_argument('ent')
q.add_argument('sai')
q.add_argument('--cada', type=float, default=2)
q = s.add_parser('cortar')
q.add_argument('ent')
q.add_argument('sai')
q.add_argument('--de', type=float, default=0)
q.add_argument('--ate', type=float)
q.add_argument('--mapa')
q.add_argument('--vel', type=float, default=1)
q.add_argument('--fps', type=int, default=30)
q.add_argument('--lado', type=int, default=1920)
A = a.parse_args()
FF = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
p = subprocess.run(
    ['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', A.ent],
    capture_output=True,
    text=True,
)
if p.returncode:
    sys.exit(f'Não consegui abrir {A.ent}: {p.stderr.strip()}')
J = json.loads(p.stdout)
V = next((x for x in J['streams'] if x['codec_type'] == 'video'), None) or sys.exit(
    'O arquivo não tem imagem'
)
D = float(J['format']['duration'])
som = any(x['codec_type'] == 'audio' for x in J['streams'])
# HDR de celular (HLG/PQ) fica lavado se for lido como SDR
hdr = ''
if V.get('color_transfer') in ('arib-std-b67', 'smpte2084'):
    if (
        ' zscale '
        in subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
    ):
        hdr = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,'
    else:
        print('Aviso: vídeo HDR e este FFmpeg não tem zscale; confira a cor')
if A.c == 'ver':
    n = max(1, int(D / A.cada + 0.999))
    c = min(6, n)
    tmp = pathlib.Path(A.sai)
    subprocess.run(
        FF
        + [
            '-i',
            A.ent,
            '-vf',
            f"{hdr}fps=1/{A.cada}:round=up:start_time=0,scale=300:-2,drawtext=text='%{{pts\\:hms}}':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@.6:boxborderw=5,tile={c}x{-(-n//c)}:padding=4",
            '-frames:v',
            '1',
            str(tmp),
        ],
        check=True,
    )
    r = subprocess.run(
        [
            'ffmpeg',
            '-hide_banner',
            '-i',
            A.ent,
            '-vf',
            "select='gt(scene,0.3)',showinfo",
            '-an',
            '-f',
            'null',
            '-',
        ],
        capture_output=True,
        text=True,
    ).stderr
    t = [round(float(x), 2) for x in re.findall(r'pts_time:([\d.]+)', r)]
    print(
        f"{A.sai}\n{D:.1f}s, {V['width']}x{V['height']}, {V['avg_frame_rate']} qps, som: {'sim' if som else 'não'}, trocas de plano: {t or 'nenhuma'}"
    )
    sys.exit()
if A.mapa:
    M = json.loads(pathlib.Path(A.mapa).read_text())
    T = [(m['de'], m['novo']) for m in M] + [(None, M[-1]['novo'] + (M[-1]['ate'] - M[-1]['de']) / A.vel)]
else:
    ate = min(A.ate or D, D)
    if ate <= A.de:
        sys.exit(f'Trecho vazio: o vídeo tem {D:.1f}s')
    T = [(A.de, 0), (None, (ate - A.de) / A.vel)]
O = pathlib.Path(A.sai)
if O.exists():
    if any(f.suffix not in ('.jpg', '.json', '.wav') for f in O.iterdir()):
        sys.exit(f'{O} tem outros arquivos: escolha uma pasta nova')
    shutil.rmtree(O)
O.mkdir(parents=True)
n = 0
f = lambda i: O / f'{i:05d}.jpg'
for (de, ini), (_, fim) in zip(T, T[1:]):
    k = round(fim * A.fps) - n
    if k <= 0:
        continue
    # o quadro n mostra o instante n/fps do filme, já descontado o arredondamento do corte
    x = max(0, de + (n / A.fps - ini) * A.vel)
    subprocess.run(
        FF
        + [
            '-ss',
            f'{x:.4f}',
            '-i',
            A.ent,
            '-an',
            '-vf',
            f"{hdr}setpts=(PTS-STARTPTS)/{A.vel},fps={A.fps},scale='min(1,{A.lado}/max(iw,ih))*iw':-2",
            '-frames:v',
            str(k),
            '-q:v',
            '3',
            '-start_number',
            str(n),
            str(O / '%05d.jpg'),
        ],
        check=True,
    )
    g = n + k
    while n < g and f(n).exists():
        n += 1
    if n == 0:
        sys.exit('Nenhum quadro nesse trecho')
    while n < g:
        shutil.copy(f(n - 1), f(n))
        n += 1  # fim do arquivo: segura o último quadro
if som and not A.mapa:
    subprocess.run(
        FF
        + [
            '-ss',
            str(A.de),
            '-t',
            str(ate - A.de),
            '-i',
            A.ent,
            '-vn',
            '-af',
            f'atempo={min(max(A.vel,.5),2)}' if A.vel != 1 else 'anull',
            '-ar',
            '48000',
            '-ac',
            '2',
            str(O / 'som.wav'),
        ],
        check=True,
    )
(O / 'info.json').write_text(json.dumps({'n': n, 'fps': A.fps, 'dur': round(n / A.fps, 3)}))
print(f'{O}: {n} quadros, {n/A.fps:.2f}s')
