"""six more trees for Wuk"""
from wood import *
def sm_():
    g=tm_()
    for n,c in (('pink','#ff9ec4'),('pinkb','#e0609a'),('crim','#d8202e'),('crimb','#8a1024'),('pine','#2f8a5a'),('pineb','#1a5a48'),('barkr','#8a4a30'),('barkk','#3a3040'),('barkb','#b08a68'),('barkf','#8a5c34'),('stone','#8a93a8'),('clay','#d8a860')): g[n]=mat(n,c)
    return g
def pad(g,c,r,flat,seed,mt,ll=.16,den=260,droop=-.5):
    """a cushion of foliage, wide and flat"""
    o=leaves(g,[((0,0,0),r)],seed,mt,ll=ll,den=den,droop=droop); o.scale=(1,.9,flat); o.location=c; return o
def bundle(P,R,n,w,seed,tw=120):
    """several strands laid side by side along one path: a trunk with muscle in it"""
    S=spline([V(p) for p in P],10); out=[]
    for k in range(n):
        q=[]
        for i,p in enumerate(S): f=i/10; a=math.radians(360*k/n+seed*40+tw*f); d=(S[min(i+1,10)]-S[max(i-1,0)]).normalized(); u=d.cross(V((0,1,0))); u=u.normalized() if u.length>.05 else V((1,0,0)); v=d.cross(u); q.append(p+(u*math.cos(a)+v*math.sin(a))*lerp1(R,f)*w)
        out.append((q,[r*.62 for r in R]))
    return out
def roots(L,c,A,r,seed,z0=-.45,kids=2):
    for k,(a,l,h) in enumerate(A):
        t=math.radians(a); u=V((math.cos(t),math.sin(t),0)); s=V((-u.y,u.x,0))*l*.10*(1 if k%2 else -1); c_=V(c); P=[c_+u*r*.5+V((0,0,z0+h+.18)),c_+u*l*.30+V((0,0,z0+h)),c_+u*l*.58+s+V((0,0,z0+h*.45)),c_+u*l*.82-s*.6+V((0,0,z0-.06)),c_+u*l+V((0,0,z0-.38))]; L+=fork(P,[r*1.25,r,r*.74,r*.48,r*.14],seed+k,kids,.55,.40,.6,1,(0,0,-.10),.08,.40)
def drift(g,n,seed,mts,x=(-1.7,1.7),z=(-.3,2.0),s=(.09,.16)):
    random.seed(seed)
    for i in range(n): leafbit(g,(random.uniform(*x),-1.0,random.uniform(*z)),random.uniform(*s),seed*50+i,mts[i%len(mts)])
