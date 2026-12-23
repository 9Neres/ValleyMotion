# Cena de exemplo para blender3d.py. Microfone que se monta: peças soltas em t=0, montado em ~1.3 s, girando sempre
import math
import bpy
DURATION=2.6
def e(x):x=max(0,min(1,x));return 1-(1-x)**4
def build(k,var):
    preto=k.mat('metal','#15161a',bump=.03,scale=220);aco=k.mat('cromo','#c9ced8');ouro=k.mat('metal','#e8501f',Roughness=.25);malha=k.mat('metal','#8d939e',Roughness=.3);esp=k.mat('fosco','#0a0a0b')
    # globo: malha de arame de verdade
    bpy.ops.mesh.primitive_uv_sphere_add(segments=44,ring_count=30,radius=.62);o=bpy.context.object;o.scale=(1,1,1.08);w=o.modifiers.new('w','WIREFRAME');w.thickness=.022;k.reg(o,'globo',malha)
    k.sphere('espuma',.55,(0,0,0),esp,(1,1,1.05))
    k.lathe('anel',[(.42,-.07),(.56,-.07),(.58,0),(.56,.07),(.42,.07)],aco,sub=1)
    k.lathe('capsula',[(.02,-.05),(.3,-.05),(.3,.05),(.02,.05)],ouro,sub=1)
    k.lathe('corpo',[(.02,-1.95),(.27,-1.95),(.285,-1.85),(.33,-1.0),(.4,-.4),(.5,-.02),(.5,.02),(.02,.02)],preto,sub=2)
    k.lathe('aro',[(.29,-.03),(.345,-.03),(.345,.03),(.29,.03)],ouro,sub=1)
    k.box('chave',(.12,.05,.3),(0,-.355,0),aco,bevel=.03)
    k.studio('cromo','#ff8a5c');k.cam((0,-8.4,.6),(0,0,-.2),lens=66)
def seek(t,k,var):
    if var=='m1':k.cam((.9,-3.2,1.3),(0,0,.45),lens=80,fstop=1.2)
    if var=='m2':k.cam((-1.6,-2.4,-.3),(0,0,-.5),lens=70,fstop=1.4)
    if var=='m3':k.cam((0,-1.9,2.6),(0,0,.55),lens=70,fstop=1.2)
    P={'globo':(.42,1.2,0),'espuma':(.42,1.2,0),'capsula':(.1,.25,.1),'anel':(.02,-.05,.15),'corpo':(-.08,-.75,.2),'aro':(-1.05,-1.0,.25),'chave':(-.62,-.7,.3)}
    for n,(z,dz,at) in P.items():
        q=1-e((t-at)/1.05);o=k.obj[n];o.location.z=z+dz*q
        if n=='capsula':o.rotation_euler=(math.radians(90*q),0,0)
    k.obj['chave'].location.y=-.35-.5*(1-e((t-.3)/1.05))
    k.rot(x=8,y=-16+4*math.sin(t*1.4),z=-40+t*46)
