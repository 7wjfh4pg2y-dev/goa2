"""Wuk's three trees: palm, sapling, walker"""
from nat import *
def tm_():
    g=nm_()
    for n,c in (('banana','#ffd42e'),('bananb','#c98a14'),('pbark','#a8794a'),('sbark','#8fe0b0'),('wbark','#6a4a58'),('vine','#5aa83a'),('lglow','#c8ff7a'),('turf','#3f7a2e'),('blade','#7ab83a'),('bladel','#c8e85a'),('nut','#7a4a2a'),('lumen','#f8ffe0'),('earth','#3a2430')): g[n]=mat(n,c)
    return g
def frond(g,b,out,L,h,dr,seed,mt,n=17,ln=.46):
    """a palm frond: an arching rib with blades down both sides"""
    random.seed(seed); b=V(b); o=V(out).normalized(); f=lambda t:b+o*(L*t*(1-.18*t))+V((0,0,h*t-dr*t*t)); v=[];q=[]
    for i in range(n):
        t=.10+.90*i/(n-1); p=f(t); T=(f(min(t+.02,1.02))-f(t-.02)).normalized(); s=T.cross(V((0,0,1))); s=s.normalized() if s.length>.05 else V((0,1,0)); up=s.cross(T).normalized(); l=ln*(math.sin(math.pi*min(1,.18+.86*t))**.6)*random.uniform(.85,1.1); w=.052*(1-.4*t)
        for k in (1,-1):
            d=(s*k*.85+T*(.45+.7*t)+V((0,0,-.42))).normalized(); e=T*w; j=len(v); v+=[p-e,p+e,p+d*l*.55+e*1.25,p+d*l,p+d*l*.55-e*1.25,p+d*l*.5+up*w*.7]; q+=[(j,j+5,j+4),(j,j+1,j+5),(j+1,j+2,j+5),(j+5,j+2,j+3),(j+5,j+3,j+4)]
    mesh('frond',v,q,g[mt]); tube('rib',[f(k/6) for k in range(7)],[.045,.034,.012],g['leafc'],n=30,seg=8)
def blade(g,b,d,L,w,droop,mt,nrm=(0,-1,.4),n=9,pt=.9):
    """one broad leaf, folded along its rib, tip hanging"""
    b=V(b); d=V(d).normalized(); N=V(nrm); s=d.cross(N).normalized(); up=s.cross(d).normalized(); v=[];f=[]
    for i in range(n+1):
        t=i/n; p=b+d*L*t+V((0,0,-droop*L*t*t)); ww=w*math.sin(math.pi*min(1,t**.75))**pt+.002; v+=[p+s*ww+up*ww*.35,p,p-s*ww+up*ww*.35]
        if i: k=3*i; f+=[(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)]
    return mesh('blade',v,f,g[mt])
def coil(g,pts,c,r,a0,tw,w,mt,n=22,y=0):
    """a shoot that ends in a fiddlehead"""
    P=[V(p) for p in pts]
    for k in range(n): f=k/(n-1); a=math.radians(a0+tw*f); q=r*(1-.78*f); P.append(V((c[0]+q*math.cos(a),c[1]-.10*f+y,c[2]+q*math.sin(a))))
    return tube('coil',P,[w,w*.85,w*.62,w*.40,w*.30],g[mt],n=110,seg=14)

def plume(g,b,out,L,h,dr,seed,mt,n=17,ln=.54,wind=.3):
    """a feathery palm frond: thin, separate blades that stream with the wind"""
    random.seed(seed); b=V(b); o=V(out).normalized(); f=lambda t:b+o*(L*t*(1-.15*t))+V((wind*.5*t*t,0,h*t-dr*t*t)); v=[];q=[]
    for i in range(n):
        t=.07+.93*i/(n-1); p=f(t); T=(f(min(t+.02,1.03))-f(t-.02)).normalized(); s=T.cross(V((0,.35,1))); s=s.normalized() if s.length>.05 else V((0,1,0)); l=ln*(math.sin(math.pi*min(1,.16+.84*t))**.55)*random.uniform(.8,1.12); w=.040*(1.15-.5*t)
        for k in (1,-1):
            d=(s*k*.75+T*(.55+.6*t)+V((wind*.7,0,-.55-.25*random.random()))).normalized(); e=T*w; j=len(v); m=p+d*l*.5; q_=p+d*l+V((wind*.10,0,-.09*l)); nn=e.cross(d).normalized()*w*.5; v+=[p-e,p+e,m+e*1.2,m+nn,m-e*1.2,q_]; q+=[(j,j+1,j+3),(j+1,j+2,j+3),(j,j+3,j+4),(j+3,j+2,j+5),(j+3,j+5,j+4)]
    mesh('frond',v,q,g[mt]); tube('rib',[f(k/7) for k in range(8)],[.038,.030,.008],g['leafc'],n=34,seg=8)
