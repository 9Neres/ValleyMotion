#!/usr/bin/env python3
"""sound.py film.json saida.wav [--music trilha] [--no-base]   mixa SFX + base/trilha
   sound.py --catalogo saida.wav                               todos os sons em sequência, com os tempos impressos
Cue: {t, type | file, gain=1, pan=0 ou [de,para], pitch=0 (semitons), dur, space (0-1, reverb), at (pico do file, s)}
O ponto forte de cada som cai em cue.t. Tudo sintetizado com semente fixa: mesmo filme, mesmo áudio."""
import json,sys,subprocess,argparse,wave,pathlib,numpy as np
SR=48000;TAU=2*np.pi;rng=np.random.default_rng(7)
T=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rng.standard_normal(int(d*SR))
norm=lambda x:x/(np.abs(x).max()+1e-9)
def sat(x,g=2.):                                 # saturação + camada de harmônicos: faz o grave existir em alto-falante de celular
    y=np.tanh(norm(x)*g);return y+1.1*norm(bp(np.tanh(norm(x)*g*3+.4),190,1100))*np.abs(norm(x))**.5
osc=lambda f:np.sin(TAU*np.cumsum(f)/SR)         # f: vetor de frequência
def bp(x,lo,hi):
    f=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR)
    return np.fft.irfft(f*np.exp(-(np.maximum(0,lo-q)/(lo*.3+1))**2-(np.maximum(0,q-hi)/(hi*.3+1))**2),len(x))
def air(d,f0,f1,w=.7,n=9):
    """ruído com centro de frequência f0→f1 (Hz, ou função de k): é o que dá sensação de deslocamento"""
    k=T(d)/d;c=np.log2(f0(k) if callable(f0) else f0*(f1/f0)**k);x=nz(d);o=0
    for b in np.linspace(np.log2(120),np.log2(11000),n):o=o+norm(bp(x,2**(b-.45),2**(b+.45)))*np.exp(-((b-c)/w)**2)
    return o
def bell(d,f,parts,dec):t=T(d);return sum(a*np.sin(TAU*f*r*t+i)*np.exp(-t*dec*(1+.55*i)) for i,(r,a) in enumerate(parts))*np.minimum(1,t*400)
def seq(d,items):
    o=np.zeros(int(d*SR))
    for t0,x in items:i=int(t0*SR);x=x[:len(o)-i];o[i:i+len(x)]+=x
    return o
def soft(x,a=.004,b=.02):
    n,m=int(a*SR),int(b*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m);return x
S={};G={};D={};V={}
def sfx(g,d,space=0.):
    def w(f):S[f.__name__]=f;G[f.__name__]=g;D[f.__name__]=d;V[f.__name__]=space;return f
    return w
# ---------- ar / movimento
@sfx(.32,.5,.08)
def whoosh(d):k=T(d)/d;return air(d,350,3800)*np.where(k<.6,(k/.6)**3,((1-k)/.4)**2),.6*d
@sfx(.24,.2)
def swish(d):k=T(d)/d;return air(d,1800,6500)*np.sin(np.pi*k**.8)**2,.42*d
@sfx(.36,1.,.2)
def flyby(d):
    k=T(d)/d;c=lambda k:2600*2**(-1.6/(1+np.exp(-(k-.5)*22)));e=1/(1+((k-.5)*9)**2)
    return (norm(air(d,c,0))+.5*osc(c(k)/14)+.25*osc(c(k)/7))*e*np.sin(np.pi*k)**.5,.5*d
