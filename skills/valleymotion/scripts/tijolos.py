"""tijolos.py: mesa de tijolos de montar para o Blender. Importe numa cena do blender3d.py; assets/cena-tijolos.py é o modelo.

  from tijolos import Mesa
  def build(k, var):
      global M; M = Mesa(k, estacoes=4)
      M.desenho(0, INTERROGACAO, at=.2, cores={'#': '#ffc526'})   # objeto em pé, tijolo por tijolo
      M.seta(0, at=1.2)                                           # aponta para a próxima estação
      M.pilha(1, [(4, 5, '#3f8f45', 0, 0, 0, .1), ...], at=1.6)   # qualquer objeto: (pinos x, pinos y, cor, x, y, z, altura)
      M.onda(2, at=3, voz=VOZ)                                    # colunas que seguem a fala (VOZ do voz.py, 60 por segundo)
      M.mosaico(3, imagem='rosto.png', at=4.4)                    # figura em pinos, a partir de texto ou imagem
      M.fotos(4, ['a.jpg', 'b.jpg'], at=6)                        # quadros que encaixam num painel
      M.camera([(0, 0), (1.3, 1), (2.8, 2)])                      # (instante, estação)
  def seek(t, k, var): return M.em(t)

Todo instante é em segundos da cena. As peças caem girando, encaixam seco e dão um tranco curto."""

import math

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

U = 0.2  # distância entre pinos
INTERROGACAO = ['.###.', '##.##', '...##', '..##.', '..#..', '.....', '..*..']
CHECK = ['.....#', '....##', '#..##.', '####..', '.##...']


def rnd(i):
    s = math.sin(i * 127.1 + 11.7) * 43758.5453
    return s - math.floor(s)


def clamp(v, a=0, b=1):
    return min(b, max(a, v))


def lerp(a, b, k):
    return a + (b - a) * k


def suave(k):
    return 4 * k**3 if k < 0.5 else 1 - (-2 * k + 2) ** 3 / 2


def P(t, at, dur):
    return suave(clamp((t - at) / dur))


def cai(t, at, alto=2.2, dur=0.2):
    """altura, visível, tranco de quem cai e encaixa em `at`"""
    k = clamp((t - at + dur) / dur)
    return (1 - k * k) * alto, t > at - dur, math.exp(-(t - at) * 15) * math.cos((t - at) * 36) if t > at else 0


def _caixa(bm, w, d, h, c, r):
    vs = bmesh.ops.create_cube(bm, size=1)['verts']
    bmesh.ops.scale(bm, vec=(w, d, h), verts=vs)
    bmesh.ops.translate(bm, vec=c, verts=vs)
    arestas = list({e for v in vs for e in v.link_edges})
    bmesh.ops.bevel(bm, geom=arestas, offset=min(r, w / 2.1, d / 2.1, h / 2.1), segments=2, profile=0.5, affect='EDGES')


def _pino(bm, x, y, z, u, n=18):
    r, h = u * 0.3, u * 0.21
    an = [i * 2 * math.pi / n for i in range(n)]
    aneis = [[bm.verts.new((x + math.cos(a) * q, y + math.sin(a) * q, z + zz)) for a in an] for q, zz in ((r, 0), (r, h * 0.85), (r * 0.9, h))]
    for A, B in zip(aneis, aneis[1:]):
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    bm.faces.new(aneis[-1])


