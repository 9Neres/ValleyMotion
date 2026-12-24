#!/usr/bin/env python3
"""blender3d.py — renderiza um objeto 3D em PNGs transparentes para usar no film.html com frames().
  python3 blender3d.py --checar                    há Blender? (código 0 = sim, 3 = não). Rode ANTES de planejar 3D
  python3 blender3d.py cena.py saida/ [opções]     acha o Blender instalado e renderiza por ele
Nunca instala nada: sem Blender, sai com código 3 e o filme deve seguir em 2D.
Opções: --ini 2 --dur .5 (trecho) | --still 0.5,1.2 | --fps 30 | --size 900 ou 1200x900 | --samples 24 | --var nome (variação) | --blend arq.blend | --gpu
--jpg grava a cena inteira, com fundo, para ler com clip(). Se parar no meio, rode de novo com --continua: só faz os quadros que faltam.
cena.py define DURATION, build(k, var) e seek(t, k, var), que pode devolver marcas {nome: [x, y, largura, altura]} na tela. Mesma regra do filme: seek(t) depende só de t."""

import sys, os, math, json, argparse, importlib.util, pathlib, time, shutil, glob, subprocess


def achar():
    """caminho do executável do Blender: variável BLENDER, PATH ou pastas padrão de Mac, Windows e Linux"""
    c = [
        os.environ.get('BLENDER'),
        shutil.which('blender'),
        '/Applications/Blender.app/Contents/MacOS/Blender',
        os.path.expanduser('~/Applications/Blender.app/Contents/MacOS/Blender'),
    ]
    for raiz in (os.environ.get('ProgramFiles', ''), os.environ.get('ProgramFiles(x86)', '')):
        if raiz:
            c += sorted(glob.glob(raiz + '/Blender Foundation/Blender*/blender.exe'), reverse=True) + [
                raiz + '/Steam/steamapps/common/Blender/blender.exe'
            ]
    c += [
        '/snap/bin/blender',
        '/var/lib/flatpak/exports/bin/org.blender.Blender',
        os.path.expanduser('~/.local/share/flatpak/exports/bin/org.blender.Blender'),
    ]
    return next((x for x in c if x and os.path.isfile(x)), None)


try:
    import bpy
except ImportError:
    b = achar()
    if not b:
        print(
            'Blender não encontrado: siga em 2D. (Se estiver em outro lugar, defina a variável BLENDER com o caminho.)'
        )
        sys.exit(3)
    if '--checar' in sys.argv:
        print(subprocess.run([b, '--version'], capture_output=True, text=True).stdout.split('\n')[0], 'em', b)
        sys.exit(0)
    sys.exit(
        subprocess.run(
            [b, '-b', '--python-exit-code', '1', '-P', os.path.abspath(__file__), '--'] + sys.argv[1:]
        ).returncode
    )
if '--checar' in sys.argv:
    print('Blender', bpy.app.version_string)
    sys.exit(0)
from mathutils import Vector

C = bpy.context
D = bpy.data