@sfx(.3,.7,.1)
def reverse(d):k=T(d)/d;return soft(air(d,500,5000)*k**4+.35*osc(110+330*k**2)*k**5,.004,.006),d
# ---------- impacto
@sfx(.7,.9,.1)
def hit(d):t=T(d);return .75*sat(osc(42+90*np.exp(-t*28))*np.exp(-t*5.5),1.8)+.35*norm(bp(nz(d),100,3000))*np.exp(-t*22),0
@sfx(.5,.28)
def punch(d):t=T(d);return sat(osc(70+190*np.exp(-t*60))*np.exp(-t*20),2.5)+.5*norm(bp(nz(d),700,4500))*np.exp(-t*70),0
@sfx(.75,2.2,.25)
def boom(d):t=T(d);return sat(osc(30+75*np.exp(-t*12))*np.exp(-t*2),3)+.25*norm(bp(nz(d),60,700))*np.exp(-t*5),0
@sfx(.5,2.2,.35)
def braam(d):
    t=T(d);e=np.minimum(1,t*30)*np.exp(-t*1.5);o=0
    for det in(-.006,0,.007):
        for h in range(1,15):o=o+np.sin(TAU*55*(1+det)*h*t+h*h)/h*np.exp(-t*h*.22)
    return sat(o*e,2.6)*e+.3*norm(osc(27.5+0*t)*e),.03
@sfx(.42,1.1,.25)
def slam(d):t=T(d);return bell(d,310,[(1,1),(1.47,.8),(2.09,.7),(2.56,.5),(3.42,.45),(4.91,.3)],4.5)*.5+.8*norm(bp(nz(d),200,6000))*np.exp(-t*30)+.7*osc(50+80*np.exp(-t*30))*np.exp(-t*9),0
@sfx(.6,2.8,.35)
def thunder(d):
    t=T(d);crack=sum(np.where(t>=a,np.exp(-np.maximum(0,t-a)*r),0)*g for a,r,g in((0,38,1),(.05,30,.7),(.13,22,.55),(.24,14,.4)))
    slow=np.interp(t,np.arange(0,d+.12,.12),.35+.65*rng.random(len(np.arange(0,d+.12,.12))))
    return norm(bp(nz(d),250,7000))*crack+1.1*norm(bp(nz(d),35,190))*slow*np.minimum(1,t*9)*np.exp(-t*1.5),0
@sfx(.3,.8,.2)
def shatter(d):
    t=T(d);it=[(0,norm(bp(nz(.09),2500,12000))*np.exp(-T(.09)*45))]
    for i in range(26):it.append((.3*rng.random()**1.6+.01,bell(.3,2200+5200*rng.random(),[(1,1),(1.51,.5)],18+20*rng.random())*.3*rng.random()))
    return seq(d,it),0
# ---------- tensão
@sfx(.22,1.)
def riser(d):k=T(d)/d;return soft(norm(air(d,500,7500))*k**3+.3*osc(180+700*k**2)*k**2+.2*osc(181.5+706*k**2)*k**2,.01,.006),d
@sfx(.4,1.2,.15)
def downer(d):k=T(d)/d;return norm(osc(700*2**(-4.2*k**.7)))*(1-k)**1.3+.3*norm(air(d,5000,250))*(1-k)**2,0
@sfx(.55,.5)
def heartbeat(d):
    b=lambda f:(lambda t:sat(osc(f+40*np.exp(-t*50))*np.exp(-t*20),2.6))(T(.24))
    return seq(d,[(0,b(52)),(.2,.7*b(46))]),0
@sfx(.2,2.,.3)
def drone(d):
    t=T(d);k=t/d;return sum(np.sin(TAU*f*t+i)*(.6+.4*np.sin(TAU*(.3+.17*i)*t)) for i,f in enumerate((55,55.6,82.4,110.9,164.2)))*np.minimum(1,k*5)*np.minimum(1,(1-k)*5),0
