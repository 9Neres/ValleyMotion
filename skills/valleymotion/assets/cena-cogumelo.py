# Cena de exemplo para blender3d.py: um cogumelo, vários materiais (--var fosco|cromo|borracha|vidro)
DURATION = 6
import math


def build(k, var):
    v = var or 'fosco'
    cap = {
        'fosco': ('fosco', '#ff5a36'),
        'cromo': ('cromo', '#e8ecf2'),
        'borracha': ('borracha', '#0d0f14'),
        'vidro': ('vidro', '#ffb49e'),
    }[v]
    stem = {
        'fosco': ('fosco', '#f1efe8'),
        'cromo': ('cromo', '#e8ecf2'),
        'borracha': ('borracha', '#0d0f14'),
        'vidro': ('vidro', '#ffffff'),
    }[v]
    m = k.mat(*cap, bump=0.05 if v in ('fosco', 'borracha') else 0)
    n = k.mat(*stem)
    k.lathe(
        'caule',
        [(0.02, -1.25), (0.4, -1.25), (0.5, -1.12), (0.46, -0.8), (0.36, -0.3), (0.36, 0.15), (0.02, 0.16)],
        n,
    )
    k.lathe(
        'chapeu',
        [
            (0.3, 0.0),
            (0.95, -0.12),
            (1.22, -0.02),
            (1.28, 0.16),
            (1.17, 0.5),
            (0.88, 0.83),
            (0.48, 1.04),
            (0.02, 1.1),
        ],
        m,
    )
    dot = (
        k.mat('borracha' if v == 'borracha' else 'fosco', '#ff3b30' if v == 'borracha' else '#f1efe8')
        if v != 'cromo'
        else n
    )
    for a, h, r in (
        (-90, 0.42, 0.24),
        (-28, 0.62, 0.17),
        (-150, 0.66, 0.18),
        (35, 0.36, 0.22),
        (95, 0.5, 0.25),
        (160, 0.4, 0.2),
        (215, 0.45, 0.17),
        (-62, 0.9, 0.1),
    ):  # pintas pousadas na superfície
        R = 1.2 * math.sqrt(max(0, 1 - (h / 1.1) ** 2.1))
        q = math.radians(a)
        o = k.sphere(f'p{a}', r, (R * math.cos(q), R * math.sin(q), h), dot, (1, 1, 0.35))
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, math.atan2(R, h * 1.1), q)
    k.studio(
        {'fosco': 'drama', 'cromo': 'cromo', 'borracha': 'cromo', 'vidro': 'suave'}[v],
        '#ff8a66' if v != 'cromo' else '#9fb4ff',
    )
    k.cam((0, -7.2, 1.1), (0, 0, -0.08), lens=72)


def seek(t, k, var):
    k.rot(x=6 * math.sin(t * 2.2), y=10 * math.sin(t * 1.7 + 0.5), z=40 + t * 110)
