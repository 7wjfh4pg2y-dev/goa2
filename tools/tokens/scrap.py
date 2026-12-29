"""Trinkets' yard: planks, plates, bolts, springs, wire, arrows - set out flat for the pen"""
from mighty import *
def yard(g):
    mats(g)
    for n,c in (('oakw','#c98a4a'),('rustm','#b8562a'),('plat','#8f9cb0'),('platd','#5c6880'),('hide','#5a4a5c'),('feath','#2e2a40'),('skinp','#e08a8a')): g[n]=mat(n,c)
def poly(g,mt,P,y=0,dep=.12,bev=.014,name='pl'): return plate(g,mt,[(x,z,y) for x,z in P],dep=dep,bev=bev,name=name)
def beam(g,mt,a,b,w,y=0,dep=.12,seed=0,ragged=.03,bev=.014):
    """a plank from a to b, ends split"""
    random.seed(seed); a,b=V((a[0],0,a[1])),V((b[0],0,b[1])); u=(b-a).normalized(); n=V((-u.z,0,u.x)); P=[]
    for e,p,s in ((1,a,-1),(-1,b,1)):
        for k in range(4): t=(k/3*2-1)*e; q=p+n*w*t+u*s*random.uniform(-ragged,ragged); P.append((q.x,q.z))
    return poly(g,mt,P,y,dep,bev)
def rivet(g,x,z,y,r=.045,mt='brass',n=8): return hullp(g,[(x+math.cos(t)*r*q,y+dy,z+math.sin(t)*r*q) for t in [2*math.pi*i/n for i in range(n)] for q,dy in((1,0),(.55,-.05))],mt,'pl')
def house(cx,z0,z1,w,h,lean=0,taper=1):
    """the pointed post: straight sides, then two slopes to a tip"""
    return [(cx-w*taper,z0),(cx-w,z1-h),(cx+lean,z1),(cx+w,z1-h),(cx+w*taper,z0)]
def arrow(g,x,z,a,L,y,mt='crim'):
    """stuck in, shaft out towards us and up"""
    t=math.radians(a); u=V((math.sin(t),-.42,math.cos(t))).normalized(); p=V((x,y,z)); q=p+u*L; tube('pl',[p-u*.05,q],[.026,.026],g['oakw'],n=3,seg=8); n_=V((math.cos(t),0,-math.sin(t)))
    for e in(-1,1): hullp(g,[tuple(q-u*k*L+n_*e*w+V((0,d,0))) for k,w in((.30,.01),(.24,.10),(.02,.12),(-.05,.10),(.0,.01)) for d in(0,.012)],mt,'pl')
    hullp(g,[tuple(p+n_*c*.055+V((0,-.012,s*.055))) for c,s in((1,0),(.3,.8),(-1,.2),(-.2,-1),(.8,-.6))]+[tuple(p+V((0,.02,0)))],'obs','pl')
def wire(g,P,seed,r=.017,y=-.3,gap=.24):
    """barbed wire: a loose line and its knots"""
    random.seed(seed); S=spline([V((x,y+random.uniform(-.04,.04),z)) for x,z in P],80); tube('pl',S,[r]*80,g['iron'],n=80,seg=6); L=0; last=S[0]
    for a,b in zip(S,S[1:]):
        L+=(b-a).length
        if L>gap:
            L=0; t=random.uniform(0,3.1)
            for k in(0,1.4): d=V((math.cos(t+k),-.1,math.sin(t+k)))*.085; tube('pl',[b-d,b,b+d],[.002,r*1.15,.002],g['iron'],n=6,seg=6)
def coil_(g,a,b,r,y,n=5,mt='plat',w=.030):
    a,b=V((a[0],y,a[1])),V((b[0],y,b[1])); u=(b-a).normalized(); s=V((-u.z,0,u.x)); P=[a+(b-a)*(i/(n*12))+(s*math.cos(i*math.pi/6)+V((0,1,0))*math.sin(i*math.pi/6))*r for i in range(n*12+1)]; tube('pl',P,[w]*len(P),g[mt],n=len(P),seg=8)
def floor_(g,z=-1.05,seed=7):
    a=set(bpy.data.objects); earth(g,seed); 
    for o in set(bpy.data.objects)-a:
        if o.name.startswith(('rock','ice')) and o.data.materials[0].name in('glac','glab'): bpy.data.objects.remove(o); continue
        o.matrix_world=M.Translation(V((0,.0,z+.55)))@o.matrix_world
def axe(g,x,z,a,k,y):
    """buried to the cheek: head side on, haft swinging away"""
    t=math.radians(a); R_=lambda P:[(x+(p*math.cos(t)+q*math.sin(t))*k,z+(-p*math.sin(t)+q*math.cos(t))*k) for p,q in P]
    beam(g,'redw',*R_([(.02,-.10),(.10,1.72)]),.062*k,y-.02,.10,3,.02); [poly(g,'hide',R_([(.02+.0*i,1.16+.11*i),(.17,1.19+.11*i),(.165,1.27+.11*i),(.02,1.24+.11*i)]),y-.07,.03,.006) for i in range(4)]
    poly(g,'obs',R_([(-.50,.74),(-.60,.58),(-.80,.46),(-.74,.34),(-.98,.16),(-.80,.06),(-.94,-.16),(-.74,-.22),(-.76,-.48),(-.60,-.38),(-.46,-.60),(-.40,0)]),y+.01,.03,.004)
    for P in(((-.62,.60),(-.72,.92),(-.56,.72)),((-.78,.40),(-1.10,.50),(-.82,.26)),((-.84,-.04),(-1.16,-.12),(-.82,-.18)),((-.70,-.36),(-.88,-.66),(-.60,-.46))): poly(g,'plat',R_(P),y-.03,.03,.006)
    poly(g,'iron',R_([(-.02,.16),(-.30,.24),(-.58,.50),(-.62,.10),(-.56,-.34),(-.30,-.10),(-.02,-.06)]),y-.08,.10,.03); poly(g,'bone2',R_([(-.54,.47),(-.66,.56),(-.80,.10),(-.68,-.42),(-.54,-.31),(-.60,.10)]),y-.09,.10,.02); poly(g,'crim',R_([(-.10,-.09),(-.10,.19),(.20,.19),(.20,-.09)]),y-.12,.12,.02); poly(g,'iron',R_([(.20,.14),(.46,.05),(.20,-.04)]),y-.10,.08,.012); X,Z=R_([(.05,.05)])[0]; rivet(g,X,Z,y-.13,.045*k,'brass')
def burst_(g,x,z,y,r,seed):
    """metal torn open round a blow"""
    random.seed(seed); n=9; hullp(g,[(x+math.cos(t)*r*.55,y-.005,z+math.sin(t)*r*.75) for t in [2*math.pi*i/n for i in range(n)]]+[(x,y+.05,z)],'obs','pl')
    for i in range(n): t=2*math.pi*(i+random.uniform(-.2,.2))/n; q=r*random.uniform(.85,1.25); poly(g,'plat',[(x+math.cos(t-.24)*r*.6,z+math.sin(t-.24)*r*.75),(x+math.cos(t)*q,z+math.sin(t)*q*1.15),(x+math.cos(t+.24)*r*.6,z+math.sin(t+.24)*r*.75)],y-.03,.02,.006)
def dent(g,x,z,y,r,seed):
    random.seed(seed); poly(g,'platd',[(x+math.cos(t)*r*random.uniform(.7,1.2),z+math.sin(t)*r*random.uniform(.6,1.1)) for t in [2*math.pi*i/7 for i in range(7)]],y,.02,.004)