@sfx(.2,.09)
def clock(d):t=T(d);return bell(d,1750,[(1,1),(2.7,.6)],75)+.5*norm(bp(nz(d),2500,8000))*np.exp(-t*220),0
# ---------- interface
@sfx(.16,.05)
def tick(d):t=T(d);return norm(bp(nz(d),2500,9000))*np.exp(-t*160)+.4*np.sin(TAU*2100*t)*np.exp(-t*140),0
@sfx(.1,.06)
def key(d):t=T(d);return norm(bp(nz(d),900,5000))*np.exp(-t*120)+.3*np.sin(TAU*(240+60*rng.random())*t)*np.exp(-t*90),0
@sfx(.24,.13)
def click(d):c=lambda f:norm(bp(nz(.03),f,f*3.5))*np.exp(-T(.03)*260);return seq(d,[(0,c(1500)),(.065,.55*c(2300))]),0
@sfx(.26,.14)
def pop(d):t=T(d);return osc(380+500*np.exp(-t*40))*np.exp(-t*34),0
@sfx(.2,.7,.2)
def notify(d):b=lambda f:bell(.5,f,[(1,1),(2,.35),(3.01,.12)],8);return seq(d,[(0,b(1318.5)),(.11,b(1760))]),0
@sfx(.2,.9,.2)
def success(d):b=lambda f:bell(.6,f,[(1,1),(2,.3)],7);return seq(d,[(i*.075,b(f)) for i,f in enumerate((784,987.8,1174.7,1568))]),0
@sfx(.22,.4)
def error(d):b=lambda f:soft(sat(sum(np.sin(TAU*f*h*T(.14))/h for h in(1,3,5)),1.5),.004,.03);return seq(d,[(0,b(196)),(.17,b(155.6))]),0
# ---------- brilho
@sfx(.16,1.4,.3)
def shimmer(d):t=T(d);return sum(np.sin(TAU*f*t+i)*np.exp(-t*(2.5+i)) for i,f in enumerate((1174.7,1760,2349.3,3520)))*np.minimum(1,t*60),0
@sfx(.17,1.2,.35)
def sparkle(d):
    sc=(1568,1760,2093,2349,2637,3136,3520,4186)
    return seq(d,[(i*.045+.02*rng.random()*(i>0),bell(.4,sc[(i*3)%8]*(1+(i>7)),[(1,1),(2.76,.3)],14)*(1-i/16)) for i in range(14)]),0
@sfx(.24,2.4,.35)
def chime(d):return bell(d,880,[(1,1),(2,.6),(2.76,.4),(5.4,.22),(8.93,.1)],1.7),0
# ---------- digital
@sfx(.18,.22)
def glitch(d):t=T(d);return norm(bp(nz(d),1500,9000))*(np.sin(TAU*38*t)>0)*np.exp(-t*7),0
@sfx(.18,.6)
def scan(d):t=T(d);k=t/d;return soft(osc(900+1500*k)*(.55+.45*np.sin(TAU*46*t))+.25*norm(air(d,2000,7000)),.03,.12),0
@sfx(.14,.6)
def data(d):
    f=2**(rng.integers(0,20,int(d/.03)+1)/12)*900;return soft(np.sin(TAU*np.repeat(f,int(.03*SR))[:int(d*SR)]*T(d))*((T(d)%.03)<.02),.004,.04),0
@sfx(.28,.8,.15)
def powerup(d):k=T(d)/d;return soft(sat(osc(90*2**(3.2*k**1.5))+.4*osc(180.8*2**(3.2*k**1.5)),1.6)*k**.7,.01,.05),.93*d
@sfx(.28,.8,.1)
def powerdown(d):k=T(d)/d;return sat(osc(620*2**(-3.4*k**.8))+.4*osc(1244*2**(-3.4*k**.8)),1.6)*(1-k)**.8,0
# ---------- objeto
@sfx(.3,.16,.05)
def shutter(d):c=lambda lo,hi,q:norm(bp(nz(.05),lo,hi))*np.exp(-T(.05)*q);return seq(d,[(0,c(900,6000,110)),(.022,.4*c(3000,9000,200)),(.085,.8*c(600,4500,130))]),0
@sfx(.26,.4,.15)
def drop(d):t=T(d);return osc(520+1100*np.minimum(1,t*14)**2)*np.exp(-t*17)*np.minimum(1,t*300)+.3*np.sin(TAU*340*t)*np.exp(-t*30),0
@sfx(.22,.3)
def paper(d):
    t=T(d);g=np.interp(t,np.arange(0,d+.012,.012),rng.random(len(np.arange(0,d+.012,.012)))**2);return norm(bp(nz(d),1800,9500))*g*np.sin(np.pi*t/d)**.7,.4*d
