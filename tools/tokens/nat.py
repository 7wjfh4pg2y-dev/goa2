"""tree, rock and ice: grown and broken things, same dirt, light and pen as Min's set"""
from xin import *
from mathutils.bvhtree import BVHTree
def nm_():
    g=gm_()
    for n,c in (('bark','#8a5a3a'),('leafa','#4fae3a'),('leafb','#2f8a3a'),('leafc','#8fce3e'),('moss','#6fae3a'),('slate','#6d7a90'),('slateb','#56617a'),('icea','#4fd6c0'),('iceb','#2ab0a8'),('frost','#dff6fa'),('lume','#7df0ff')): g[n]=mat(n,c)
    return g
def mesh(name,v,f,mt,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f); me.validate(); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); o=bpy.data.objects.new(name,me); link(o); o.data.materials.append(mt); return o
def shard(g,base,d,L,r,seed,mt,sides=6,taper=.82,chisel=.35,jit=.16,ax=.0):
    """a broken column of stone or ice: flat faces, uneven ribs, a slanted point"""
    random.seed(seed); d=V(d).normalized(); a=d.cross(V((0,1,0))).normalized(); b=d.cross(a); base=V(base); v=[]; f=[]; w=[1+random.uniform(-jit,jit) for _ in range(sides)]; ph=random.uniform(0,1)+ax
    for q,k in ((-.15,1.0),(.45,(1+taper)/2+.08),(1-chisel,taper)):
        for i in range(sides): t=2*math.pi*(i+ph)/sides; up=(random.uniform(-.5,.5)*jit*L if q>.2 else 0)*(1 if q>.6 else .3); v.append(base+d*(L*q+up)+(a*math.cos(t)+b*math.sin(t))*r*k*w[i])
    t=random.uniform(0,6.28); v.append(base+d*L+(a*math.cos(t)+b*math.sin(t))*r*.28); n=len(v)-1
    for k in range(2):
        for i in range(sides): j=(i+1)%sides; f.append((k*sides+i,k*sides+j,(k+1)*sides+j,(k+1)*sides+i))
    for i in range(sides): f.append((2*sides+i,2*sides+(i+1)%sides,n))
    return mesh('shard',v,f,g[mt])
def vein(g,objs,pts,w,frm=(0,-1,.12),mt='lume',lift=.012):
    """a crack drawn on whatever faces us: pts are (x,z) as seen from the front"""
    T=[]; bpy.context.view_layer.update()
    for o in objs: me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); T.append(BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons]))
    D=-V(frm).normalized(); n=len(pts); P=[]
    for i in range(n-1):
        for k in range(8): f=k/8; P.append((pts[i][0]*(1-f)+pts[i+1][0]*f,pts[i][1]*(1-f)+pts[i+1][1]*f,(i+f)/(n-1)))
    P.append((*pts[-1],1.0)); L=[]
    for i,(x,z,f) in enumerate(P):
        a,b=P[max(i-1,0)],P[min(i+1,len(P)-1)]; dx,dz=b[0]-a[0],b[1]-a[1]; h=math.hypot(dx,dz) or 1; ww=w*(1-f)**.7*min(1,f*4.5+.03)**.8+.003; row=[]
        for s in (1,-1):
            q=V((x-s*dz/h*ww,0,z+s*dx/h*ww)); best=None
            for t in T:
                hit=t.ray_cast(q-D*6,D)
                if hit[0] is not None and (best is None or hit[3]<best[0]): best=(hit[3],hit[0])
            row.append(best[1]-D*lift if best else None)
        L.append(row)
    v=[];f=[]
    for i in range(len(L)-1):
        q=[L[i][0],L[i+1][0],L[i+1][1],L[i][1]]
        if all(p is not None for p in q) and max((q[a]-q[(a+1)%4]).length for a in range(4))<.42: k=len(v); v+=q; f.append((k,k+1,k+2,k+3))
    return mesh('vein',v,f,g[mt]) if f else None
def foliage(g,c,r,seed,mt,n=150,ll=.40):
    """a head of leaves: folded blades shingled over a ball, drooping"""
    random.seed(seed); c=V(c); v=[];f=[]; ga=math.pi*(3-math.sqrt(5))
    for i in range(n):
        z=1-2*(i+.5)/n; q=math.sqrt(1-z*z); t=ga*i+random.uniform(-.25,.25); u=V((q*math.cos(t),q*math.sin(t),z)); 
        if u.y>.45: continue
        ax=(u*.42+V((0,0,-.62))+V((random.uniform(-.35,.35),random.uniform(-.2,.2),random.uniform(-.15,.35)))+V((u.x*.45,0,0))).normalized(); sd=ax.cross(u); sd=sd.normalized() if sd.length>.01 else V((1,0,0)); L=r*ll*random.uniform(.8,1.25); w=L*.30; p=c+u*r*random.uniform(.80,.98)-ax*L*.35; k=len(v)
        v+=[p,p+ax*L*.42+sd*w,p+ax*L*.45+u*w*.42,p+ax*L*.42-sd*w,p+ax*L-u*L*.05]; f+=[(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+2),(k+2,k+4,k+3)]
    o=mesh('leaf',v,f,g[mt]); b=ball('core',c,(r*.84,r*.80,r*.80),g['leafb']); return o
def leafbit(g,p,s,seed,mt):
    random.seed(seed); u=V((random.uniform(-.5,.5),-1,random.uniform(-.2,.6))).normalized(); ax=V((random.uniform(-1,1),0,random.uniform(-1,.4))).normalized(); sd=ax.cross(u).normalized(); p=V(p); w=s*.34; return mesh('bit',[p,p+ax*s*.42+sd*w,p+ax*s*.45+u*w*.4,p+ax*s*.42-sd*w,p+ax*s],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],g[mt])

def jag(g,base,d,L,r,seed,mt):
    """a violent spike of slate: broken ribs, a shoulder snapped off part way, splinters along the side"""
    random.seed(seed); O=[shard(g,base,d,L,r,seed,mt,6,.52,.34,.22)]; D=V(d).normalized(); sx=D.cross(V((0,1,0))).normalized()
    for k,(q,sd) in enumerate(((.62,1),(.46,-1),(.32,1 if seed%2 else -1))): O.append(shard(g,V(base)+sx*sd*r*(.62+.14*k)+V((0,-.10-.05*k,0)),D+sx*sd*(.10+.06*k),L*q,r*(.52-.05*k),seed+k*7+1,mt,5,.55,.40,.22))
    return O
def mossy(g,x,y,z,w,seed,drop=.34):
    """moss over a ledge: tufts on top, beards hanging off the front"""
    random.seed(seed)
    for k in range(int(w/.09)+2):
        q=x+(k/(int(w/.09)+1)-.5)*w; foliage(g,(q,y+random.uniform(-.02,.04),z+random.uniform(-.03,.04)),random.uniform(.10,.14),seed*9+k,'moss',34,.8); cone('beard',(q+random.uniform(-.03,.03),y-.07,z-.02),(random.uniform(-.12,.12),-.05,-1),drop*random.uniform(.45,1.1),.045,g['moss'],n=8,seg=8)
