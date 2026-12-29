"""Barrier, final: Trinkets' bastion slabs knocked together out of a scrapyard; stands in a curve so it can be walked round"""
from scrap import *
Rm=lambda a,x: M.Rotation(math.radians(a),4,x)
def put(T,fn):
    """everything fn makes, moved by T"""
    a=set(bpy.data.objects); fn()
    for o in set(bpy.data.objects)-a: o.matrix_world=T@o.matrix_world
def shape(w,h,q=1,z0=0,top=0):
    k=w*1.0*q; z1=h-top; return [(-w*q*.66,z0),(-w*q*.86,z0+.42*h),(-w*q*1.10,z1-k*1.22),(-w*q*.96,z1-k*.94),(0,z1),(w*q*.96,z1-k*.94),(w*q*1.10,z1-k*1.22),(w*q*.86,z0+.42*h),(w*q*.66,z0)]
def edge_w(w,h,z):
    """half width of the slab at height z"""
    z=z/h; P=[(0,.66),(.42,.86),(1-1.22*w/h,1.10),(1-.94*w/h,.96),(1,0)]
    for (a,x),(b,y) in zip(P,P[1:]):
        if a<=z<=b: return w*(x+(y-x)*(z-a)/(b-a))
    return 0
def slab(g,w,h,face,seed,frame='rustm'):
    random.seed(seed); poly(g,frame,shape(w,h),0,.22,.02); poly(g,'platd',shape(w,h,.84,.06,.14),-.05,.10,.012)
    if face=='steel': poly(g,'plat',shape(w,h,.74,.10,.24),-.11,.08,.022)
    if face=='wood':
        n=5; 
        for i in range(n):
            xs=[-w*.80+1.6*w*(i+d)/n for d in(.04,.96)]
            def cap(x):   # follows the slab's own point, a little ragged
                z=h-.30
                while z>.4*h and edge_w(w,h,z)*.74<abs(x): z-=.01
                return z
            jag=random.uniform(.0,.05); X=[xs[0]]+([0.0] if xs[0]<0<xs[1] else [])+[xs[1]]; top=[(x,cap(x)-jag) for x in X]
            lo=.10+random.uniform(0,.06); poly(g,('oakw','redw')[(i+seed)%2],[(xs[0]*.80,lo),(xs[0],.42*h)]+top+[(xs[1],.42*h),(xs[1]*.80,lo)],-.11-.012*(i%2),.08,.012)
    for z in(.10,.30,.52,.70):
        for s in(-1,1): rivet(g,s*(edge_w(w,h,z*h)-.075*w/.6),z*h,-.03,.044,'brass')
    for s in(-1,1): rivet(g,s*w*.48,h-.60*w,-.03,.044,'brass')
def patch(g,x,z,w,h,a,mt,y,seed):
    """a bit of something else, bolted over a hole"""
    random.seed(seed); t=math.radians(a); R_=lambda p,q:(x+p*math.cos(t)+q*math.sin(t),z-p*math.sin(t)+q*math.cos(t)); j=lambda:random.uniform(.88,1.08)
    poly(g,mt,[R_(-w*j(),-h*j()),R_(-w*j(),h*j()),R_(w*.4,h*1.04),R_(w*j(),h*.8*j()),R_(w*j(),-h*j())],y,.06,.012); [rivet(g,*R_(p*w*.72,q*h*.68),y-.02,.030,'brass') for p in(-1,1) for q in(-1,1)]
def wheel(g,c,R,y):
    for k in range(10): t0,t1=[2*math.pi*(k+d)/10 for d in(.03,.97)]; k==3 or poly(g,'oakw' if k%2 else 'redw',[(c[0]+math.cos(t)*q,c[1]+math.sin(t)*q) for t,q in((t0,R),(t0,R*.76),(t1,R*.76),(t1,R))],y,.10,.010)
    for k in range(8): t=2*math.pi*k/8+.1; L=R*(.80 if k!=2 else .5); beam(g,'redw',(c[0]+math.cos(t)*.08,c[1]+math.sin(t)*.08),(c[0]+math.cos(t)*L,c[1]+math.sin(t)*L),.036,y+.03,.06,k,.0)
    rivet(g,*c,y-.02,R*.23,'platd',10); rivet(g,*c,y-.08,R*.11,'brass')
def saw(g,c,R,y):
    n=20; poly(g,'plat',[(c[0]+R*math.cos(2*math.pi*i/24),c[1]+R*math.sin(2*math.pi*i/24)) for i in range(24)],y,.05,.008)
    for k in range(n): t=2*math.pi*k/n; poly(g,'plat',[(c[0]+q*R*math.cos(t+d),c[1]+q*R*math.sin(t+d)) for q,d in((.96,-.13),(1.30,.07),(.96,.14))],y+.01,.04,.004)
    rivet(g,*c,y-.01,R*.30,'rustm',10); rivet(g,*c,y-.07,R*.12,'platd')