@sfx(.2,.8,.15)
def coin(d):b=lambda f,q:bell(.7,f,[(1,1),(2.4,.5),(3.9,.3)],q);return seq(d,[(0,.6*b(2093,20)),(.07,b(2793.8,6))]),0
@sfx(.24,.6)
def boing(d):t=T(d);return osc(210+90*np.sin(TAU*13*t)*np.exp(-t*5)+120*t)*np.exp(-t*6)+.3*osc(420+180*np.sin(TAU*13*t)*np.exp(-t*5)+240*t)*np.exp(-t*8),0
# ---------- cinema (glissando grave de ~1,5 s e sopro abaixo de 900 Hz)
@sfx(.62,1.9,.2)
def subdrop(d):t=T(d);return sat(osc(30+88*np.exp(-t*1.9))*np.minimum(1,t*70)*np.exp(-t*1.25),2.2),0
@sfx(.34,.6,.12)
def sopro(d):k=T(d)/d;return (norm(air(d,140,900,.8))+.5*norm(bp(nz(d),45,160)))*np.sin(np.pi*k**.8)**2,.42*d
@sfx(.5,1.6,.45)
def swell(d):k=T(d)/d;return soft(sum(np.sin(TAU*f*T(d)+i)*(1+.3*np.sin(TAU*5*T(d)+i)) for i,f in enumerate((146.8,220,293.7,440,587.3)))*k**3+norm(air(d,300,5000))*k**4,.01,.01),d
@sfx(.2,.5)
def risco(d):                                  # lápis no papel: vai e volta, com grão
    t=T(d);k=t/d;v=np.abs(np.sin(np.pi*k*3+.5))**.6;g=np.interp(t,np.arange(0,d+.004,.004),.4+.6*rng.random(len(np.arange(0,d+.004,.004))));return soft(norm(bp(nz(d),1700,6500))*v*g+.25*norm(bp(nz(d),250,700))*v,.01,.05),0
@sfx(.16,.5)
def filme(d):return seq(d,[(i/18,norm(bp(nz(.03),700,5200))*np.exp(-T(.03)*190)*(.7+.3*rng.random())) for i in range(int(d*18))]),0
# ---------- combos: (desvio em s, som, ganho, extras). Uma linha no cues = camadas já alinhadas
C=dict(
 virada=[(0,'reverse',1,{}),(0,'hit',1,{}),(0,'swish',.6,{})],
 zoom=[(-.04,'whoosh',1,{}),(.0,'punch',.7,{})],
 revelacao=[(0,'riser',1,{'dur':1.2}),(0,'thunder',.8,{}),(0,'boom',.8,{})],
 logo=[(0,'reverse',.8,{}),(0,'boom',.75,{}),(.03,'chime',1,{}),(.12,'sparkle',.7,{})],
 trailer=[(0,'braam',1,{}),(0,'boom',.8,{}),(0,'slam',.35,{})],
 foto=[(0,'shutter',1,{}),(.06,'swish',.5,{})],
 toque=[(0,'click',1,{}),(.05,'pop',.7,{})],
 cartao=[(-.03,'swish',.7,{}),(.05,'pop',.8,{})],
 estilhaco=[(0,'punch',.9,{}),(0,'shatter',1,{})],
 corte=[(0,'sopro',1,{}),(0,'tick',.5,{})],
 queda=[(0,'sopro',.9,{}),(0,'subdrop',1,{})],
 traco=[(0,'risco',1,{})],
 clique=[(0,'shutter',.55,{}),(0,'sopro',.45,{})],
 colapso=[(0,'reverse',1,{'dur':.5}),(0,'drop',.7,{})])
