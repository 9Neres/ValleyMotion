#!/usr/bin/env python3
"""render.py filme.html saida.mp4 [--stills 0.5,1.2] [--workers 2] [--music trilha] [--no-base]
render.py filme.html novo.mp4 --som-em filme.mp4   refaz só o som sobre o vídeo já renderizado (segundos)
A página expõe window.FILM={w,h,fps,duration,bpm,cues:[...],mute:[[de,ate]],seek(t)}. Cues: ver sound.py.
FILM.borrao=[[de,ate],...] liga o obturador nesses trechos: cada quadro vira a média de --obturador instantes (borrão real de movimento)."""

import argparse, asyncio, json, os, re, subprocess, sys, tempfile, pathlib, glob
from playwright.async_api import async_playwright

a = argparse.ArgumentParser()
a.add_argument('html')
a.add_argument('out')
a.add_argument('--stills')
a.add_argument('--workers', type=int, default=2)
a.add_argument('--music', help='trilha pronta; sem isso, usa a base sintetizada')
a.add_argument('--no-base', action='store_true', help='só SFX, sem base')
a.add_argument('--obturador', type=int, default=8, help='instantes por quadro nos trechos de FILM.borrao; 1 desliga')
a.add_argument('--som-em', help='mp4 já renderizado: troca só o áudio')
A = a.parse_args()
H = pathlib.Path(A.html).resolve()
D = pathlib.Path(tempfile.mkdtemp())


async def boot(b):
    p = await b.new_page(viewport={'width': 1920, 'height': 1080})
    errs = []
    p.on('pageerror', lambda e: errs.append(str(e)))
    p.on(
        'requestfailed', lambda r: None if r.url.endswith('/info.json') else errs.append('falhou: ' + r.url)
    )  # sem info.json: frames() usa o fallback 2D
    await p.goto(H.as_uri())
    await p.evaluate('document.fonts.ready')
    if errs or not await p.evaluate('!!window.FILM'):
        sys.exit('Erro na página: ' + '; '.join(errs or ['sem window.FILM']))
    await p.evaluate('Promise.resolve(FILM.ready).then(()=>0)')  # imagens e sequências 3D carregadas
    F = await p.evaluate(
        '({w:FILM.w,h:FILM.h,fps:FILM.fps||30,duration:FILM.duration,bpm:FILM.bpm||120,cues:FILM.cues||[],mute:FILM.mute||[],borrao:FILM.borrao||[]})'
    )
    await p.set_viewport_size({'width': F['w'], 'height': F['h']})
    return p, F, errs


async def shot(p, t, f, abre=0):
    if abre:  # obturador de 180 graus: vários instantes dentro de meio quadro, somados
        n = A.obturador
        for j in range(n):
            await shot(p, max(0, t + abre * (j / n - 0.5)), f.with_name(f'{f.stem}_{j:02d}.jpg'))
        q = await asyncio.create_subprocess_exec(
            *['ffmpeg', '-y', '-loglevel', 'error', '-i', str(f.with_name(f.stem + '_%02d.jpg'))],
            *['-vf', f'tmix=frames={n},select=eq(n\\,{n - 1})', '-frames:v', '1', '-q:v', '2', str(f)],
        )
        if await q.wait():
            sys.exit('Falhou ao somar os instantes do obturador')
        for j in range(n):
            f.with_name(f'{f.stem}_{j:02d}.jpg').unlink()
        return
    await p.evaluate(
        'async t=>{await FILM.seek(t);while(window.esperaClipes&&await esperaClipes())await FILM.seek(t)}', t
    )  # repete quando falta quadro de vídeo
    await p.screenshot(path=str(f), type='jpeg', quality=93)


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=['--allow-file-access-from-files'])
        p, F, errs = await boot(b)
        if A.som_em:
            pass
        elif A.stills:
            for i, t in enumerate(map(float, A.stills.split(','))):
                rapido = A.obturador > 1 and any(a <= t < b for a, b in F['borrao'])
                await shot(p, t, D / f'{i:05d}.jpg', 0.5 / F['fps'] if rapido else 0)
        else:
            n = round(F['duration'] * F['fps'])
            ps = [(p, errs)] + [(lambda r: (r[0], r[2]))(await boot(b)) for _ in range(A.workers - 1)]

            async def run(k):
                for i in range(k, n, A.workers):
                    t = i / F['fps']
                    rapido = A.obturador > 1 and any(a <= t < b for a, b in F['borrao'])
                    await shot(ps[k][0], t, D / f'{i:05d}.jpg', 0.5 / F['fps'] if rapido else 0)

            await asyncio.gather(*[run(k) for k in range(A.workers)])
        if errs:
            sys.exit('Erro na página: ' + '; '.join(errs))
        return F


F = asyncio.run(main())
ff = ['ffmpeg', '-y', '-loglevel', 'error']
if A.stills and not A.som_em:
    n = len(glob.glob(str(D / '*.jpg')))
    c = 4 if n > 4 else n
    subprocess.run(
        ff
        + [
            '-i',
            str(D / '%05d.jpg'),
            '-vf',
            f'scale=480:-1,tile={c}x{-(-n//c)}:padding=4',
            '-frames:v',
            '1',
            A.out,
        ],
        check=True,
    )
else:
    (D / 'film.json').write_text(json.dumps(F))
    m = (['--music', A.music] if A.music else []) + (['--no-base'] if A.no_base else [])
    subprocess.run(
        [
            sys.executable,
            str(pathlib.Path(__file__).with_name('sound.py')),
            str(D / 'film.json'),
            str(D / 'a.wav'),
            '--dir',
            str(H.parent),
        ]
        + m,
        check=True,
    )
    # Ganho único até -14 LUFS + limitador: o loudnorm dinâmico achataria o contraste entre silêncio e impacto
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
    g = -14 - lufs(D / 'a.wav')
    lim = (
        lambda g: f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:level=disabled:attack=2:release=60,aresample=48000'
    )
    subprocess.run(ff + ['-i', str(D / 'a.wav'), '-af', lim(g), str(D / 'b.wav')], check=True)
    g += min(3, max(0, -14 - lufs(D / 'b.wav')))
    v = ['-i', A.som_em] if A.som_em else ['-framerate', str(F['fps']), '-i', str(D / '%05d.jpg')]
    enc = (
        ['-c:v', 'copy']
        if A.som_em
        else ['-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p']
    )
    subprocess.run(
        ff
        + v
        + ['-i', str(D / 'a.wav'), '-map', '0:v', '-map', '1:a', '-af', lim(g)]
        + enc
        + ['-c:a', 'aac', '-b:a', '256k', '-t', str(F['duration']), '-movflags', '+faststart', A.out],
        check=True,
    )
print(A.out)
