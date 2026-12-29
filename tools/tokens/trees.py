"""Wuk's three trees: palm, sapling, walker"""
from nat import *
def tm_():
    g=nm_()
    for n,c in (('banana','#ffd42e'),('bananb','#c98a14'),('pbark','#a8794a'),('sbark','#8fe0b0'),('wbark','#6a4a58'),('vine','#5aa83a'),('lglow','#c8ff7a')): g[n]=mat(n,c)
    return g
def frond(g,b,out,L,h,dr,seed,mt,n=17,ln=.46):
    """a palm frond: an arching rib with blades down both sides"""
    random.seed(seed); b=V(b); o=V(out).normalized(); f=lambda t:b+o*(L*t*(1-.18*t))+V((0,0,h*t-dr*t*t)); v=[];q=[]
    for i in range(n):
        t=.10+.90*i/(n-1); p=f(t); T=(f(min(t+.02,1.02))-f(t-.02)).normalized(); s=T.cross(V((0,0,1))); s=s.normalized() if s.length>.05 else V((0,1,0)); up=s.cross(T).normalized(); l=ln*(math.sin(math.pi*min(1,.18+.86*t))**.6)*random.uniform(.85,1.1); w=.052*(1-.4*t)
        for k in (1,-1):
            d=(s*k*.85+T*(.45+.7*t)+V((0,0,-.42))).normalized(); e=T*w; j=len(v); v+=[p-e,p+e,p+d*l*.55+e*1.25,p+d*l,p+d*l*.55-e*1.25,p+d*l*.5+up*w*.7]; q+=[(j,j+5,j+4),(j,j+1,j+5),(j+1,j+2,j+5),(j+5,j+2,j+3),(j+5,j+3,j+4)]
    mesh('frond',v,q,g[mt]); tube('rib',[f(k/6) for k in range(7)],[.045,.034,.012],g['leafc'],n=30,seg=8)
def blade(g,b,d,L,w,droop,mt,nrm=(0,-1,.4),n=9):
    """one broad leaf, folded along its rib, tip hanging"""
    b=V(b); d=V(d).normalized(); N=V(nrm); s=d.cross(N).normalized(); up=s.cross(d).normalized(); v=[];f=[]
    for i in range(n+1):
        t=i/n; p=b+d*L*t+V((0,0,-droop*L*t*t)); ww=w*math.sin(math.pi*min(1,t**.75))**.9+.002; v+=[p+s*ww+up*ww*.35,p,p-s*ww+up*ww*.35]
        if i: k=3*i; f+=[(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)]
    return mesh('blade',v,f,g[mt])
def coil(g,pts,c,r,a0,tw,w,mt,n=22,y=0):
    """a shoot that ends in a fiddlehead"""
    P=[V(p) for p in pts]
    for k in range(n): f=k/(n-1); a=math.radians(a0+tw*f); q=r*(1-.78*f); P.append(V((c[0]+q*math.cos(a),c[1]-.10*f+y,c[2]+q*math.sin(a))))
    return tube('coil',P,[w,w*.85,w*.62,w*.40,w*.30],g[mt],n=110,seg=14)