def buckler(g,c,R,y):
    for k in range(6): x0=-R*.86+R*.287*k; xm=x0+R*.143; hh=math.sqrt(max(.01,(R*.90)**2-xm**2)); poly(g,'oakw' if k%2 else 'redw',[(c[0]+x0+.006,c[1]-hh),(c[0]+x0+.006,c[1]+hh),(c[0]+x0+R*.28,c[1]+hh),(c[0]+x0+R*.28,c[1]-hh)],y,.08,.008)
    m=24
    for k in range(m): t0,t1=[2*math.pi*(k+d)/m for d in(0,1.02)]; poly(g,'plat' if k%6 else 'platd',[(c[0]+math.cos(t)*q,c[1]+math.sin(t)*q) for t,q in((t0,R),(t0,R*.80),(t1,R*.80),(t1,R))],y-.04,.10,.004)
    for k in range(6): t=2*math.pi*(k+.5)/6; rivet(g,c[0]+math.cos(t)*R*.90,c[1]+math.sin(t)*R*.90,y-.06,.036,'brass')
    rivet(g,*c,y-.05,R*.33,'platd',12); rivet(g,*c,y-.12,R*.22,'plat',12); rivet(g,*c,y-.18,R*.09,'brass')
def cog(g,c,R,y,lamp=True):
    n=10
    for k in range(n): t=2*math.pi*k/n; poly(g,'brass',[(c[0]+math.cos(t+d)*q,c[1]+math.sin(t+d)*q) for d,q in((-.18,R*.66),(-.13,R),(.13,R),(.18,R*.66))],y,.07,.008)
    rivet(g,*c,y+.005,R*.78,'brass',16); lamp and rivet(g,*c,y-.05,R*.36,'lume',12)
def bird(g,T):
    """hunched, bored, waiting: shoulders up, bald head slung low in front"""
    a=set(bpy.data.objects); H=lambda P,m_: hullp(g,P,m_,'pl')
    H([(x*w,y,z) for x in(-1,1) for w,y,z in((.10,-.14,.06),(.20,-.24,.30),(.22,-.16,.56),(.10,-.02,.72),(.24,.14,.56),(.18,.28,.26),(.06,.30,.02))],'feath')
    for s in(-1,1):   # folded wings: a high shoulder, long feathers crossing behind
        H([(s*x,y,z) for x,y,z in((.20,-.20,.50),(.20,-.08,.70),(.20,.12,.66),(.20,.30,.36),(.27,-.12,.48),(.28,.06,.56),(.27,.20,.36),(.22,-.10,.30))],'hide')
        for r in range(2):
            for i in range(4): y=-.13+.115*i+.04*r; z=.44-.15*r-.035*i; H([(s*(x+.012*(1-r)),y+dy,z+dz) for x in(.255,.285) for dy,dz in((-.065,.05),(.065,.05),(.070,-.13),(.02,-.20),(-.055,-.12))],'feath' if (i+r)%2 else 'hide')
        for i in range(3): H([(s*x,y,z) for x in(.17+.02*i,.21+.02*i) for y,z in((.02+.08*i,.24),(.14+.08*i,.26),(.40+.05*i,-.14+.03*i),(.32+.05*i,-.20+.03*i))],'feath' if i%2 else 'hide')
        beam(g,'goldw',(s*.09,.12),(s*.10,-.08),.034,-.06,.06,2,.0); [H([(s*.10+dx,-.07,-.05),(s*.10+dx*2.4,-.21,-.10),(s*.10+dx*1.5,-.13,-.03),(s*.10+dx*2,-.13,-.13)],'goldw') for dx in(-.035,.0,.04)]
    for i in range(3): H([(-.09+.09*i+dx,y,z) for dx in(-.05,.05) for y,z in((.24,.16),(.28,.14),(.44,-.22))]+[(-.09+.09*i,.47,-.28)],'feath' if i%2 else 'hide')
    for i in range(10): t=2*math.pi*i/10; c,q=math.cos(t),math.sin(t); H([(c*.10,-.14+q*.09,.62-q*.05),(c*.23-q*.08,-.15+q*.20+c*.08,.56-q*.10),(c*.23+q*.08,-.15+q*.20-c*.08,.56-q*.10),(c*.16,-.15+q*.14,.69-q*.07)],'bone2')
    tube('pl',[(0,-.12,.62),(0,-.24,.80),(0,-.40,.80),(0,-.47,.70)],[.10,.080,.080,.095],g['skinp'],n=18,seg=10)
    k=1.45; O=lambda P:[(x*k,-.45+(y+.34)*k,.70+(z-.97)*k) for x,y,z in P]
    H(O([(x*w,y,z) for x in(-1,1) for w,y,z in((.07,-.26,1.06),(.088,-.36,1.05),(.06,-.44,.98),(.080,-.32,.88),(.05,-.44,.90))]),'skinp'); H(O([(x*w,y,z) for x in(-1,1) for w,y,z in((.052,-.42,1.00),(.055,-.42,.89),(.036,-.57,.96),(.026,-.64,.86))]+[(0,-.62,.70),(0,-.53,.84)]),'obs')
    for s in(-1,1): H(O([(s*(.076+dx),-.36+math.cos(t)*.056,.962+math.sin(t)*.056) for t in [2*math.pi*q/7 for q in range(7)] for dx in(0,.030)]),'lume'); H(O([(s*(.106+dx),-.372+math.cos(t)*.013,.964+math.sin(t)*.013) for t in [2*math.pi*q/5 for q in range(5)] for dx in(0,.01)]),'obs'); H(O([(s*.06,-.31,1.050),(s*.092,-.42,1.030),(s*.06,-.43,1.040),(s*.092,-.32,1.044),(s*.05,-.36,1.058)]),'obs')
    for o in set(bpy.data.objects)-a: o.matrix_world=T@o.matrix_world