def rgb(h, a=1):  # '#rrggbb' sRGB → linear
    v = [int(h.lstrip('#')[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v) + (a,)


class Kit:
    def __init__(k):
        k.obj = {}
        k.root = D.objects.new('root', None)
        C.scene.collection.objects.link(k.root)

    # ---- materiais
    KIND = dict(
        plastico=dict(Roughness=0.28, **{'Coat Weight': 0.6}),
        fosco=dict(Roughness=0.85),
        cromo=dict(Metallic=1, Roughness=0.06),
        metal=dict(Metallic=1, Roughness=0.32),
        borracha=dict(Roughness=0.42, **{'Coat Weight': 0.35, 'Coat Roughness': 0.25}),
        vidro=dict(Roughness=0.03, IOR=1.45, **{'Transmission Weight': 1}),
        cera=dict(Roughness=0.45, **{'Subsurface Weight': 0.6, 'Subsurface Scale': 0.15}),
        luz={},
    )

    def mat(k, kind='plastico', color='#ffffff', bump=0, scale=60, **kw):
        m = D.materials.new(kind)
        if not m.node_tree:
            m.use_nodes = True
        n = m.node_tree
        b = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = rgb(color)
        for a, v in {**k.KIND[kind], **{q.replace('_', ' '): v for q, v in kw.items()}}.items():
            b.inputs[a].default_value = v
        if kind == 'luz':
            b.inputs['Emission Color'].default_value = rgb(color)
            b.inputs['Emission Strength'].default_value = kw.get('Emission_Strength', 4)
        if bump:  # imperfeição: é o que tira a cara de computação gráfica
            t = n.nodes.new('ShaderNodeTexNoise')
            t.inputs['Scale'].default_value = scale
            q = n.nodes.new('ShaderNodeBump')
            q.inputs['Strength'].default_value = bump
            n.links.new(t.outputs[0], q.inputs['Height'])
            n.links.new(q.outputs[0], b.inputs['Normal'])
        return m

    # ---- objetos (tudo fica preso em k.root: gire a raiz e o conjunto gira)
    def reg(k, o, name, mat=None, parent=True):
        o.name = name
        k.obj[name] = o
        if mat:
            o.data.materials.clear()
            o.data.materials.append(mat)
        if parent:
            o.parent = k.root
        return o

    def mesh(k, name, verts, faces, mat=None, smooth=True):
        me = D.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.validate()
        me.update()
        if smooth:
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = D.objects.new(name, me)
        C.scene.collection.objects.link(o)
        return k.reg(o, name, mat)

    def lathe(k, name, profile, mat=None, seg=64, sub=2):
        """sólido de revolução: profile=[(raio,altura),...] de baixo para cima. Resolve garrafa, copo, peão, cogumelo, botão."""
        n = len(profile)
        v = [
            (r * math.cos(a), r * math.sin(a), z)
            for r, z in profile
            for a in (2 * math.pi * i / seg for i in range(seg))
        ]
        f = [
            (j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
            for j in range(n - 1)
            for i in range(seg)
        ]
        f += [tuple(range(seg))[::-1], tuple((n - 1) * seg + i for i in range(seg))]
        o = k.mesh(name, v, f, mat)
        return k.subdiv(o, sub) if sub else o

    def sphere(k, name, r=1, loc=(0, 0, 0), mat=None, scale=(1, 1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=loc)
        o = C.object
        o.scale = scale
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        return k.reg(o, name, mat)

    def box(k, name, size=(1, 1, 1), loc=(0, 0, 0), mat=None, bevel=0.06):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
        o = C.object
        o.scale = size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        if bevel:
            m = o.modifiers.new('b', 'BEVEL')
            m.width = bevel
            m.segments = 5
            o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        return k.reg(o, name, mat)

    def text(k, name, txt, mat=None, font=None, size=1, depth=0.12, bevel=0.025):
        c = D.curves.new(name, 'FONT')
        c.body = txt
        c.size = size
        c.extrude = depth
        c.bevel_depth = bevel
        c.bevel_resolution = 4
        c.align_x = 'CENTER'
        c.align_y = 'CENTER'
        if font:
            c.font = D.fonts.load(os.path.abspath(font))  # .ttf/.otf; woff2 não abre no Blender
        o = D.objects.new(name, c)
        C.scene.collection.objects.link(o)
        o.rotation_euler = (math.pi / 2, 0, 0)
        return k.reg(o, name, mat)

    def load(k, path, name='modelo', mat=None, size=2):
        """importa glb/gltf/obj/stl/fbx, centraliza e ajusta a maior medida para size"""
        a = set(D.objects)
        p = os.path.abspath(path)
        e = p.rsplit('.', 1)[1].lower()
        {
            'glb': lambda: bpy.ops.import_scene.gltf(filepath=p),
            'gltf': lambda: bpy.ops.import_scene.gltf(filepath=p),
            'fbx': lambda: bpy.ops.import_scene.fbx(filepath=p),
            'obj': lambda: bpy.ops.wm.obj_import(filepath=p),
            'stl': lambda: bpy.ops.wm.stl_import(filepath=p),
        }[e]()
        new = [o for o in D.objects if o not in a]
        h = D.objects.new(name, None)
        C.scene.collection.objects.link(h)
        C.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
        lo = Vector(map(min, zip(*pts)))
        hi = Vector(map(max, zip(*pts)))
        s = size / max(hi - lo)
        for o in new:
            if o.parent is None:
                o.parent = h
            if mat and o.type == 'MESH':
                o.data.materials.clear()
                o.data.materials.append(mat)
        h.scale = (s,) * 3
        h.location = -(lo + hi) / 2 * s
        k.obj[name] = h
        h.parent = k.root
        return h

    def subdiv(k, o, n=2):
        m = o.modifiers.new('s', 'SUBSURF')
        m.levels = m.render_levels = n
        return o

    # ---- luz e câmera
    def area(k, loc, size, power, color='#ffffff', target=(0, 0, 0)):
        l = D.lights.new('a', 'AREA')
        l.energy = power
        l.size = size
        l.color = rgb(color)[:3]
        o = D.objects.new('a', l)
        C.scene.collection.objects.link(o)
        o.location = loc
        k.aim(o, target)
        return o

    def aim(k, o, target):
        o.rotation_euler = (Vector(target) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()

    def world(k, color='#ffffff', strength=0.3):
        w = C.scene.world or D.worlds.new('w')
        C.scene.world = w
        if not w.node_tree:
            w.use_nodes = True
        b = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND')
        b.inputs[0].default_value = rgb(color)
        b.inputs[1].default_value = strength

    def studio(k, kind='suave', accent='#ffffff'):
        """suave: produto em fundo claro · drama: escuro com contraluz · cromo: faixas de luz longas para o reflexo desenhar a forma"""
        if kind == 'suave':
            k.world('#ffffff', 0.55)
            k.area((-4, -5, 6), 5, 520)
            k.area((5, -3, 2), 4, 160)
            k.area((1, 5, 5), 3, 300)
        elif kind == 'drama':
            k.world('#0a0c14', 0.4)
            k.area((-4, -4, 5), 2.5, 420)
            k.area((4.5, 3, 3), 2, 700, accent)
            k.area((-4, 4, 1), 2, 300)
        else:
            k.world('#000000', 1)
            k.reflexo()
            for x, y, z, sx, sy, p in (
                (-3.6, -3.5, 1.5, 1.9, 7, 620),
                (3.8, -2.2, 1, 1, 7, 460),
                (0, -2, 5.5, 6, 2.2, 560),
                (0, 4.5, 2, 7, 2, 600),
                (-1.2, -6, -3.2, 6, 1.2, 220),
                (1.5, -7, 3.5, 1.2, 3, 160),
            ):
                o = k.area((x, y, z), 1, p, accent if x > 3 else '#ffffff')
                o.data.shape = 'RECTANGLE'
                o.data.size = sx
                o.data.size_y = sy

    def reflexo(
        k, scale=1.7, dist=1.6
    ):  # ambiente de manchas claras e escuras: sem algo para refletir, metal fica cinza chapado
        n = C.scene.world.node_tree
        c = n.nodes.new('ShaderNodeTexCoord')
        t = n.nodes.new('ShaderNodeTexNoise')
        q = n.nodes.new('ShaderNodeValToRGB')
        t.inputs['Scale'].default_value = scale
        t.inputs['Distortion'].default_value = dist
        t.inputs['Detail'].default_value = 1
        e = q.color_ramp.elements
        e[0].position = 0.42
        e[0].color = (0.004, 0.005, 0.008, 1)
        e[1].position = 0.68
        e[1].color = (0.75, 0.8, 0.9, 1)
        n.links.new(c.outputs['Generated'], t.inputs['Vector'])
        n.links.new(t.outputs[0], q.inputs[0])
        n.links.new(q.outputs[0], next(x for x in n.nodes if x.type == 'BACKGROUND').inputs[0])

    def cam(k, loc=(0, -7, 1), target=(0, 0, 0), lens=70, fstop=None):
        c = C.scene.camera
        if not c:
            c = D.objects.new('cam', D.cameras.new('cam'))
            C.scene.collection.objects.link(c)
            C.scene.camera = c
        c.location = loc
        c.data.lens = lens
        k.aim(c, target)
        if fstop:
            c.data.dof.use_dof = True
            c.data.dof.focus_distance = (Vector(target) - Vector(loc)).length
            c.data.dof.aperture_fstop = fstop
        return c

    def rot(k, o=None, x=0, y=0, z=0):
        (o or k.root).rotation_euler = tuple(math.radians(a) for a in (x, y, z))


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1 :] if '--' in sys.argv else sys.argv[1:]
    a = argparse.ArgumentParser(prog='blender3d.py')
    a.add_argument('cena')
    a.add_argument('out')
    for f, t, d in (
        ('still', str, None),
        ('fps', float, 30),
        ('size', str, '900'),
        ('samples', int, 24),
        ('ini', float, 0),
        ('dur', float, None),
        ('var', str, ''),
        ('blend', str, None),
    ):
        a.add_argument('--' + f, type=t, default=d)
    for f in ('gpu', 'jpg', 'continua'):
        a.add_argument('--' + f, action='store_true')
    A = a.parse_args(argv)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C = bpy.context
    D = bpy.data
    s = C.scene
    r = s.render
    w, _, h = A.size.partition('x')
    r.resolution_x = int(w)
    r.resolution_y = int(h or w)
    r.resolution_percentage = 100
    r.engine = 'CYCLES'
    s.cycles.samples = A.samples
    s.cycles.use_denoising = True
    s.cycles.seed = 7
    s.cycles.max_bounces = 6
    s.cycles.transmission_bounces = 6
    r.use_persistent_data = True
    r.film_transparent = not A.jpg
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    r.image_settings.file_format = 'JPEG' if A.jpg else 'PNG'
    r.image_settings.color_mode = 'RGB' if A.jpg else 'RGBA'
    r.image_settings.quality = 94
    casas, ext = (5, 'jpg') if A.jpg else (4, 'png')
    if A.gpu:
        p = bpy.context.preferences.addons['cycles'].preferences
        for ty in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
            try:
                p.compute_device_type = ty
                p.get_devices()
            except Exception:
                continue
            if any(d.type == ty for d in p.devices):
                for d in p.devices:
                    d.use = True
                s.cycles.device = 'GPU'
                print('GPU:', ty)
                break
        else:
            print('Nenhuma GPU encontrada; usando CPU')
    sp = importlib.util.spec_from_file_location('cena', A.cena)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # a cena pode importar tijolos.py
    M = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(M)
    k = Kit()
    M.build(k, A.var)
    if not s.camera:
        k.cam()
    M.seek(0, k, A.var)
    if A.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.blend))
    o = pathlib.Path(A.out).resolve()
    o.mkdir(parents=True, exist_ok=True)
    ts = (
        [float(x) for x in A.still.split(',')]
        if A.still
        else [A.ini + i / A.fps for i in range(round((A.dur or M.DURATION - A.ini) * A.fps))]
    )
    t0, feitos, marcas = time.time(), 0, []
    for i, t in enumerate(ts):
        marcas.append(M.seek(t, k, A.var))
        alvo = o / f'{i:0{casas}d}.{ext}'
        if A.continua and alvo.exists():
            continue
        parcial = o / f'parcial.{ext}'  # só vira quadro depois de pronto
        r.filepath = str(parcial)
        bpy.ops.render.render(write_still=True)
        parcial.replace(alvo)
        feitos += 1
        if feitos in (1, 3) or feitos % 20 == 0:
            s1 = (time.time() - t0) / feitos
            print(f'~{s1:.1f} s por quadro, {i + 1}/{len(ts)}, faltam {s1 * (len(ts) - i - 1) / 60:.0f} min', flush=True)
    if any(marcas):
        nome = o.name.replace('-', '_').upper()
        (o / 'marcas.js').write_text(
            f'const MARCAS_{nome}=' + json.dumps([{a: [round(x, 1) for x in v] for a, v in (m or {}).items()} for m in marcas], separators=(',', ':')) + ';'
        )
    if not A.still:
        for p in o.glob(f'[0-9]*.{ext}'):
            if int(p.stem) >= len(ts):
                p.unlink()  # sobras de um render anterior mais longo
        (o / 'info.json').write_text(json.dumps({'n': len(ts), 'fps': A.fps, 'ini': 0 if A.jpg else A.ini, 'dur': len(ts) / A.fps}))
    print(o, len(ts), 'quadros')
