# Modelo para blender3d.py: 8 s de mesa de tijolos, uma estação por ideia. Troque os objetos pelo que a fala diz.
#   python3 blender3d.py cena-tijolos.py r/mesa --still 0.9,2.6,4.2,5.6,7.8 --size 432x768 --samples 12
#   python3 blender3d.py cena-tijolos.py r/mesa --jpg --fps 15 --size 1080x1920 --samples 32 --gpu
# Quem fala e quem lê a tela decide os tempos: use os instantes das palavras do voz.py em `at` e na câmera.
import os

from tijolos import CHECK, INTERROGACAO, Mesa

DURATION = 8
AQUI = os.path.dirname(os.path.abspath(__file__))
FOTOS = [os.path.join(AQUI, f) for f in ('foto1.jpg', 'foto2.jpg', 'foto3.jpg', 'foto4.jpg')]
ROSTO = ['..HHHHHH..', '.HHHHHHHH.', 'HHHHHHHHHH', 'HHSSSSSSHH', 'HSSSSSSSSH', 'SSKSSSSKSS', 'SSKSSSSKSS', '.SSSSSSSS.', '.SOSSSSOS.', '.SSOOOOSS.', '..SSSSSS..', '...SSSS...']
M = None


def montanha(x, larg, cor):
    return [(larg - l, 2, '#f4efe6' if l >= larg - 2 else cor, x, 0.95, 0.1 + l * 0.2, 0.2) for l in range(larg)]


def build(k, var):
    global M
    M = Mesa(k, estacoes=5)
    M.desenho(0, INTERROGACAO, at=0.1)
    M.seta(0, at=1.2)
    M.pilha(1, [(4, 5, c, (i - 1) * 0.8, 0.55, 0, 0.1) for i, c in enumerate(('#3f8f45', '#4d9f4c', '#37803f'))] + montanha(-0.62, 6, '#7a6a8a') + montanha(0.45, 7, '#6a5a7c'), at=1.7, cada=0.045)
    M.onda(2, at=3.0)
    M.mosaico(3, ROSTO, dict(H='#3a2115', S='#dc9c63', K='#17110f', O='#f2541b'), at=4.3)
    fotos = [f for f in FOTOS if os.path.exists(f)]  # ponha suas fotos ao lado deste arquivo
    if fotos:
        M.fotos(4, fotos, at=5.9)
        M.foco(at=7.1)
    else:
        M.desenho(4, CHECK, at=5.9, cores={'#': '#3c9150'})
    M.camera([(0, 0), (1.35, 1), (2.75, 2), (4.1, 3), (5.6, 4)])


def seek(t, k, var):
    return M.em(t)
