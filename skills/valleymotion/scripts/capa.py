#!/usr/bin/env python3
"""capa.py capa.html capa.png  Renderiza a capa 1080x1920 e grava capa-previa.png: inteira, corte 3:4 do perfil e tamanho real no celular."""

import sys, subprocess, pathlib
from playwright.sync_api import sync_playwright

H, O = map(pathlib.Path, sys.argv[1:3])
with sync_playwright() as p:
    b = p.chromium.launch(args=['--allow-file-access-from-files'])
    g = b.new_page(viewport={'width': 1080, 'height': 1920})
    er = []
    g.on('pageerror', lambda e: er.append(str(e)))
    g.on('requestfailed', lambda r: er.append('falhou: ' + r.url))
    g.goto(H.resolve().as_uri())
    g.evaluate('document.fonts.ready.then(()=>0)')
    g.wait_for_timeout(300)
    g.screenshot(path=str(O))
    b.close()
if er:
    sys.exit('Erro na página: ' + '; '.join(er))
P = O.with_name(O.stem + '-previa.png')
subprocess.run(
    [
        'ffmpeg',
        '-y',
        '-loglevel',
        'error',
        '-i',
        str(O),
        '-filter_complex',
        '[0]split=3[a][b][c];[a]scale=540:960,pad=960:960:0:0:white[a];[b]crop=1080:1440:0:240,scale=360:480[b];[c]crop=1080:1440:0:240,scale=130:-1[c];[a][b]overlay=570:20[d];[d][c]overlay=570:530',
        '-frames:v',
        '1',
        str(P),
    ],
    check=True,
)
print(O, P)
