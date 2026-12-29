"""old, hard, summoned ice: sculpted whole, chiselled, driven up through the earth"""
from ices import *
def body(g,E,S,seed,mt='glac',size=.20,vox=.022,smooth=3,flakes=10,cells=((.42,.010,.016),),amt=.95,T=None,pre=None,fr=(.12,.24)):
    o=blob('ice',E,g[mt],vox=vox,smooth=smooth); apply_(o); facet(o,size,amt,seed)
    if pre: pre(o)
    carve(o,None,None,cells,seam=.016,seed=seed,grit=.002,flakes=flakes,fr=fr); tidy(o,1)
    if T is not None: o.matrix_world=T
    S.append(o); return o
def spire(x,y,z0,z1,r,lean=0,back=0,n=16,seed=0):
    """a pillar that swells, kinks and runs up to a point"""
    random.seed(seed*13+1); k1,k2=random.uniform(-.06,.06),random.uniform(-.05,.05); E=[]
    for i in range(n): f=i/(n-1); q=r*(1-.12*math.sin(f*7+seed))*(1-max(0,(f-.52)/.48)**1.35*.93); E.append(((x+lean*f+k1*math.sin(f*5)+k2*math.sin(f*11),y+back*f,z0+(z1-z0)*f),(max(.03,q),max(.03,q*.9),max(.045,q*.9))))
    return E
def earth(g,seed=7,rx=1.28,ry=.70): ground(g); clods(g,17,seed,rx,ry,s=(.20,.40)); rubble(g,9,3,('glac','glab'),(1.0,1.5),s=(.08,.18))
def rib(g,P,w,seed,tw=9):
    Q=spline([V(p) for p in P],70); v=[]; n=len(Q)
    for i,p in enumerate(Q):
        t=(Q[min(i+1,n-1)]-Q[max(i-1,0)]).normalized(); a=math.sin(i/n*tw+seed)*.8; u=(V((0,0,1))-t*t.z).normalized(); s_=t.cross(u); u=u*math.cos(a)+s_*math.sin(a); v+=[p+u*w,p-u*w*(1 if i<n-3 else .1)]
    o=mesh('rib',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],g['crim']); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.03; return o
def tip(g,x,y,z,L,r,lean,seed,mt='glac',S=None):
    """the point of a spire: hard, faceted, sunk well into the body below it"""
    o=horn(g,[(x-lean*.3,y,z-.45),(x,y-.01,z),(x+lean*.5,y-.02,z+L*.55),(x+lean,y-.03,z+L)],[r*1.05,r*.92,r*.52,.006],seed,mt,5,vox=None,smooth=None,cells=((.45,.012,.0),),grit=.0,flakes=9,fr=(.12,.22)); S is not None and S.append(o); return o
def splinters(g,P,seed):
    for k,(x,z,l) in enumerate(P): random.seed(seed+k); a=random.uniform(-.5,.5)+x*.5; d=V((a,-.1,1)).normalized(); p=V((x,-.35,z)); horn(g,[p-d*l*.5,p-d*l*.15,p+d*l*.2,p+d*l*.5],[.01,l*.22,l*.18,.004],seed*9+k,'glac',4,vox=None,smooth=None,cells=((.4,.004,.0),),grit=.0)