class Mesa:
    def __init__(
        self, k, estacoes=4, passo=3.5, tampo=('#754a30', '#663f28', '#83563a'), borda='#5a3522', parede=('#28505a', '#23474f', '#2f5c66'),
        enfeites=('#d9a62b', '#c5352e', '#e8dfcf', '#2c7a5a', '#2c7a8a'), janelas=True,
    ):
        self.k, self.passo, self.n = k, passo, estacoes
        self.pecas, self.ondas, self.quadros, self.soltos, self.rota = [], [], [], [], [(0, 0, {})]
        self._mat, self._me, self.foco_foto = {}, {}, None
        self._sala(tampo, borda, parede, enfeites, janelas)
        self.luz = bpy.data.objects.new('luz', None)
        bpy.context.scene.collection.objects.link(self.luz)
        k.world('#7f8fa3', 0.22)
        for loc, tam, w, c in (((3.2, 3.2, 3.4), 0.7, 560, '#ffb066'), ((-2.6, -3.4, 3.9), 1.5, 260, '#ffdcb4'), ((3.4, -3.4, 1.6), 3, 50, '#9fc3e6'), ((-2.8, 2.9, 3.4), 0.9, 130, '#ff9b52')):
            k.area(loc, tam, w, c, (0, 0, 0.9)).parent = self.luz
        self.cam = k.cam((-0.5, -7.4, 3.1), (0, 0, 0.92), lens=60, fstop=0.2)
        self.cam.data.sensor_fit, self.cam.data.sensor_height = 'VERTICAL', 36

    # ---------- base
    def cor(self, h, rug=0.3, luz=0):
        """plástico com brilho irregular; `luz` acende a peça"""
        c = (h, rug, luz)
        if c in self._mat:
            return self._mat[c]
        m = self.k.mat('plastico', h, Roughness=rug, Coat_Weight=0, IOR=1.53)
        n = m.node_tree
        b = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED')
        if luz:
            b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value
            b.inputs['Emission Strength'].default_value = luz
        ruido, faixa, co = (n.nodes.new('ShaderNode' + x) for x in ('TexNoise', 'MapRange', 'TexCoord'))
        ruido.inputs['Scale'].default_value = 7
        for a, v in (('From Min', 0.35), ('From Max', 0.7), ('To Min', rug * 0.75), ('To Max', min(1, rug * 1.5))):
            faixa.inputs[a].default_value = v
        n.links.new(co.outputs['Object'], ruido.inputs['Vector'])
        n.links.new(ruido.outputs[0], faixa.inputs['Value'])
        n.links.new(faixa.outputs[0], b.inputs['Roughness'])
        self._mat[c] = m
        return m

    def malha(self, caixas, pinos=(), cor='#ffffff', u=U, rug=0.3, luz=0):
        """junta caixas (largura, fundo, altura, centro) e pinos (x, y, z) numa malha só"""
        bm = bmesh.new()
        for w, d, h, c in caixas:
            _caixa(bm, w - 0.006, d - 0.006, h - 0.004, c, 0.01)
        for p in pinos:
            _pino(bm, *p, u)
        me = bpy.data.meshes.new('peca')
        bm.to_mesh(me)
        bm.free()
        me.materials.append(self.cor(cor, rug, luz))
        me.shade_smooth()
        me.set_sharp_from_angle(angle=0.7)
        return me

    def poe(self, me, loc=(0, 0, 0), rot=(0, 0, 0), pai=None):
        o = bpy.data.objects.new('peca', me)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler, o.parent = loc, rot, pai
        return o

    def tijolo(self, nx, ny, cor, h=0.24, u=U, pinos=True):
        c = (nx, ny, cor, h, u, pinos)
        if c not in self._me:
            p = [((i - (nx - 1) / 2) * u, (j - (ny - 1) / 2) * u, h) for i in range(nx) for j in range(ny)] if pinos else ()
            self._me[c] = self.malha([(nx * u, ny * u, h, (0, 0, h / 2))], p, cor, u)
        return self._me[c]

    def x(self, est):
        return est * self.passo

    def encaixa(self, me, loc, at, giro=0, base=None, alto=1.5):
        """solta uma malha qualquer: cai girando e encaixa em `loc` no instante `at`"""
        self.pecas.append((self.poe(me, loc), Vector(loc), at, giro, base, alto, len(self.pecas)))

    def _sala(self, tampo, borda, parede, enfeites, janelas):
        fim = self.x(self.n - 1)
        larg = math.ceil((fim + 5.8) / U)
        x0 = -2.9
        lotes = {c: ([], []) for c in tampo}
        for y in range(0, 17, 3):
            x = i = 0
            while x < larg:
                n = min([4, 6, 8][int(rnd(y * 3 + i) * 3)], larg - x)
                d = min(3, 17 - y)
                cx, pi = lotes[tampo[int(rnd(y + i * 7 + 2) * len(tampo))]]
                cx.append((n * U, d * U, 0.08, (x0 + (x + n / 2) * U, (y + d / 2 - 8) * U, -0.04)))
                pi += [(x0 + (x + a + 0.5) * U, (y + b + 0.5 - 8) * U, -0.002) for a in range(n) for b in range(d)]
                x, i = x + n, i + 1
        for c, (cx, pi) in lotes.items():
            if cx:
                self.poe(self.malha(cx, pi, c))
        self.poe(self.malha([(0.8, U, 0.24, (x0 + (i * 4 + 2 - (2 if l % 2 else 0)) * U, -1.5, -0.2 - l * 0.24)) for l in range(6) for i in range(larg // 4 + 2)], (), borda))
        jan = [1.9 + 7.5 * i for i in range(int((fim + 3) // 7.5) + 1)] if janelas else []
        par = {c: [] for c in parede}
        for l in range(34):
            for i in range(-8, int((fim + 7) / 0.8) + 1):
                x, z = i * 0.8 + (0.4 if l % 2 else 0), -2.6 + l * 0.24
                if not (1.6 < z < 3.95 and any(abs(x - j) < 1.3 for j in jan)):
                    par[parede[int(rnd(i * 5 + l * 3) * len(parede))]].append((0.8, 0.4, 0.24, (x, 4.6, z)))
        for c, cx in par.items():
            self.poe(self.malha(cx, (), c, rug=0.42))
        for j in jan:
            self.poe(self.malha([(0.16, 0.3, 2.5, (j + s * 1.25, 4.45, 2.8)) for s in (-1, 1)] + [(2.6, 0.3, 0.16, (j, 4.45, 4.02)), (2.8, 0.5, 0.14, (j, 4.35, 1.55)), (0.08, 0.2, 2.4, (j, 4.5, 2.8)), (2.4, 0.2, 0.08, (j, 4.5, 2.8))], (), '#efe6d6'))
            self.poe(self.malha([(0.4, 0.34, 2.7, (j + s * 1.48, 4.53, 2.8)) for s in (-1, 1)], (), parede[0], rug=0.42))
            self.poe(self.malha([(4, 0.03, 4, (j, 5.8, 3.1))], (), '#ff9a4a', rug=0.9, luz=2.6))
        for q in range(int((fim + 4) // 7.4) + 1):  # prateleiras ao fundo
            sx = -1.6 + q * 7.4
            self.poe(self.malha([(2.8, 0.6, 0.12, (sx, 4.1, 2.5))], (), tampo[1]))
            for i in range(4):
                for l in range(1 + (i + q) % 3):
                    self.poe(self.tijolo(2 + (i + q) % 2, 2, enfeites[(i + q * 2) % len(enfeites)]), (sx - 1.05 + i * 0.68, 4.1, 2.56 + l * 0.24), (0, 0, rnd(i + l + q) * 0.2))
        for i in range(int((fim + 4) / 0.82)):  # peças soltas na beira
            a, b = [(2, 1), (2, 2), (1, 2), (3, 1), (1, 1)][i % 5]
            y = -1.18 - rnd(i + 2) * 0.2 if i % 2 else 1.35 + rnd(i) * 0.3
            self.poe(self.tijolo(a, b, enfeites[(i * 3) % len(enfeites)]), (-2 + i * 0.82 + rnd(i) * 0.3, y, 0), (0, 0, rnd(i + 5) * 3))

    # ---------- objetos das estações
    def desenho(self, est, linhas, at=0, cores=None, u=0.26, fundo=1, cada=0.032, y=0.1, base='#e8dfcf'):
        """figura em pé. Cada letra é um tijolo; '.' e espaço ficam vazios. Monta de baixo para cima"""
        cores = {'#': '#ffc526', '*': '#f2541b', **(cores or {})}
        larg, n, z0 = max(map(len, linhas)), 0, 0
        if base:
            self.encaixa(self.tijolo(math.ceil(larg * u / U) + 1, 3, base, 0.08), (self.x(est), y, 0), at)
            z0 = 0.08
        for j in range(len(linhas) - 1, -1, -1):
            for i, c in enumerate(linhas[j]):
                if c in cores:
                    n += 1
                    self.encaixa(self.tijolo(1, fundo, cores[c], u, u), (self.x(est) + (i - (larg - 1) / 2) * u, y, z0 + (len(linhas) - 1 - j) * u), at + 0.12 + n * cada)
        return at + 0.12 + n * cada

    def seta(self, est, at, cor='#f2541b', y=-0.55):
        """seta deitada na mesa, da estação `est` para a próxima"""
        x, me = self.x(est) + self.passo / 2 - 0.65, self.tijolo(1, 1, cor, 0.12, 0.3, False)
        for i, (a, b) in enumerate([(j * 0.3 - 0.1, 0) for j in range(4)] + [(0.8, 0.3), (0.8, -0.3), (0.5, 0.6), (0.5, -0.6), (1.1, 0)]):
            self.encaixa(me, (x + a, y + b, 0.045), at + i * 0.045)

    def pilha(self, est, lista, at, cada=0.06):
        """monta qualquer objeto na ordem da lista: (pinos x, pinos y, cor, x, y, z, altura[, tamanho do pino])"""
        for i, (a, b, c, x, y, z, h, *u) in enumerate(lista):
            self.encaixa(self.tijolo(a, b, c, h, *u), (self.x(est) + x, y, z), at + i * cada)
        return at + len(lista) * cada

    def onda(self, est, at, voz=None, ini=0, colunas=13, niveis=13, cores=('#d8331a', '#ffbe3d'), y=0.5):
        """colunas de tijolo que sobem com a fala. `voz`: lista VOZ do voz.py; `ini`: instante da fala em t=0. Sem voz, anima sozinha"""
        a, b = ([int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in cores)
        for l in range(niveis):
            me = self.tijolo(1, 1, '#' + ''.join(f'{round(lerp(p, q, l / (niveis - 1))):02x}' for p, q in zip(a, b)), 0.15)
            for i in range(colunas):
                self.ondas.append((self.poe(me, (self.x(est) + (i - (colunas - 1) / 2) * U, y, l * 0.15)), i - (colunas - 1) / 2, l, at, voz, ini, niveis))

    def mosaico(self, est, linhas=None, cores=None, imagem=None, at=0, colunas=14, tons=6, fundo='#2f7f8c', dur=0.6):
        """painel em pé com uma figura em pinos. Use `linhas`+`cores` (como em desenho) ou `imagem`: arquivo reduzido a `tons` cores"""
        if imagem:
            linhas, cores = self._reduz(imagem, colunas, tons)
        nl, nc = len(linhas), max(map(len, linhas))
        R, H, W = Euler((math.radians(76), 0, 0)), max(nl + 2, 12), max(nc + 2, 12)
        u = min(U, 2.4 / W, 3 / H)  # o painel inteiro cabe no quadro vertical
        c0 = Vector((self.x(est), 0.25, max(H * u / 2 * 0.97 + 0.02, 0.95)))
        eixo = lambda a, b, c=0: c0 + R.to_matrix() @ Vector((a, b, c))
        self.poe(self.malha([(W * u, H * u, 0.1, (0, 0, -0.05))], [((a - (W - 1) / 2) * u, (b - (H - 1) / 2) * u, -0.002) for a in range(W) for b in range(H)], fundo, u), c0, R)
        pe = c0.z - H * u / 2 * 0.97  # painel baixo ganha dois pés de tijolo
        if pe > 0.05:
            for s in (-1, 1):
                self.poe(self.malha([(0.2, 0.2, pe + 0.1, (s * W * u * 0.32, 0.12, pe / 2 + 0.05))], (), fundo), (self.x(est), 0, 0))
        for l, li in enumerate(linhas):
            for c, ch in enumerate(li):
                if ch in cores:
                    d = math.hypot(c - (nc - 1) / 2, l - (nl - 1) / 2) / math.hypot(nc / 2, nl / 2)
                    self.encaixa(self.tijolo(1, 1, cores[ch], u / 2, u), eixo((c - (nc - 1) / 2) * u, ((nl - 1) / 2 - l) * u), at + d * dur + rnd(l * 40 + c) * 0.05, 0, R, 0.7)

    def _reduz(self, arq, colunas, tons):
        im = bpy.data.images.load(bpy.path.abspath(str(arq)))
        w, h = im.size
        nl = max(1, round(colunas * h / w))
        im.scale(colunas * 4, nl * 4)
        px = list(im.pixels)
        srgb = lambda v: v if not im.is_float else (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)
        grade = []
        for l in range(nl):
            for c in range(colunas):
                q = [px[((((nl - 1 - l) * 4 + b) * colunas * 4) + c * 4 + a) * 4 :][:4] for a in range(4) for b in range(4)]
                peso = sum(p[3] for p in q) or 1e-6
                grade.append(None if peso < 8 else [srgb(sum(p[i] * p[3] for p in q) / peso) for i in range(3)])
        cheias = [g for g in grade if g]
        dist = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
        cent = [cheias[0]]
        while len(cent) < min(tons, len({tuple(g) for g in cheias})):
            cent.append(max(cheias, key=lambda g: min(dist(g, c) for c in cent)))
        for _ in range(8):
            gr = [[] for _ in cent]
            for g in cheias:
                gr[min(range(len(cent)), key=lambda i: dist(g, cent[i]))].append(g)
            cent = [[sum(v) / len(q) for v in zip(*q)] if q else c for q, c in zip(gr, cent)]
        letra = [chr(65 + i) for i in range(len(cent))]
        L = ''.join('.' if not g else letra[min(range(len(cent)), key=lambda i: dist(g, cent[i]))] for g in grade)
        return [L[i * colunas : (i + 1) * colunas] for i in range(nl)], {letra[i]: '#' + ''.join(f'{round(clamp(v) * 255):02x}' for v in c) for i, c in enumerate(cent)}

    def fotos(self, est, arquivos, at=0, cada=0.3, prop=1.5, cores=('#c5352e', '#2c9aa8', '#d9a62b', '#f4efe6'), painel='#54606e'):
        """até 4 fotos em molduras de tijolo, encaixando num painel. Veja foco()"""
        x, R = self.x(est), math.radians(-10)
        c = Vector((x, 0.46, 1.32))
        self.poe(self.malha([(3.2, 2.6, 0.1, (0, 0, -0.05))], [((a - 7.5) * U, (b - 6) * U, -0.002) for a in range(16) for b in range(13)], painel), c, (math.pi / 2 + R, 0, 0))
        n = len(arquivos)
        lug = [(0, 1.32)] if n == 1 else [(0, 1.88), (0, 0.78)] if n == 2 else [(-0.64, 1.78), (0.64, 1.7), (-0.63, 0.82), (0.62, 0.8)]
        larg = 1.8 if n == 1 else 1.25 if n == 2 else 0.98
        for i, f in enumerate(arquivos[:4]):
            g = self._quadro(f, larg, prop, 0.1, cores[i % len(cores)])
            dx, dz = lug[i]
            self.quadros.append(dict(o=g, L=Vector((x + dx, 0.24 + (dz - 1.32) * 0.176, dz)), at=at + i * cada, giro=(0.05, -0.05, -0.04, 0.04)[i] if n > 1 else 0, R=R, w=larg, h=larg / prop, x=x))

    def _quadro(self, arq, w, prop, b, cor):
        h, g = w / prop, bpy.data.objects.new('quadro', None)
        bpy.context.scene.collection.objects.link(g)
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new('u')
        f = bm.faces.new([bm.verts.new(v) for v in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))])
        for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[uv].uv = q
        me = bpy.data.meshes.new('foto')
        bm.to_mesh(me)
        bm.free()
        m = self.k.mat('plastico', '#ffffff', Coat_Weight=0, Roughness=0.25)
        n = m.node_tree
        p = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED')
        t = n.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(bpy.path.abspath(str(arq)))
        iw, ih = t.image.size  # corta a sobra, sem esticar
        ex, ey = min(1, prop * ih / iw), min(1, iw / ih / prop)
        for q in me.uv_layers[0].data:
            q.uv = ((q.uv[0] - 0.5) * ex + 0.5, (q.uv[1] - 0.5) * ey + 0.5)
        for a in ('Base Color', 'Emission Color'):
            n.links.new(t.outputs[0], p.inputs[a])
        p.inputs['Emission Strength'].default_value = 0.5
        me.materials.append(m)
        self.poe(me, (0, -0.02, 0), pai=g)
        mold = [(w + b * 2, 0.12, b, (0, -0.02, s * (h + b) / 2)) for s in (-1, 1)] + [(b, 0.12, h, (s * (w + b) / 2, -0.02, 0)) for s in (-1, 1)]
        self.poe(self.malha(mold, (), cor), pai=g)
        self.poe(self.malha([(w + b * 2, 0.06, h + b * 2, (0, 0.03, 0))], (), '#e9e2d4'), pai=g)
        N = max(3, round((w + b * 2) / (b * 1.6)))
        self.poe(self.malha([], [(-(w + b) / 2 + i * (w + b) / (N - 1), s * (h + b) / 2, 0) for i in range(N) for s in (-1, 1)], cor, b * 1.25), (0, -0.08, 0), (math.pi / 2, 0, 0), g)
        return g

    # ---------- câmera
    def camera(self, rota):
        """[(instante, estação[, {de, alvo, dur}])]. `de` e `alvo` são relativos à estação"""
        self.rota = [(a, e, *(r or [{}])) for a, e, *r in rota]

    def foco(self, at, foto=-1, dur=0.6):
        """a foto sai do painel e enche a largura do quadro: gancho para o corte seguinte. As marcas trazem x, y, largura e altura"""
        self.foco_foto = (at, foto, dur)

    def em(self, t):
        for o, L, at, giro, base, alto, n in self.pecas:
            q = clamp((t - at + 0.2) / 0.2)
            s = 1 - q
            o.hide_render = t < at - 0.2
            tranco = math.exp(-(t - at) * 22) * math.sin((t - at) * 50) * 0.03 if t > at else 0
            o.location = L + Vector(((rnd(n) - 0.5) * 0.5 * s, -rnd(n + 3) * 0.5 * s, alto * s * (1 + s) / 2 + tranco))
            r = Euler((s * 2.2 * (rnd(n + 1) - 0.5), s * 2.2 * (rnd(n + 2) - 0.5), giro + s * 1.6 * (rnd(n + 4) - 0.5)))
            o.rotation_euler = (base.to_quaternion() @ r.to_quaternion()).to_euler() if base else r
        for o, d, l, at, voz, ini, nv in self.ondas:
            u = t - abs(d) * 0.028
            a = voz[int(clamp(round((u + ini) * 60), 0, len(voz) - 1))] if voz else 0.62 + 0.38 * math.sin(u * 9) * math.sin(u * 2.3 + 1)
            o.hide_render = t < at or l >= round((1.6 + a * lerp(nv - 1, nv / 2, min(1, abs(d) / 6)) * (0.75 + 0.25 * rnd(d + 9))) * P(t, at, 0.25))
        foco = self.foco_foto
        alvo = self.quadros[foco[1]] if foco and self.quadros else None
        s = P(t, foco[0], foco[2] * 0.8) if alvo else 0
        for q in self.quadros:
            y, v, tr = cai(t, q['at'], 2.0)
            for o in q['o'].children:
                o.hide_render = not v
            q['o'].location = q['L'] + Vector((0, -y * 0.3, y))
            q['o'].rotation_euler = (q['R'] + y * 0.3, q['giro'] + y * 0.25, 0)
            q['o'].scale = (1 + tr * 0.04,) * 3
            if q is alvo:
                q['o'].location = q['o'].location.lerp(Vector((q['x'], -1, 1.5)), s) + Vector((0, 0, math.sin(s * math.pi) * 0.12))
                q['o'].rotation_euler = (lerp(q['R'] + y * 0.3, 0, s), lerp(q['giro'] + y * 0.25, 0, s), 0)
        # câmera: viaja em arco até a estação e quase para
        a = b = None
        for i, (at, e, o) in enumerate(self.rota):
            X = Vector((self.x(e), 0, 0))
            p, q = X + Vector(o.get('de', (((-1) ** (i + 1)) * 0.4, -7.5, 3.0))), X + Vector(o.get('alvo', (0, 0, 0.95)))
            if a is None:
                a, b = p, q
                continue
            k = P(t, at, o.get('dur', 0.45))
            a, b = a.lerp(p, k), b.lerp(q, k)
            a.z += math.sin(k * math.pi) * 1.0
        a += Vector((math.sin(t * 1.3) * 0.05, 0, math.sin(t * 1.7) * 0.03))
        c, r = self.cam, bpy.context.scene.render
        ponto, fstop = Vector((b.x, 0, b.z)), 0.2
        if alvo:
            f = P(t, foco[0] + foco[2] * 0.45, foco[2])
            fim = Vector((alvo['x'], -1.02, 1.5))
            dist = alvo['w'] / 2 / (math.tan(math.atan(18 / c.data.lens)) * r.resolution_x / r.resolution_y)
            a, b, ponto, fstop = a.lerp(fim - Vector((0, dist, 0)), f), b.lerp(fim, f), ponto.lerp(fim, s), lerp(0.2, 1.5, f)
        c.location = a
        self.k.aim(c, b)
        c.data.dof.aperture_fstop = fstop
        c.data.dof.focus_distance = max(0.5, (ponto - a).dot((b - a).normalized()))
        self.luz.location.x = b.x
        if alvo:
            return {'foto': self._marca(alvo)}

    def _marca(self, q):
        from bpy_extras.object_utils import world_to_camera_view as ve

        bpy.context.view_layer.update()
        s, r = bpy.context.scene, bpy.context.scene.render
        M = Matrix.LocRotScale(q['o'].location, q['o'].rotation_euler, q['o'].scale)
        p, z = (ve(s, self.cam, M @ Vector((i * q['w'] / 2, -0.02, -i * q['h'] / 2))) for i in (-1, 1))
        return [p.x * r.resolution_x, (1 - p.y) * r.resolution_y, (z.x - p.x) * r.resolution_x, (p.y - z.y) * r.resolution_y]
