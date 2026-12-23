#!/usr/bin/env python3
"""Logos oficiais de apps em SVG, prontos para o filme.
logos.py supabase vercel github clickup notion gmail --sai logos     baixa e grava logos/<app>.svg
logos.py --buscar google                                             lista nomes disponíveis
Primeiro o pacote colorido @iconify-json/logos; o que faltar vem de simple-icons (uma cor). Precisa de npm."""

import argparse, json, pathlib, re, subprocess, sys

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
a.add_argument('apps', nargs='*')
a.add_argument('--sai', default='logos')
a.add_argument('--buscar')
A = a.parse_args()
if not A.apps and not A.buscar:
    a.error('diga os apps ou use --buscar')
N = pathlib.Path('node_modules')
L = N / '@iconify-json/logos/icons.json'
SI = N / 'simple-icons/icons'
if not (L.exists() and SI.exists()):
    r = subprocess.run(
        ['npm', 'i', '--no-audit', '--no-fund', '@iconify-json/logos@1.2.21', 'simple-icons@16.41.0'],
        capture_output=True,
        text=True,
    )
    if r.returncode:
        sys.exit('npm falhou: ' + r.stderr[-400:])
D = json.loads(L.read_text())
I = {
    **D['icons'],
    **{
        k: {**D['icons'][v['parent']], **v}
        for k, v in D.get('aliases', {}).items()
        if v['parent'] in D['icons']
    },
}
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
if A.buscar:
    q = slug(A.buscar)
    print('coloridos:', ', '.join(k for k in I if q in k) or '-')
    print('uma cor:', ', '.join(sorted(p.stem for p in SI.glob(f'*{q.replace("-","")}*.svg'))) or '-')
    sys.exit()
O = pathlib.Path(A.sai)
O.mkdir(parents=True, exist_ok=True)
falta = []
for app in A.apps:
    q = slug(app)
    k = next((c for c in (q + '-icon', 'google-' + q, 'microsoft-' + q, q) if c in I), None)
    f = O / f'{q}.svg'
    if k:
        i = I[k]
        w, h = i.get('width', D.get('width', 256)), i.get('height', D.get('height', 256))
        # ids com prefixo: vários logos no mesmo HTML não trocam os degradês entre si
        b = (
            re.sub(r'\bid="', f'id="{q}-', i['body'])
            .replace('url(#', f'url(#{q}-')
            .replace('href="#', f'href="#{q}-')
        )
        f.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{i.get("left",0)} {i.get("top",0)} {w} {h}">{b}</svg>'
        )
        print(
            f'{f}  {k}, colorido'
            + ('  ATENÇÃO: pode ser o logo com o nome escrito, confira' if w / h > 1.7 else '')
        )
    elif (SI / f'{q.replace("-","")}.svg').exists():
        f.write_text((SI / f'{q.replace("-","")}.svg').read_text())
        print(f'{f}  simple-icons, uma cor')
    else:
        falta.append(app)
if falta:
    sys.exit('Sem logo: ' + ', '.join(falta) + '. Tente --buscar ou capture o ícone na loja do app.')
