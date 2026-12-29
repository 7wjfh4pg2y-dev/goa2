"""a totem cut from planks and facets: every plate its own block, so every joint gets its own pen line"""
from wolfice import *
EX=dict(redw='#a8482e',tealw='#35a79a',cyanw='#6fe6f0',goldw='#ffc93a',lacw='#2a1c4a',lacb='#3a2a80',lacc='#1d5a80',f0='#ffd23a',f1='#ff8a2a',f2='#ff3d6e',f3='#c23ae0',f4='#5a4af0',f5='#1fa8e8',f6='#1fd8a8',fd='#1a1040')
def mats(g):
    for n,c in EX.items(): g[n]=mat(n,c)
def plate(g,mt,P,dep=.16,bev=.022,T=None,name='pl'):
    """P: (x,z,y) corners of the front, y towards the eye is negative; the rim is struck off so it takes the light"""
    P=[V((p[0],p[2],p[1])) for p in P]; n=len(P); c=sum(P,V((0,0,0)))/n; ar=sum((P[i].x*P[(i+1)%n].z-P[(i+1)%n].x*P[i].z) for i in range(n))
    if ar<0: P=P[::-1]
    inn=[]
    for i,p in enumerate(P):
        a,b=(P[i-1]-p),(P[(i+1)%n]-p); d=(a.normalized()+b.normalized()); s=1 if (V((p.x-c.x,0,p.z-c.z))).dot(d)<0 else -1; d=d.normalized()*s if d.length>.05 else (c-p).normalized(); inn.append(p+d*bev*1.5+V((0,-bev,0)))
    v=[tuple(p) for p in inn]+[tuple(p) for p in P]+[tuple(p+V((0,dep,0))) for p in P]; f=[tuple(range(n))]
    for k in (0,n):
        for i in range(n): j=(i+1)%n; f.append((k+n+i,k+n+j,k+j,k+i))
    f.append(tuple(range(2*n,3*n))[::-1]); o=mesh(name,v,f,g[mt])
    if T is not None: o.matrix_world=T
    return o
def both(g,mt,P,**k): plate(g,mt,P,**k); return plate(g,mt,[(-p[0],)+tuple(p[1:]) for p in P],**k)
def hullp(g,P,mt,name='ice',seed=0,ch=0,T=None):
    bm=bmesh.new(); [bm.verts.new(V(p)) for p in P]; bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.dissolve_limit(bm,angle_limit=.05,verts=bm.verts[:],edges=bm.edges[:])
    if ch: chip(bm,ch,(.012,.04),seed)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=obj(name,bm,g[mt],False)
    if T is not None: o.matrix_world=T
    return o
def at(x,y,z,s,rz=0): return M.Translation(V((x,y,z)))@M.Rotation(math.radians(rz),4,'Y')@M.Scale(s,4)
def wolf(g,T,A='cyanw',B='cyanw',W='redw',I='tealw',eye='lume',nose='obs',deep='obs'):
    k=dict(T=T); hullp(g,[(x*.60,y,z) for x in(-1,1) for y in(-.05,.6) for z in(.62,-.45)]+[(x*.34,y,1.0) for x in(-1,1) for y in(-.05,.5)],W,'pl',T=T)
    plate(g,B,[(-.17,.80,-.18),(0,1.02,-.12),(.17,.80,-.18),(.115,.34,-.36),(0,.14,-.46),(-.115,.34,-.36)],**k)
    plate(g,A,[(-.10,.12,-.46),(0,.17,-.50),(.10,.12,-.46),(.165,-.50,-1.0),(-.165,-.50,-1.0)],dep=.4,**k)
    plate(g,nose,[(-.17,-.50,-1.05),(.17,-.50,-1.05),(.12,-.70,-1.04),(0,-.79,-1.0),(-.12,-.70,-1.04)],dep=.3,**k)
    both(g,A,[(.115,.13,-.44),(.185,-.50,-.96),(.35,-.60,-.62),(.37,-.24,-.46),(.25,.03,-.36)],dep=.35,**k)
    both(g,B,[(.02,-.82,-.92),(.13,-.72,-.95),(.19,-.53,-.90),(.35,-.63,-.60),(.24,-.93,-.52),(.02,-1.06,-.60)],dep=.3,**k)
    both(g,deep,[(.12,.31,-.16),(.63,.50,-.10),(.66,.17,-.10),(.30,-.02,-.14),(.13,.12,-.20)],**k)
    both(g,eye,[(.21,.13,-.24),(.36,.27,-.23),(.57,.345,-.20),(.55,.20,-.20),(.37,.08,-.23)],dep=.05,bev=.012,**k)
    both(g,B,[(.125,.33,-.46),(.18,.79,-.20),(.58,.72,-.14),(.70,.50,-.24),(.40,.36,-.40)],dep=.2,**k)
    both(g,A,[(.72,.50,-.12),(1.04,.62,.06),(.98,.27,.04),(.69,.19,-.14)],**k)
    both(g,B,[(.68,.16,-.15),(.96,.23,.03),(.83,-.14,.02),(.40,.01,-.30)],**k)
    both(g,A,[(.40,-.03,-.30),(.80,-.18,.0),(.64,-.50,-.06),(.39,-.27,-.38)],**k)
    both(g,B,[(.385,-.31,-.38),(.61,-.54,-.08),(.40,-.80,-.14),(.37,-.60,-.42)],**k)
    both(g,W,[(.19,.86,-.05),(.36,1.10,.0),(.56,1.78,.10),(.90,1.02,.08),(.92,.60,.06),(.60,.76,-.06)],dep=.22,**k)
    both(g,I,[(.42,.93,-.07),(.57,1.50,.02),(.77,.98,.0),(.74,.80,-.03)],dep=.1,**k)
