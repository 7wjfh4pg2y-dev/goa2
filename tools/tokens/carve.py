"""stone cut at the scale of a pen line: plates split off along random planes, seams between them, strata, grit"""
from rocks import *
try: from scipy.spatial import cKDTree
except ImportError: cKDTree=None
def carve(o,vox=.022,smooth=3,cells=((.34,.050,.030),(.13,.016,.0)),seam=.018,seed=0,grit=.004,strata=0,sdir=(.15,.1,1),flakes=0,fr=(.20,.42)):
    """cells: (size, tilt of each plate, depth of the seam round it)"""
    if smooth is not None:
        m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox
        if smooth: s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
        bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); mt=o.data.materials[0]; o.modifiers.clear(); o.data=me
        if not me.materials: me.materials.append(mt)
        else: me.materials[0]=mt
    me=o.data; n=len(me.vertices); P=np.zeros(n*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.zeros(n*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); rs=np.random.RandomState(seed+1); D=np.zeros(n); lo,hi=P.min(0)-.2,P.max(0)+.2
    W=np.array([NZ.noise(V(p)*3.1+V((seed,0,0))) for p in P]); W2=np.array([NZ.noise(V(p)*3.1+V((0,seed+7,0))) for p in P]); Q=P+np.stack([W,W2,W-W2],1)*.10
    for size,tilt,dep in cells:
        k=max(8,int(np.prod(hi-lo)/size**3)); C=lo+rs.rand(k,3)*(hi-lo); dd,ii=cKDTree(C).query(Q,k=2); i=ii[:,0]; dr=rs.normal(size=(k,3)); dr/=np.linalg.norm(dr,axis=1)[:,None]; off=rs.uniform(-1,1,k)
        j_=ii[:,1]; h=np.clip((dd[:,1]-dd[:,0])/.050,0,1); h=.5+.5*h*h*(3-2*h); pl=lambda c:((Q-C[c])*dr[c]).sum(1)/size*tilt*1.6+off[c]*tilt*.8; D+=pl(i)*h+pl(j_)*(1-h)
        if dep: D-=dep*np.clip(1-(dd[:,1]-dd[:,0])/seam,0,1)
    if flakes:   # knapped: each blow takes a shallow scoop, its rim left sharp; most land along the hard edges
        cv_=np.zeros(n); E=np.zeros(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); kk=1-(N[E[:,0]]*N[E[:,1]]).sum(1); np.maximum.at(cv_,E[:,0],kk); np.maximum.at(cv_,E[:,1],kk); pr=np.where(cv_>.06,9.,1.)*np.where(N[:,1]<.2,1.,.1); G=np.zeros(n)
        for c in rs.choice(n,flakes,p=pr/pr.sum()):
            r=rs.uniform(*fr); dp=r*rs.uniform(.16,.28); c0=P[c]+N[c]*(r-dp)+rs.normal(size=3)*r*.12; G=np.maximum(G,np.clip(r-np.linalg.norm(P-c0,axis=1),0,.13))
        taper=np.clip((hi[2]-.2-P[:,2])/.45,.25,1); D-=G*taper
    if strata: u=np.array(V(sdir).normalized()); t=(Q@u)/strata+rs.rand(); f=t%1; D-=.016*np.clip(1-np.minimum(f,1-f)/.10,0,1)*(rs.rand(4000)[(np.floor(t+.5).astype(int))%4000]>.45)
    D+=grit*np.array([NZ.noise(V(p)*22) for p in P]); P+=N*D[:,None]; me.vertices.foreach_set('co',P.ravel()); me.polygons.foreach_set('use_smooth',[False]*len(me.polygons)); me.update(); return o
def joint(s,seed,ax=2,cham=.42,ch=7):
    """one bone of a stone finger: a bar with its long edges struck off, ends rounded over, then knocked about"""
    random.seed(seed); bm=box_(s); I=[i for i in range(3) if i!=ax]; m=min(s[I[0]],s[I[1]])
    for a in (1,-1):
        for b in (1,-1):
            p=V((0,0,0)); no=V((0,0,0)); p[I[0]]=a*s[I[0]]; p[I[1]]=b*s[I[1]]; no[I[0]]=a; no[I[1]]=b*random.uniform(.8,1.25); no.normalize(); cut(bm,p-no*m*cham*random.uniform(.8,1.2),no)
        for i in I:
            for b in (1,-1): p=V((0,0,0)); no=V((0,0,0)); p[ax]=a*s[ax]; p[i]=b*s[i]; no[ax]=a; no[i]=b*random.uniform(.7,1.3); no.normalize(); cut(bm,p-no*m*cham*random.uniform(.55,.95),no)
    chip(bm,ch,(.05*m,.20*m),seed+5); return bm
def fine(bm,L=.034):
    """dense enough to cut into, every hard edge kept"""
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    for k in range(9):
        E=[e for e in bm.edges if e.calc_length()>L]
        if not E: break
        bmesh.ops.subdivide_edges(bm,edges=E,cuts=1); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
def horn(g,P,R,seed,mt,sides=5,keel=.0,**k):
    """a fang: one hard edge down the front, faces hollowed by the flakes struck off them"""
    S=spline([V(p) for p in P],170); n=len(S); v=[];f=[]; SG=150; random.seed(seed); ph=random.uniform(-.12,.12); w=[random.uniform(.90,1.12) for _ in range(sides)]
    for i,p in enumerate(S):
        t=(S[min(i+1,n-1)]-S[max(i-1,0)]).normalized(); a=t.cross(V((0,1,0))).normalized(); b=t.cross(a); r=lerp1(R,i/(n-1))
        for j in range(SG):
            q=(j/SG*sides); e=int(q); h=q-e; a0,a1=[2*math.pi*(x+ph)/sides-math.pi*.62 for x in (e,e+1)]; w0,w1=w[e%sides],w[(e+1)%sides]; u=(a*math.cos(a0)+b*math.sin(a0))*w0*(1-h)+(a*math.cos(a1)+b*math.sin(a1))*w1*h; u*=1-.10*math.sin(math.pi*h); v.append(p+u*r)
    for i in range(n-1):
        for j in range(SG): q=(j+1)%SG; f.append((i*SG+j,i*SG+q,(i+1)*SG+q,(i+1)*SG+j))
    f+=[tuple(range(SG))[::-1],tuple((n-1)*SG+j for j in range(SG))]; return carve(mesh('horn',v,f,g[mt]),seed=seed,**k)
