# Cena de exemplo para blender3d.py: um cogumelo, vários materiais (--var fosco|cromo|borracha|vidro)
DURATION=6
import math
def build(k,var):
    v=var or 'fosco'
    cap={'fosco':('fosco','#ff5a36'),'cromo':('cromo','#e8ecf2'),'borracha':('borracha','#0d0f14'),'vidro':('vidro','#ffb49e')}[v]
    stem={'fosco':('fosco','#f1efe8'),'cromo':('cromo','#e8ecf2'),'borracha':('borracha','#0d0f14'),'vidro':('vidro','#ffffff')}[v]
    m=k.mat(*cap,bump=.05 if v in('fosco','borracha') else 0);n=k.mat(*stem)
    k.lathe('caule',[(.02,-1.25),(.4,-1.25),(.5,-1.12),(.46,-.8),(.36,-.3),(.36,.15),(.02,.16)],n)
    k.lathe('chapeu',[(.3,.0),(.95,-.12),(1.22,-.02),(1.28,.16),(1.17,.5),(.88,.83),(.48,1.04),(.02,1.1)],m)
    dot=k.mat('borracha' if v=='borracha' else 'fosco','#ff3b30' if v=='borracha' else '#f1efe8') if v!='cromo' else n
    for a,h,r in((-90,.42,.24),(-28,.62,.17),(-150,.66,.18),(35,.36,.22),(95,.5,.25),(160,.4,.2),(215,.45,.17),(-62,.9,.1)): # pintas pousadas na superfície
        R=1.2*math.sqrt(max(0,1-(h/1.1)**2.1));q=math.radians(a);o=k.sphere(f'p{a}',r,(R*math.cos(q),R*math.sin(q),h),dot,(1,1,.35));o.rotation_mode='XYZ';o.rotation_euler=(0,math.atan2(R,h*1.1),q)
    k.studio({'fosco':'drama','cromo':'cromo','borracha':'cromo','vidro':'suave'}[v],'#ff8a66' if v!='cromo' else '#9fb4ff')
    k.cam((0,-7.2,1.1),(0,0,-.08),lens=72)
def seek(t,k,var):
    k.rot(x=6*math.sin(t*2.2),y=10*math.sin(t*1.7+.5),z=40+t*110)
