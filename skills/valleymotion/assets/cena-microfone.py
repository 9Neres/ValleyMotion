# Cena de exemplo para blender3d.py. Microfone que se monta: peças soltas em t=0, montado em ~1.3 s, girando sempre
import math
import bpy

DURATION = 2.6


def e(x):
    x = max(0, min(1, x))
    return 1 - (1 - x) ** 4


def build(k, var):
    preto = k.mat('metal', '#15161a', bump=0.03, scale=220)
    aco = k.mat('cromo', '#c9ced8')
    ouro = k.mat('metal', '#e8501f', Roughness=0.25)
    malha = k.mat('metal', '#8d939e', Roughness=0.3)
    esp = k.mat('fosco', '#0a0a0b')
    # globo: malha de arame de verdade
    bpy.ops.mesh.primitive_uv_sphere_add(segments=44, ring_count=30, radius=0.62)
    o = bpy.context.object
    o.scale = (1, 1, 1.08)
    w = o.modifiers.new('w', 'WIREFRAME')
    w.thickness = 0.022
    k.reg(o, 'globo', malha)
    k.sphere('espuma', 0.55, (0, 0, 0), esp, (1, 1, 1.05))
    k.lathe('anel', [(0.42, -0.07), (0.56, -0.07), (0.58, 0), (0.56, 0.07), (0.42, 0.07)], aco, sub=1)
    k.lathe('capsula', [(0.02, -0.05), (0.3, -0.05), (0.3, 0.05), (0.02, 0.05)], ouro, sub=1)
    k.lathe(
        'corpo',
        [
            (0.02, -1.95),
            (0.27, -1.95),
            (0.285, -1.85),
            (0.33, -1.0),
            (0.4, -0.4),
            (0.5, -0.02),
            (0.5, 0.02),
            (0.02, 0.02),
        ],
        preto,
        sub=2,
    )
    k.lathe('aro', [(0.29, -0.03), (0.345, -0.03), (0.345, 0.03), (0.29, 0.03)], ouro, sub=1)
    k.box('chave', (0.12, 0.05, 0.3), (0, -0.355, 0), aco, bevel=0.03)
    k.studio('cromo', '#ff8a5c')
    k.cam((0, -8.4, 0.6), (0, 0, -0.2), lens=66)


def seek(t, k, var):
    if var == 'm1':
        k.cam((0.9, -3.2, 1.3), (0, 0, 0.45), lens=80, fstop=1.2)
    if var == 'm2':
        k.cam((-1.6, -2.4, -0.3), (0, 0, -0.5), lens=70, fstop=1.4)
    if var == 'm3':
        k.cam((0, -1.9, 2.6), (0, 0, 0.55), lens=70, fstop=1.2)
    P = {
        'globo': (0.42, 1.2, 0),
        'espuma': (0.42, 1.2, 0),
        'capsula': (0.1, 0.25, 0.1),
        'anel': (0.02, -0.05, 0.15),
        'corpo': (-0.08, -0.75, 0.2),
        'aro': (-1.05, -1.0, 0.25),
        'chave': (-0.62, -0.7, 0.3),
    }
    for n, (z, dz, at) in P.items():
        q = 1 - e((t - at) / 1.05)
        o = k.obj[n]
        o.location.z = z + dz * q
        if n == 'capsula':
            o.rotation_euler = (math.radians(90 * q), 0, 0)
    k.obj['chave'].location.y = -0.35 - 0.5 * (1 - e((t - 0.3) / 1.05))
    k.rot(x=8, y=-16 + 4 * math.sin(t * 1.4), z=-40 + t * 46)
