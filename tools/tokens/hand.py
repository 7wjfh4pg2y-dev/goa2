"""a closed hand, joint by joint. x across (thumb side +), palm towards -y, z up from the wrist"""
from carve import *
FX=(-.60,-.205,.205,.61); FS=(.84,.96,1.0,.98); ZM=(1.33,1.47,1.54,1.47)
def finger(i):
    x,s,z=FX[i],FS[i],ZM[i]; return [V((x,.40,z)),V((x*.98,-.40,z+.07)),V((x*.95,-.54,z+.07-.50*s)),V((x*.93,-.20,z+.07-.70*s))]
THUMB=[V((.50,.02,.22)),V((.80,-.36,.62)),V((.52,-.80,.93)),V((-.10,-.88,.90))]
def frame(a,b,side=(1,0,0),roll=0):
    """box axes: z along the bone, x as near as can be to `side`"""
    d=(b-a).normalized(); x=V(side); x=(x-d*x.dot(d)).normalized(); y=d.cross(x); m=M((x,y,d)).transposed().to_4x4() if False else mathutils.Matrix((x,y,d)).transposed().to_4x4(); m.translation=(a+b)/2; return m@M.Rotation(math.radians(roll),4,'Z')
import mathutils
def facet(o,size=.16,amt=.8,seed=0,front=True):
    """dress a smooth form with a chisel: every patch pulled flat onto its own plane"""
    me=o.data; n=len(me.vertices); P=np.zeros(n*3); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.zeros(n*3); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); rs=np.random.RandomState(seed); C=[]; 
    for c in rs.permutation(n):
        if all(((P[c]-P[k])**2).sum()>(size*(1-.35*((k*7)%5)/5))**2 for k in C): C.append(c)
        if len(C)>900: break
    C=np.array(C); dd,ii=cKDTree(np.hstack([P[C],N[C]*size*.9])).query(np.hstack([P,N*size*.9])); nc=N[C]+rs.normal(size=(len(C),3))*.07; nc/=np.linalg.norm(nc,axis=1)[:,None]; D=((P[C][ii]-P)*nc[ii]).sum(1); D=np.clip(D,-.10,.10)*amt; P+=nc[ii]*D[:,None]; me.vertices.foreach_set('co',P.ravel()); me.update(); return o
def apply_(o):
    bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=bpy.data.meshes.new_from_object(e); mt=o.data.materials[0]; o.modifiers.clear(); o.data=me
    if not me.materials: me.materials.append(mt)
    return o
def tidy(o,n=2):
    s=o.modifiers.new('s','SMOOTH'); s.iterations=n; s.factor=.5; return apply_(o)
def crease(o,L):
    """folds pressed in across a joint: [(point, normal of the fold's plane, half width, depth)], in hand space"""
    me=o.data
    for v in me.vertices:
        d=0
        for c,n,w,dp,R in L:
            q=v.co-V(c)
            if q.length<R: d=max(d,dp*max(0,1-abs(q.dot(n))/w)*min(1,(R-q.length)/R*3))
        if d: v.co-=v.normal*d
    me.update()
def nail(g,T,c,n,up,w,l,mt='slateb'):
    """a stone nail: a small arched plate let into the fingertip"""
    n=V(n).normalized(); up=V(up); up=(up-n*up.dot(n)).normalized(); s=up.cross(n); v=[];f=[]; K=14
    for lay,(k,h) in enumerate(((1.0,.0),(.90,.030))):
        for j in range(K): t=2*math.pi*j/K; a,b=math.cos(t),math.sin(t); a=math.copysign(abs(a)**.45,a); b=math.copysign(abs(b)**.7,b); v.append(V(c)+s*a*w*k*(1+.12*b)+up*b*l*k+n*(h-.10*(a*a)*w))
    f=[tuple(range(K,2*K))]+[(j,(j+1)%K,K+(j+1)%K,K+j) for j in range(K)]; o=mesh('nail',v,f,g[mt]); o.matrix_world=T; return o
def fissure(g,S,a,b,w,seed,n=7,amp=.055,kids=2,mt='lume'):
    """a glowing break wandering from a to b, thinnest at its ends, hairlines leaving it"""
    random.seed(seed); dx,dz=b[0]-a[0],b[1]-a[1]; h=math.hypot(dx,dz); nx,nz=-dz/h,dx/h; P=[]
    for i in range(n+1): f=i/n; k=(1 if i%2 else -1)*amp*random.uniform(.35,1.25)*(0 if i in(0,n) else 1); P.append((a[0]+dx*f+nx*k,a[1]+dz*f+nz*k))
    vein(g,S,P,w,mt=mt)
    for k in range(kids):
        i=2+k*2; s=1 if k%2 else -1; p=P[i]; q=(p[0]+dx/h*.09+nx*s*.10,p[1]+dz/h*.09+nz*s*.10); vein(g,S,[p,q,(q[0]+dx/h*.10+nx*s*.02,q[1]+dz/h*.10+nz*s*.02)],w*.55,mt=mt)
def cuff(g,T,z,rx,ry,h=.10,cy=.05):
    c=[(math.cos(t),math.sin(t)) for t in [2*math.pi*i/40 for i in range(41)]]
    for dz,r,mt,k in ((h,.062,'au',1),(-h,.062,'au',1.03),(0,.080,'aud',.985)): b=tube('cuff',[(x*rx*k,cy+y*ry*k,z+dz) for x,y in c],[r]*41,g[mt],n=110,seg=10); b.matrix_world=T
    for k in range(11): t=math.radians(-180+k*18); bm=bmesh.new(); ell(bm,(math.cos(t)*(rx+.065),cy+math.sin(t)*(ry+.065),z),(.050,.050,.050)); b=obj('stud',bm,g['au']); b.matrix_world=T
