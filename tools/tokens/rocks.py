"""stone that has been broken, not stretched: solids split along planes, corners knocked off, faces left uneven"""
from six import *
def rm_():
    g=sm_()
    for n,c in (('obs','#2c3550'),('warm','#b08a68'),('gemm','#d050d0'),('gemb','#7a2aa0'),('glac','#4fc0d8'),('glab','#2f86b8')): g[n]=mat(n,c)
    return g
def rnd(): return V((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()
def cut(bm,co,no):
    r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-5,plane_co=co,plane_no=no,clear_outer=True); e=[x for x in r['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]
    if len(e)>2: bmesh.ops.contextual_create(bm,geom=e)
def box_(s): bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); [setattr(v,'co',V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))) for v in bm.verts]; return bm
def chip(bm,n,dep,seed):
    """knock corners off"""
    random.seed(seed)
    for k in range(n):
        vs=[v.co.copy() for v in bm.verts]
        if len(vs)<4: return
        c=sum(vs,V((0,0,0)))/len(vs); p=random.choice(vs); d=(p-c); no=(d.normalized()+rnd()*.45).normalized(); far=max((v-c).dot(no) for v in vs); cut(bm,c+no*(far-random.uniform(*dep)),no)
def done(g,bm,mt,mtx=None,rough=.02,fr=2.4,cuts=5,seed=0,name='rock'):
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); 
    for k in range(3):
        L=[e for e in bm.edges if e.calc_length()>.16]
        if L: bmesh.ops.subdivide_edges(bm,edges=L,cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    for v in bm.verts: v.co+=V((NZ.noise(v.co*fr+V((seed,0,0))),NZ.noise(v.co*fr+V((0,seed+9,0))),NZ.noise(v.co*fr+V((0,0,seed+5)))))*rough
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=obj(name,bm,g[mt],False)
    if mtx is not None: o.matrix_world=mtx
    return o
def place(c,rot=(0,0,0)): return M.Translation(V(c))@M.Rotation(math.radians(rot[2]),4,'Z')@M.Rotation(math.radians(rot[1]),4,'Y')@M.Rotation(math.radians(rot[0]),4,'X')
def hull(r,seed,n=13,d=(.72,1.0),ch=16,dep=(.03,.12)):
    random.seed(seed); bm=box_((1,1,1))
    for k in range(n): u=rnd(); cut(bm,u*random.uniform(*d),u)
    for v in bm.verts: v.co=V((v.co.x*r[0],v.co.y*r[1],v.co.z*r[2]))
    chip(bm,ch,(dep[0]*min(r),dep[1]*min(r)),seed+1); return bm
def boulder(g,c,r,seed,mt,rot=(0,0,0),n=13,d=(.72,1.0),ch=16,dep=(.05,.2),rough=.02): return done(g,hull(r,seed,n,d,ch,dep),mt,place(c,rot),rough*min(1,max(r)*1.5),seed=seed)
def block(g,c,s,seed,mt,rot=(0,0,0),ch=14,dep=(.05,.16),rough=.018):
    bm=box_(s); chip(bm,ch,(dep[0]*min(s),dep[1]*max(s)),seed); return done(g,bm,mt,place(c,rot),rough,seed=seed)
def rubble(g,n,seed,mts,R=(1.0,1.5),z=-.62,s=(.08,.20),arc=(-200,20),fy=.8):
    random.seed(seed); L=[(math.radians(random.uniform(*arc)),random.uniform(*R),random.uniform(*s)) for _ in range(n)]
    for k,(t,q,w) in enumerate(L): boulder(g,(math.cos(t)*q,math.sin(t)*q*fy,z+w*.4),(w,w*.9,w*.75),seed*31+k,mts[k%len(mts)],(k*37,k*71,k*53),8,(.7,1),5)
def flying(g,P,seed,mts):
    for k,(x,z,w) in enumerate(P): boulder(g,(x,-.3,z),(w,w*.8,w*.8),seed*17+k,mts[k%len(mts)],(k*47,k*31,k*83),8,(.65,1),5)
def spike(g,P,R,seed,mt,sides=6,rough=.016):
    """a horn of stone along a bent line, faces kept flat"""
    random.seed(seed); n=len(P); v=[];f=[]; w=[random.uniform(.82,1.18) for _ in range(sides)]; P=[V(p) for p in P]
    for i,p in enumerate(P):
        t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); a=t.cross(V((0,1,0))).normalized(); b=t.cross(a)
        for j in range(sides): q=2*math.pi*(j+.3)/sides; v.append(p+(a*math.cos(q)+b*math.sin(q)*1.05)*R[i]*w[j]*random.uniform(.92,1.08))
    for i in range(n-1):
        for j in range(sides): f.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    f+=[tuple(range(sides))[::-1],tuple((n-1)*sides+j for j in range(sides))]; bm=bmesh.new(); vs=[bm.verts.new(p) for p in v]; [bm.faces.new([vs[i] for i in q]) for q in f]; return done(g,bm,mt,None,rough,seed=seed)
def tufts(g,P,seed,h=.42):
    """clumps of broad grass, few enough to draw"""
    random.seed(seed)
    for x,y,s in P:
        for k in range(7): a=(k-3)*.21+random.uniform(-.08,.08); L=h*s*random.uniform(.75,1.15); blade(g,(x+(k-3)*.035*s,y-.02*(k%2),-.62),(math.sin(a),-.15,math.cos(a)),L,L*.085,.45,'blade' if k%2 else 'bladel')
def clods(g,n,seed,rx,ry,z=-.56,s=(.16,.30),arc=(-198,18)):
    """earth heaved up round whatever came through it: slabs of all sizes, tipped outward"""
    random.seed(seed); L=[(arc[0]+(arc[1]-arc[0])*(k+random.uniform(.1,.9))/n,random.uniform(*s),random.uniform(-.10,.10),random.uniform(28,62)) for k in range(n)]
    for k,(a,w,o,tl) in enumerate(L):
        t=math.radians(a); m=M.Translation(V((math.cos(t)*(rx+o),math.sin(t)*(ry+o)-.05,z+w*.25)))@M.Rotation(t,4,'Z')@M.Rotation(math.radians(tl-60),4,'Y'); bm=hull((w*.45,w*1.15,w),seed*13+k,9,(.62,1),8); done(g,bm,'dirt',m,.02,seed=k)
def crystal(g,p,d,L,r,seed,mt):
    """one clean prism with a slanted point"""
    random.seed(seed); d=V(d).normalized(); a=d.cross(V((.1,.2,1))).normalized(); b=d.cross(a); p=V(p); ph=random.uniform(0,1); tip=random.uniform(.55,.72); v=[]
    for q,k in ((-.1,.80),(tip,1.0)):
        for i in range(6): t=2*math.pi*(i+ph)/6; v.append(p+d*(L*q+(random.uniform(-.05,.05)*L if q>0 else 0))+(a*math.cos(t)+b*math.sin(t))*r*k*(1.12 if i%2 else .92))
    v.append(p+d*L+a*r*random.uniform(-.3,.3)); return mesh('cr',v,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12) for i in range(6)],g[mt])
def turf(g,n,seed,**k): return grass(g,n,seed,**k)