def owl(g,T,A='cyanw',B='cyanw',W='redw',eye='lume',deep='obs',horn=True,H='cyanw',beak='goldw'):
    k=dict(T=T); hullp(g,[(x*.62,y,z) for x in(-1,1) for y in(-.02,.7) for z in(.55,-.80)],W,'pl',T=T)
    plate(g,A,[(-.60,.62,-.08),(-.22,.52,-.22),(0,.60,-.24),(.22,.52,-.22),(.60,.62,-.08),(.26,.34,-.34),(0,.06,-.50),(-.26,.34,-.34)],**k)
    both(g,deep,[(.10,.20,-.16),(.80,.46,-.06),(.74,.04,-.06),(.32,-.08,-.12),(.12,.0,-.18)],**k)
    both(g,eye,[(.21,.10,-.24),(.42,.23,-.22),(.66,.30,-.17),(.62,.12,-.17),(.36,.02,-.22)],dep=.05,bev=.012,**k)
    both(g,B,[(.04,.08,-.52),(.27,.36,-.36),(.63,.63,-.10),(.90,.72,.02),(.86,.46,-.12),(.46,.30,-.32)],dep=.16,**k)
    plate(g,beak,[(-.13,.06,-.46),(0,.02,-.64),(0,-.52,-.72)],dep=.3,**k); plate(g,beak,[(.13,.06,-.46),(0,.02,-.64),(0,-.52,-.72)],dep=.3,**k)
    both(g,A,[(.15,.02,-.36),(.33,-.05,-.30),(.72,.02,-.10),(.90,.42,.0),(.94,.05,.0),(.62,-.30,-.16),(.20,-.34,-.40)],**k)
    both(g,B,[(.05,-.48,-.50),(.19,-.37,-.40),(.62,-.33,-.16),(.93,.0,.0),(.80,-.50,.0),(.42,-.76,-.12),(.03,-.80,-.26)],**k)
    if horn:
        c=(0,1.18); R=((.34,.60),(.35,.66),(.37,.66),(.42,.58)); A_=(-62,-30,2,34,56)
        for i in range(4):
            a0,a1=[math.radians(a) for a in (A_[i]+2,A_[i+1]-2)]; r0,r1=R[i]; q=R[min(i+1,3)] if i<3 else (.52,.53)
            both(g,H if i%2 else B,[(math.cos(a0)*r0,c[1]+math.sin(a0)*r0,-.12),(math.cos(a0)*r1,c[1]+math.sin(a0)*r1,-.06),(math.cos(a1)*q[1],c[1]+math.sin(a1)*q[1],-.02),(math.cos(a1)*q[0],c[1]+math.sin(a1)*q[0],-.06)],dep=.14,**k)
def disc(g,mt,x,z,y,r,n=12,dep=.06,T=None,bev=.012): return plate(g,mt,[(x+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n),y) for i in range(n)],dep=dep,bev=bev,T=T)

def lowearth(g,dz=-.36,**k):
    a=set(bpy.data.objects); earth(g,**k)
    for o in set(bpy.data.objects)-a: o.matrix_world=M.Translation(V((0,0,dz)))@o.matrix_world
def arc(g,mt,cx,cz,y,prof,a0,a1,n,dep=.06,bev=.006,name='pl'):
    """a crescent cut in short lengths; prof(t) -> inner, outer radius"""
    v=[];f=[]
    for i in range(n+1):
        t=i/n; a=math.radians(a0+(a1-a0)*t); r0,r1=prof(t)
        for r,yy in ((r0,y),(r1,y),(r1,y+dep),(r0,y+dep)): v.append((cx+math.cos(a)*r,yy,cz+math.sin(a)*r))
    for i in range(n):
        for j in range(4): f.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
    f+=[(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)]; return mesh(name,v,f,g[mt])
def gem(g,mt,x,z,y,w,h,T=None): 
    return hullp(g,[(x+dx*w,y+dy*w,z+dz*h) for dx,dy,dz in ((-1,0,.25),(1,0,.25),(0,-.8,.25),(0,.8,.25),(0,0,1),(0,0,-1))],mt,'pl',T=T)
