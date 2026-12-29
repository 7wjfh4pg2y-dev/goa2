"""a dull boulder cracked open: crystal all the way through"""
from rocks import *
KEY=(-4.2,-4.2,6)
def go(g):
    ground(g); T=place((-.08,.15,.62),(-10,-6,8)); bm=hull((1.26,.85,1.12),14,16,(.80,1.0),18,(.04,.12)); cut(bm,V((0,-.18,0)),V((0,-1,.10)).normalized()); o=done(g,bm,'warm',T,.02,seed=3)
    bm=bmesh.new(); ell(bm,(0,-.30,0),(1.0,.75,.88))
    for v in bm.verts: v.co*=1+.07*NZ.noise(v.co*2.2)
    c=obj('hole',bm,g['frost'],False); c.matrix_world=T; m=o.modifiers.new('b','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; c.hide_render=True; c.hide_viewport=False
    # the pale band round the rim, then the crystals, longest at the back
    pts=[(1.0*math.cos(t),-.27+.03*math.sin(3*t),.88*math.sin(t)) for t in [2*math.pi*i/40 for i in range(41)]]; b=tube('band',[(p[0]*(1+.07*NZ.noise(V(p)*2.2)),p[1],p[2]*(1+.07*NZ.noise(V(p)*2.2))) for p in pts],[random.uniform(.03,.065) for _ in range(41)],g['frost'],n=120,seg=10); b.matrix_world=T
    random.seed(9); ga=math.pi*(3-math.sqrt(5)); N=27
    for i in range(N):
        q=math.sqrt((i+.5)/N); t=ga*i; u=V((q*math.cos(t),math.sqrt(max(0,1-q*q)),q*math.sin(t))); p=V((u.x*.96,-.30+u.y*.72,u.z*.84)); d=(V((0,-1.5,0))-p).normalized()+rnd()*.13; s=crystal(g,p,d,random.uniform(.62,1.0)*(1.05-.35*q),random.uniform(.18,.27),i,'gemm' if i%3 else 'gemb'); s.matrix_world=T
    boulder(g,(1.15,-.55,-.30),(.52,.36,.36),23,'warm',(0,24,30)); random.seed(3)
    for i in range(6): crystal(g,(1.0+random.uniform(-.22,.28),-.82,-.30+random.uniform(-.06,.18)),(random.uniform(-.5,.4),-.8,random.uniform(.2,1)),random.uniform(.30,.46),.10,i+300,'gemm' if i%2 else 'gemb')
    for k,(x,z,l) in enumerate(((-1.42,1.35,.30),(1.40,1.30,.32),(-1.0,1.95,.22),(1.02,1.90,.24))): crystal(g,(x,-.3,z),(random.uniform(-1,1),-.2,1),l,.075,k+400,'gemm')
    boulder(g,(-1.18,-.5,-.38),(.34,.3,.24),33,'warm'); tufts(g,[(-.75,-1.3,1.1),(.35,-1.45,1.0),(1.35,-1.1,1.1)],4); rubble(g,7,8,('warm',),(1.0,1.5),s=(.07,.14))
    camera((0,-7.8,2.0),(.0,0,.58),(0,0,1),4.15)