GRAVES={'subdrop','hit','boom','braam','slam','thunder','punch'}

def shift(x,semi,pk):                      # altura (muda também a duração, como fita)
    r=2**(semi/12);n=int(len(x)/r);return np.interp(np.arange(n)*r,np.arange(len(x)),x),pk/r
def load(p,ch=1):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',str(p),'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True)
    if r.returncode:sys.exit(f'Não consegui ler o áudio {p}: '+r.stderr.decode()[-200:])
    x=np.frombuffer(r.stdout,np.float32).astype(float);return x if ch==1 else x.reshape(-1,ch)
def expand(cues):
    out=[]
    for c in cues:
        if 'file' not in c and c.get('type') in C:
            for dt,ty,g,ex in C[c['type']]:
                e={**ex,'t':c['t']+dt,'type':ty,'gain':g*c.get('gain',1),'pan':c.get('pan',0),'pitch':c.get('pitch',0),'de':c['type']}
                if 'space' in c:e['space']=c['space']
                out.append(e)
        else:out.append(c)
    return out
def add(buf,x,t,g=1,pan=0):
    i=int(round(t*SR));s=max(0,-i);i=max(0,i);n=min(len(x)-s,len(buf)-i)
    if n<=0:return
    p=np.linspace(*pan,len(x))[s:s+n] if isinstance(pan,(list,tuple)) else np.full(n,float(pan))
    x=x[s:s+n]*g;a=(np.clip(p,-1,1)+1)*np.pi/4;buf[i:i+n,0]+=x*np.cos(a)*1.414;buf[i:i+n,1]+=x*np.sin(a)*1.414
def reverb(x,d=1.8):
    t=T(d);n=len(x)+len(t);L=1<<int(np.ceil(np.log2(n)));o=[]
    for ch in(0,1):
        ir=bp(np.random.default_rng(20+ch).standard_normal(len(t)),250,6500)*np.exp(-t*3.6);ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum())
        o.append(np.fft.irfft(np.fft.rfft(x[:,ch],L)*np.fft.rfft(ir,L),L)[:len(x)])
    return np.stack(o,1)
def avisos(F,cues):
    A=[];dur=F['duration'];big=sorted(c['t'] for c in F['cues'] if c.get('type') in {'hit','boom','braam','slam','thunder','virada','revelacao','logo','trailer'})
    big=[t for i,t in enumerate(big) if i==0 or t-big[i-1]>.1]
    if len(big)>max(2,dur*.45):A.append(f'{len(big)} impactos em {dur:g} s: se tudo bate, nada bate')
    for c in F['cues']:
        if not 0<=c['t']<=dur:A.append(f"{c.get('type',c.get('file'))} em {c['t']:g} s está fora do filme")
    ts=sorted(c['t'] for c in F['cues']);pts=[0]+ts+[dur]
    for a,b in zip(pts,pts[1:]):
        if b-a>2.5:A.append(f'{b-a:.1f} s sem nenhum efeito entre {a:.1f} e {b:.1f} s: é respiro de propósito?')
    for t in sorted({round(t,2) for t in ts}):
        n=len([1 for c in cues if abs(c['t']-t)<.02])
        if n>5:A.append(f'{n} camadas em {t:g} s: fica embolado, escolha 2 ou 3')
    return A
