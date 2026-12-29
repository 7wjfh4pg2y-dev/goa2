"""the grenades again, at Pyro's level of drawing: relief, fangs, spikes, cracks; smoke with folds in it"""
from kin import *
NU,NV=32,20
UV_=np.array([(math.sin(math.pi*(j+.5)/NV)*math.cos(2*math.pi*i/NU),math.sin(math.pi*(j+.5)/NV)*math.sin(2*math.pi*i/NU),math.cos(math.pi*(j+.5)/NV)) for j in range(NV) for i in range(NU)])
UF_=np.array([(j*NU+i,(j+1)*NU+i,(j+1)*NU+(i+1)%NU,j*NU+(i+1)%NU) for j in range(NV-1) for i in range(NU)])
def on(x,z,r=1.0): return V((x*r,-math.sqrt(max(.03,1-x*x-z*z))*r,z*r))
def pl(m,q,close=True):
    P=spline([(x,0,z) for x,z in (q+[q[0]] if close else q)],140); return decal.poly(m,[(p.x,p.z) for p in P])
def mir(q): return [(-x,z) for x,z in q]
def both(m,q,sharp=False):
    for r in (q,mir(q)): (decal.poly if sharp else pl)(m,r)
    return m
def crack(m,pts,w,seed):
    random.seed(seed); n=len(pts)
    for i in range(n-1):
        a,b=pts[i],pts[i+1]; w0,w1=w*(1-i/(n-1))+.004,w*(1-(i+1)/(n-1))+.004; dx,dz=b[0]-a[0],b[1]-a[1]; h=math.hypot(dx,dz) or 1; px,pz=-dz/h,dx/h; decal.poly(m,[(a[0]+px*w0,a[1]+pz*w0),(b[0]+px*w1,b[1]+pz*w1),(b[0]-px*w1,b[1]-pz*w1),(a[0]-px*w0,a[1]-pz*w0)])
def billow(g,x,y,z,r,seed,mt='fog',n=34,up=.45):
    """a head of smoke: whole round puffs crowding one another, small ones on the crown and the edges (kept apart, so every fold gets its line)"""
    random.seed(seed); P=[]; B=[((x,y,z),(r*.86,r*.80,r*.82))]
    for k in range(400):
        u=V((random.gauss(0,1),random.gauss(-.6,.8),random.gauss(up,1))).normalized(); q=r*random.choice((.50,.44,.38,.32,.26)); p=V((x,y,z))+u*(r*.98-q*.35)
        if all((p-c).length>(q+w)*.62 for c,w in P): P.append((p,q)); B.append((tuple(p),(q,q,q)))
        if len(P)>=n: break
    v=np.concatenate([UV_*np.array(s_)+np.array(c_) for c_,s_ in B]); f=np.concatenate([UF_+i*len(UV_) for i in range(len(B))]); me=bpy.data.meshes.new('fog'); me.from_pydata(v.tolist(),[],f.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new('fog',me); link(o); o.data.materials.append(g[mt]); return o
def wisp(g,pts,rad,mt='fog'): return tube('wisp',pts,rad,g[mt],n=50,seg=14)

def trail(g,x,y,z,r,a0,tw,w,mt='fog',grow=1.0):
    """a curl of smoke peeling off: fat at the root, wound up to a point"""
    P=[]
    for k in range(26): f=k/25; a=math.radians(a0+tw*f); q=r*(1-.80*f); P.append((x+q*math.cos(a),y-.12*f,z+q*math.sin(a)*grow))
    return tube('trail',P,[w,w*1.05,w*.8,w*.5,w*.12],g[mt],n=80,seg=16)

def jet(g,p,d,r0,r1,L,bend,seed,n=9,mt='fog'):
    """smoke out of a hole: begins inside it at the hole's own width, leaves along its axis, swells and bends away"""
    p,d,bend=V(p),V(d).normalized(),V(bend); c=[]
    for k in range(n): f=(k/(n-1))**1.35; c.append((p+d*(L*f*(1-.35*f)-r0*.5)+bend*L*f*f,r0*.82+(r1-r0*.82)*f))
    for k,(q,r) in enumerate(c): billow(g,q.x,q.y,q.z,r,seed+k,mt,n=6 if k<2 else 16)
