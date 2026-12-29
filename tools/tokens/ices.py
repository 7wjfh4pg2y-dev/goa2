"""ice for Tali: clear hard planes over snow"""
from hand import *
def snow(g,h=0): return blob('frost',[((math.cos(a)*1.25,math.sin(a)*1.1,-.72+.07*math.sin(a*5)),(.44,.38,.28)) for a in [2*math.pi*k/13 for k in range(13)]]+[((0,0,-1.0+h),(1.85,1.65,.36))],g['frost'],vox=.05,smooth=3)
def bit(g,bm,mt,m=None,seed=0,rough=.006): return done(g,bm,mt,m,rough,seed=seed,name='ice')
def cr(g,b,d,L,r,seed,mt='icea',k=.8): return crystal(g,b,d,L,r,seed,mt)
def icicle(g,p,L,r,seed,mt='icea',bend=0):
    random.seed(seed); x,y,z=p; b=bend+random.uniform(-.04,.04); return horn(g,[(x,y,z+.12),(x+b*.3,y,z-L*.35),(x+b*.7,y,z-L*.7),(x+b,y,z-L)],[r,r*.78,r*.42,.006],seed,mt,5,seed=seed,vox=None,smooth=None,cells=((.4,.004,.0),),grit=.0,flakes=0) if False else horn(g,[(x,y,z+.12),(x+b*.3,y,z-L*.35),(x+b*.7,y,z-L*.7),(x+b,y,z-L)],[r,r*.78,r*.42,.006],seed,mt,5,vox=None,smooth=None,cells=((.4,.004,.0),),grit=.0)
def shards(g,P,seed,mts=('icea','iceb')):
    for k,(x,z,l) in enumerate(P): random.seed(seed+k); crystal(g,(x,-.3,z),(random.uniform(-.7,.7),-.2,1),l,l*.26,seed*7+k,mts[k%len(mts)])
def base(g,X,seed=0):
    return [crystal(g,(x,y,-.78),(dx,y*.35,1),L,r,seed+k*3,'icea' if k%2 else 'iceb') for k,(x,y,dx,L,r) in enumerate(X)]
def lathe(g,prof,sides,mts,T,ph=.3):
    """rings of (radius, z); mts[i] colours the band between ring i and i+1"""
    out=[]
    for i,mt in enumerate(mts):
        (r0,z0),(r1,z1)=prof[i],prof[i+1]; v=[(r*math.cos(2*math.pi*(j+ph)/sides),r*math.sin(2*math.pi*(j+ph)/sides),z) for r,z in ((r0,z0),(r1,z1)) for j in range(sides)]; o=mesh('band'+mt,v,[(j,(j+1)%sides,sides+(j+1)%sides,sides+j) for j in range(sides)]+[tuple(range(sides))[::-1],tuple(range(sides,2*sides))],g[mt]); o.matrix_world=T; out.append(o)
    return out
def slab(g,T,c,s,seed,mt,rot=(0,0,0),ch=9,dep=(.05,.22),cuts=(),S=None):
    """a clean block of ice; cuts = extra planes [(point, normal)] that shape it"""
    bm=box_(s)
    for p,n in cuts: cut(bm,V(p),V(n).normalized())
    chip(bm,ch,(dep[0]*min(s),dep[1]*min(s)),seed); o=done(g,bm,mt,T@place(c,rot),.007,seed=seed,name='ice')
    if S is not None: S.append(o)
    return o
def chunks(g,P,seed):
    for k,(x,y,z,r) in enumerate(P): o=done(g,hull((r,r*.8,r*.75),seed+k,9,(.62,1),6),'icea' if k%2 else 'iceb',place((x,y,z),(k*40,k*25,k*70)),.005,seed=k)
def slivers(g,P,seed):
    """splinters thrown up, long and bright enough to read"""
    for k,(x,z,l) in enumerate(P): random.seed(seed+k); a=x*.45+random.uniform(-.25,.25); d=V((a,-.1,1)).normalized(); crystal(g,V((x,-.4,z))-d*l/2,d,l,l*.20,seed*7+k,'icea')
