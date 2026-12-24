#!/usr/bin/env python3
"""3D sem Blender: abre uma página three.js e grava a sequência para o film.html.
tres.py cena3d.html r/mundo --dur 7 [--fps 30] [--so 0.5,2,4] [--borrao 3.3-4.1]
A página define window.quadro=t=>{...} (pode devolver marcas {nome:[x,y,tamanho]}) e window.pronto=true. As marcas vão para marcas.js.
JPEG (padrão): leia no filme com clip('r/mundo'). --png (fundo transparente): leia com frames('r/mundo').
Requer Playwright com Chromium e o pacote npm three na pasta do filme. Não precisa de placa de vídeo."""

import argparse, asyncio, base64, json, os, pathlib, time
from playwright.async_api import async_playwright

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
a.add_argument('html')
a.add_argument('sai')
a.add_argument('--dur', type=float, default=5)
a.add_argument('--ini', type=float, default=0)
a.add_argument('--fps', type=int, default=30)
a.add_argument('--so', help='instantes separados por vírgula, para conferir antes')
a.add_argument('--borrao', default='', help='trechos com borrão real de movimento, ex.: 3.3-4.1,5.3-6.1 (8 instantes por quadro)')
a.add_argument('--png', action='store_true', help='com transparência; sem isso grava JPEG, mais leve')
A = a.parse_args()
ARGS = ['--allow-file-access-from-files', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
T = [float(x) for x in A.so.split(',')] if A.so else [A.ini + i / A.fps for i in range(round(A.dur * A.fps))]
BORRAO = [tuple(map(float, x.split('-'))) for x in A.borrao.split(',') if x]
D = pathlib.Path(A.sai)
D.mkdir(parents=True, exist_ok=True)
EXT, TIPO, CASAS = ('png', "'image/png'", 4) if A.png else ('jpg', "'image/jpeg',.93", 5)


async def main():
    marcas, erros, feito = {}, [], [0]
    async with async_playwright() as p:
        async def lote(k, n):
            b = await p.chromium.launch(args=ARGS)  # um navegador por lote: cada um usa seu núcleo
            g = await b.new_page()
            g.on('pageerror', lambda e: erros.append(str(e)))
            g.on('console', lambda m: erros.append(m.text) if m.type == 'error' else None)
            await g.goto(pathlib.Path(A.html).resolve().as_uri())
            try:
                await g.wait_for_function('window.pronto', timeout=60000)
            except Exception:
                raise SystemExit('A cena não ficou pronta: ' + ' | '.join(erros[:4]))
            for i in range(k, len(T), n):
                n8 = 8 if any(a <= T[i] <= b for a, b in BORRAO) else 1
                m, u = await g.evaluate(
                    f"""(()=>{{const c=document.querySelector('canvas'),n={n8};let m=quadro({T[i]});if(n<2)return [m||null,c.toDataURL({TIPO})];
const s=document.createElement('canvas');s.width=c.width;s.height=c.height;const x=s.getContext('2d');
for(let k=0;k<n;k++){{quadro({T[i]}+(k/n)*{0.5 / A.fps});x.globalAlpha=1/(k+1);x.drawImage(c,0,0)}}return [m||null,s.toDataURL({TIPO})]}})()"""
                )
                (D / f'{i:0{CASAS}d}.{EXT}').write_bytes(base64.b64decode(u.split(',')[1]))
                if m:
                    marcas[i] = m
                feito[0] += 1
            await b.close()

        t0 = time.time()
        n = max(1, min(4, os.cpu_count() or 1)) if len(T) > 8 else 1
        await asyncio.gather(*(lote(k, n) for k in range(n)))
    if not A.so:
        (D / 'info.json').write_text(json.dumps({'n': len(T), 'fps': A.fps, 'ini': 0, 'dur': len(T) / A.fps}))
    if marcas:
        nome = D.name.replace('-', '_').upper()
        (D / 'marcas.js').write_text(f'const MARCAS_{nome}=' + json.dumps([{k: [round(x, 1) for x in v] for k, v in marcas[i].items()} for i in sorted(marcas)], separators=(',', ':')) + ';')
    print(f'{len(T)} quadros em {time.time() - t0:.0f}s -> {D}/' + (f' | erros: {erros[:2]}' if erros else ''))


asyncio.run(main())