def mix(F,base_dir='.',music=None,base=True):
    N=int(F['duration']*SR);cues=expand(F['cues']);fx=np.zeros((N,2));send=np.zeros((N,2));duck=np.ones(N)
    for c in cues:
        ty=c.get('type')
        if 'file' in c:
            x=load(pathlib.Path(base_dir)/c['file']);x=norm(x)
            if 'dur' in c:x=soft(x[:int(c['dur']*SR)])
            pk=c['at'] if 'at' in c else 0;g=.5;sp=c.get('space',0)
        elif ty in S:x,pk=S[ty](float(c.get('dur',D[ty])));x=soft(norm(x),.0003,.006);g=G[ty];sp=c.get('space',V[ty])
        else:sys.exit(f"SFX desconhecido: {ty}. Existem: {', '.join(S)}. Combos: {', '.join(C)}")
        if c.get('pitch'):x,pk=shift(x,c['pitch'],pk)
        g*=c.get('gain',1);add(fx,x,c['t']-pk,g,c.get('pan',0))
        if sp:add(send,x,c['t']-pk,g*sp,c.get('pan',0))
        if ty in GRAVES and g>.25:
            i=max(0,int(c['t']*SR));m=min(N-i,int((.9 if ty in('boom','braam','thunder','subdrop') else .35)*SR))
            if m>0:duck[i:i+m]=np.minimum(duck[i:i+m],np.linspace(.35,1,m))
    if send.any():fx+=reverb(send)
    mus=np.zeros((N,2))
    if music:m=load(music,2)[:N];mus[:len(m)]=m*.6
    elif base:
        b=60/F['bpm'];root=[55,55,43.65,49]
        for i in range(int(F['duration']/b)+1):
            t0=i*b;t=T(.3);add(mus,osc(45+110*np.exp(-t*40))*np.exp(-t*11),t0,.42)
            h=norm(bp(nz(.05),7000,15000)*np.exp(-T(.05)*90));add(mus,h,t0+b/2,.07,.3);add(mus,h,t0+b*.75,.035,-.3)
            if i%4==0:
                d=b*4;t=T(d);f=root[(i//4)%4];env=np.minimum(1,t*8)*np.minimum(1,(d-t)*8)
                add(mus,(np.sin(TAU*f*t)*.22+sum(np.sin(TAU*f*k*t*(1+j*.0015))*.035 for j,k in enumerate((4,6,7.55,8))))*env*(.55+.45*((t%b)/b)**.6),t0)
    for a,z in F.get('mute',[]):                 # silêncio da base: [[de,até],...]
        i,j=int(a*SR),min(N,int(z*SR));r=min(int(.03*SR),max(1,(j-i)//2));g=np.zeros(max(0,j-i))
        if len(g):g[:r]=np.linspace(1,0,r);mus[i:j]*=g[:,None]
    y=mus*duck[:,None]+fx;f=min(N,int(.35*SR));y[-f:]*=np.linspace(1,0,f)[:,None];return np.tanh(y*1.1),avisos(F,cues)
def save(y,out):
    w=wave.open(str(out),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y/(np.abs(y).max()+1e-9)*.89*32767).astype('<i2').tobytes());w.close()
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('film');a.add_argument('out',nargs='?');a.add_argument('--music');a.add_argument('--no-base',action='store_true');a.add_argument('--catalogo',action='store_true');a.add_argument('--dir',default='.');A=a.parse_args()
    if A.catalogo:
        t=.3;cu=[]
        for n in [*S,*C]:
            pre=max([-dt+(S[x](e.get('dur',D[x]))[1]) for dt,x,_,e in C[n]] if n in C else [S[n](D[n])[1]]);dd=max([dt+D[x] for dt,x,_,_ in C[n]] if n in C else [D[n]])
            cu.append({'t':t+pre,'type':n});print(f'{t+pre:6.2f} s  {n}');t+=pre+min(dd,2.2)+.45
        y,_=mix({'duration':t+.5,'bpm':120,'cues':cu},base=False);save(y,A.out or A.film)
    else:
        y,av=mix(json.load(open(A.film)),A.dir,A.music,not A.no_base);save(y,A.out)
        for m in av:print('aviso de som:',m,file=sys.stderr)
