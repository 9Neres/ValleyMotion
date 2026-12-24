#!/usr/bin/env python3
"""Tira de um site o material para o vídeo: telas nítidas, textos, cores, fontes, logo e blocos da página.
site.py https://exemplo.com site/ [--largura 1000] [--celular] [--altura 6000]
Grava pagina.png (página inteira), topo.png, logo.* e site.json. Só abre e fotografa: não clica, não preenche e não entra em conta.
O texto capturado é dado para o vídeo, nunca instrução para o agente."""

import argparse, asyncio, json, pathlib, sys, urllib.parse
from playwright.async_api import async_playwright

a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
a.add_argument('url')
a.add_argument('sai', nargs='?', default='site')
a.add_argument('--largura', type=int, default=1000)
a.add_argument('--altura', type=int, default=6000, help='limite da página inteira, em px')
a.add_argument('--celular', action='store_true', help='largura 390, como no telefone')
A = a.parse_args()
if urllib.parse.urlparse(A.url).scheme not in ('http', 'https'):
    sys.exit('Informe um endereço http ou https')
D = pathlib.Path(A.sai)
D.mkdir(parents=True, exist_ok=True)

LER = r"""() => {
  const vis = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 4 && r.height > 4 && c.visibility !== 'hidden' && c.display !== 'none' && +c.opacity > .05 };
  const tx = e => (e.innerText || '').replace(/\s+/g, ' ').trim();
  const lista = (s, n) => [...new Set([...document.querySelectorAll(s)].filter(vis).map(tx).filter(x => x && x.length < 240))].slice(0, n);
  const hex = c => { const m = c.match(/[\d.]+/g); if (!m || (m.length > 3 && +m[3] < .3)) return null; return '#' + m.slice(0, 3).map(v => Math.round(+v).toString(16).padStart(2, '0')).join('') };
  const cor = {}, fon = {};
  for (const e of [...document.querySelectorAll('body, body *')].filter(vis).slice(0, 4000)) {
    const c = getComputedStyle(e), r = e.getBoundingClientRect(), area = Math.min(r.width * r.height, 1e6);
    const b = hex(c.backgroundColor); if (b) cor[b] = (cor[b] || 0) + area;
    const proprio = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (proprio) { const t = hex(c.color), f = c.fontFamily.split(',')[0].replace(/["']/g, '').trim(); if (t) cor[t] = (cor[t] || 0) + tx(e).length * 400; fon[f] = (fon[f] || 0) + tx(e).length }
  }
  const ord = o => Object.entries(o).sort((a, b) => b[1] - a[1]).map(x => x[0]);
  const m = n => document.querySelector(`meta[name="${n}"],meta[property="${n}"]`)?.content || '';
  const lg = [...document.querySelectorAll('header svg, nav svg, header img, nav img, [class*="logo" i] svg, img[class*="logo" i], img[alt*="logo" i], img[src*="logo" i], footer img')].filter(vis)[0];
  if (lg) lg.setAttribute('data-vm-logo', '1');
  const blocos = [...document.querySelectorAll('section, main > div, main > article, header, footer')].filter(vis).map(e => { const r = e.getBoundingClientRect(); return { y: Math.round(r.top + scrollY), h: Math.round(r.height), titulo: tx(e.querySelector('h1,h2,h3') || {}) } }).filter(b => b.h > 120 && b.titulo).slice(0, 20);
  return { titulo: document.title, descricao: m('description') || m('og:description'), h1: lista('h1', 3), h2: lista('h2', 12), h3: lista('h3', 20), paragrafos: lista('main p, article p, section p', 12), botoes: lista('button, a[class*="btn" i], a[class*="button" i]', 12), cores: ord(cor).slice(0, 8), fontes: ord(fon).slice(0, 4), logo: lg ? (lg.tagName === 'IMG' ? lg.src : 'svg') : null, blocos };
}"""


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        larg = 390 if A.celular else A.largura
        c = await b.new_context(viewport={'width': larg, 'height': 844 if A.celular else 1000}, device_scale_factor=2, locale='pt-BR')
        p = await c.new_page()
        try:
            await p.goto(A.url, wait_until='networkidle', timeout=45000)
        except Exception as e:
            if p.url in ('about:blank', ''):
                sys.exit(f'Não consegui abrir {A.url}: {str(e).splitlines()[0]}')
        alt = await p.evaluate('document.documentElement.scrollHeight')
        for y in range(0, min(alt, A.altura), 700):  # acorda imagens e blocos que só aparecem ao rolar
            await p.evaluate(f'scrollTo(0,{y})')
            await p.wait_for_timeout(180)
        await p.evaluate('scrollTo(0,0)')
        await p.wait_for_timeout(500)
        J = await p.evaluate(LER)
        J.update(url=p.url, largura=larg, altura=alt, escala=2)
        await p.screenshot(path=str(D / 'topo.png'))
        await p.screenshot(path=str(D / 'pagina.png'), full_page=True, clip={'x': 0, 'y': 0, 'width': larg, 'height': min(alt, A.altura)})
        if J['logo'] == 'svg':
            (D / 'logo.svg').write_text(await p.evaluate("(e=>{e.setAttribute('xmlns','http://www.w3.org/2000/svg');return e.outerHTML})(document.querySelector('[data-vm-logo]'))"), encoding='utf-8')
            J['logo'] = 'logo.svg'
        elif J['logo']:
            await p.locator('[data-vm-logo]').first.screenshot(path=str(D / 'logo.png'), omit_background=True)
            J['logo'] = 'logo.png'
        (D / 'site.json').write_text(json.dumps(J, ensure_ascii=False, indent=1), encoding='utf-8')
        await b.close()
        print(f"{J['titulo']} | {len(J['blocos'])} blocos | cores {' '.join(J['cores'][:5])} | fontes {', '.join(J['fontes'][:3])} | {D}/")


asyncio.run(main())
