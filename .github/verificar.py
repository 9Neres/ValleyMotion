#!/usr/bin/env python3
"""Confere o projeto: textos, links, sintaxe e um render rápido. Uso: python3 .github/verificar.py [--sem-render]"""
import ast, json, pathlib, re, shutil, subprocess, sys, tempfile

R = pathlib.Path(__file__).resolve().parents[1]
K = R / 'skills/valleymotion'
erros = []


def confere(ok, msg):
    if not ok:
        erros.append(msg)


# apresentação da skill
topo = (K / 'SKILL.md').read_text(encoding='utf-8').split('---')[1]
desc = re.search(r'^description: (.*)$', topo, re.M)
confere('\nname: valleymotion\n' in topo, 'SKILL.md: name precisa ser valleymotion')
confere(desc and len(desc[1]) <= 1024, 'SKILL.md: description ausente ou acima de 1024 caracteres')
confere(desc and ': ' not in desc[1], 'SKILL.md: description com ": " quebra o YAML')

# manifestos
for f in ('plugin.json', 'marketplace.json'):
    dados = json.loads((R / '.claude-plugin' / f).read_text(encoding='utf-8'))
    confere(dados.get('name') == 'valleymotion', f'{f}: name precisa ser valleymotion')

# arquivos citados existem
for md in [*R.glob('*.md'), *K.rglob('*.md')]:
    texto = md.read_text(encoding='utf-8')
    for alvo in re.findall(r'\]\((\./[^)#]+)', texto):
        confere((md.parent / alvo).exists(), f'{md.name}: link quebrado {alvo}')
    for alvo in re.findall(r'(?:references|assets|scripts)/[a-z0-9-]+\.(?:md|py|js|css|html)', texto):
        confere((K / alvo).exists(), f'{md.name}: arquivo não existe {alvo}')

# sintaxe
for py in K.rglob('*.py'):
    ast.parse(py.read_text(encoding='utf-8'))
subprocess.run(['node', '--check', str(K / 'scripts/motion.js')], check=True)

if erros:
    sys.exit('\n'.join(erros))
print('textos, links e sintaxe: ok')

if '--sem-render' not in sys.argv:
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for f in ('scripts/motion.js', 'assets/base.css', 'assets/exemplo.html'):
            shutil.copy(K / f, t)
        subprocess.run(['npm', 'init', '-y'], cwd=t, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['npm', 'i', '--silent', '@fontsource-variable/archivo'], cwd=t, check=True)
        render = [sys.executable, str(K / 'scripts/render.py'), 'exemplo.html']
        subprocess.run([*render, 'filme.mp4'], cwd=t, check=True)
        dur = subprocess.run(
            ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'filme.mp4'],
            cwd=t, check=True, capture_output=True, text=True,
        ).stdout
        if abs(float(dur) - 9) > 0.2:
            sys.exit(f'render: esperado 9 s, saiu {dur.strip()} s')
        clipe = [sys.executable, str(K / 'scripts/clipe.py')]
        subprocess.run([*clipe, 'cortar', 'filme.mp4', 'v/c1', '--de', '1', '--ate', '2'], cwd=t, check=True)
        if json.loads((t / 'v/c1/info.json').read_text())['n'] != 30:
            sys.exit('clipe: esperado 30 quadros')
    print('render e corte: ok')