def wall(g,bird_yaw=60):
    yard(g); floor_(g,-1.34)
    # pickets and rails behind, whatever length they came
    for k,(x,h) in enumerate(((-1.50,-.05),(-1.16,.42),(-.44,1.16),(.42,1.02),(1.10,.50),(1.52,.0))): beam(g,'redw' if k%2 else 'oakw',(x,-1.6),(x+.04*(-1)**k,h),.17,.36-.12*abs(x)*.6,.10,k+3,.08)
    beam(g,'oakw',(-1.75,.18),(1.75,.42),.12,.22,.10,22,.08); beam(g,'redw',(-1.7,-.40),(1.7,-.52),.12,.20,.10,23,.08)
    # outer slabs, turned in
    def L2(): slab(g,.46,2.08,'steel',5); patch(g,.0,.62,.24,.17,12,'rustm',-.17,3); dent(g,-.10,1.30,-.14,.06,4)
    def R2(): slab(g,.46,2.02,'wood',8); patch(g,.02,.98,.22,.12,-14,'plat',-.18,6)
    put(M.Translation(V((-.98,-.22,-1.08)))@Rm(-30,'Z')@Rm(-37,'Y'),L2); put(M.Translation(V((.98,-.22,-1.08)))@Rm(30,'Z')@Rm(38,'Y'),R2)
    def L1(): slab(g,.54,2.56,'wood',2); beam(g,'rustm',(-.40,1.30),(.40,1.16),.070,-.18,.05,7,.012); [rivet(g,x,1.23-.17*x,-.20,.036,'brass') for x in(-.28,.0,.28)]; arrow(g,-.10,1.62,-34,.62,-.14)
    def R1(): slab(g,.54,2.50,'steel',4); buckler(g,(.0,1.20),.40,-.17); arrow(g,.18,1.30,48,.58,-.26,'goldw'); patch(g,-.04,.50,.22,.15,-9,'rustm',-.17,9)
    put(M.Translation(V((-.56,-.14,-1.06)))@Rm(-15,'Z')@Rm(-18,'Y'),L1); put(M.Translation(V((.56,-.14,-1.06)))@Rm(15,'Z')@Rm(19,'Y'),R1)
    def C(): slab(g,.62,2.86,'steel',1); cog(g,(0,1.62),.30,-.17); patch(g,.10,.82,.30,.22,7,'rustm',-.17,2); beam(g,'oakw',(-.62,1.14),(.60,1.26),.085,-.20,.07,12,.05); [rivet(g,x,1.20+.10*x,-.25,.040,'platd') for x in(-.48,.46)]; dent(g,-.20,.72,-.14,.07,5); dent(g,-.24,2.00,-.14,.05,8)
    put(M.Translation(V((0,-.24,-1.02)))@Rm(-2,'Y'),C)
    # leaning on the front: wheel, saw, a spring that has come loose
    put(M.Translation(V((-1.02,-.62,-.62)))@Rm(-22,'Z')@Rm(-12,'X'),lambda:wheel(g,(0,0),.50,0)); put(M.Translation(V((1.12,-.60,-.66)))@Rm(20,'Z')@Rm(-10,'X'),lambda:saw(g,(0,0),.38,0))
    coil_(g,(.48,-.86),(.62,-.10),.085,-.60,6,w=.022)
    for i,(x,x2,y) in enumerate(((-1.55,-1.78,-.62),(-.52,-.62,-.72),(-.10,-.08,-.78),(.62,.74,-.80),(1.56,1.80,-.62))): u=V((x2-x,0,.80)).normalized(); n_=V((-u.z,0,u.x)); w=.090; b=(x2,-.52-.08*(i%2)); poly(g,'oakw' if i%2 else 'redw',[(x-n_.x*w,-1.6),(b[0]-n_.x*w-u.x*.2,b[1]-.2),b,(b[0]+n_.x*w-u.x*.2,b[1]-.2),(x+n_.x*w,-1.6)],y,.12)
    wire(g,[(-1.95,-.80),(-1.5,-.72),(-1.0,-1.0),(-.5,-.80),(0,-.98),(.5,-.84),(1.0,-1.02),(1.5,-.74),(1.95,-.84)],4,y=-.92)
    bird(g,M.Translation(V((-.095,-.12,1.88)))@Rm(bird_yaw,'Z')@M.Scale(.92,4))
