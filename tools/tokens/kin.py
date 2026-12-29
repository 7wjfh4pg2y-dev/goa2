"""Min's grenades, built like the approved mine: iron, brass, rivets, the same dirt, camera and light"""
from gr import *; import decal,cv2,numpy as np
def ground(g,seed=5,hole=True):
    blob('dirt',[((math.cos(a)*1.22,math.sin(a)*1.1,-.66+.06*math.sin(a*5)),(.42,.36,.28)) for a in [2*math.pi*k/13 for k in range(13)]]+[((0,0,-.98),(1.8,1.6,.35))],g['dirt'],vox=.05,smooth=3); random.seed(2)
    for p in ((-1.25,-.80,-.62),(1.22,-.82,-.62)): tuft(g,p,6,.42)
def shell(g,mat='ball',R=1.0,clear=False):
    """two iron halves, a bolted seam between them"""
    O=[ball('ball',(0,0,0),(R,R,R),g[mat]),lathe('seam',[(-.075,R*1.005),(-.06,R*1.05),(.06,R*1.05),(.075,R*1.005)],g['steel'],48)]
    for k in range(14):
        a=2*math.pi*k/14+.12
        if clear and math.sin(a)<-.62: continue
        O.append(ball('bolt',(math.cos(a)*R*1.05,math.sin(a)*R*1.05,0),(.05,.05,.05),g['brass']))
    return O
def plate(g,m,mt,r0,th,name='plate',step=.0060):
    """a flat drawing bent onto the front of the ball and given thickness"""
    K=decal.K; n=int(1/step); bm=bmesh.new(); V_={}
    def vt(i,j):
        if (i,j) not in V_:
            x,z=i*step,j*step; q=x*x+z*z; V_[(i,j)]=bm.verts.new((x*r0,-math.sqrt(max(.0,1-min(q,.98)))*r0,z*r0))
        return V_[(i,j)]
    for i in range(-n,n):
        for j in range(-n,n):
            x,z=(i+.5)*step,(j+.5)*step
            if x*x+z*z>.93: continue
            u,v=int((x-decal.X0)*K),int((decal.Z1-z)*K)
            if 0<=u<m.shape[1] and 0<=v<m.shape[0] and m[v,u]>127: bm.faces.new((vt(i,j),vt(i+1,j),vt(i+1,j+1),vt(i,j+1)))
    o=obj(name,bm,g[mt]); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=1; return o
def badge(g,k=1.18):
    """the skull off the warning sign, cast in brass, its eyes open to the fire inside"""
    m=decal.new(); d=decal.new(); E=lambda a,x,z,rx,rz,rot=0:decal.ellp(a,x*k,(z-.05)*k,rx*k,rz*k,rot); poly=lambda a,q:decal.poly(a,[(x*k,(z-.05)*k) for x,z in q])
    E(m,0,.22,.50,.40); E(m,-.36,.10,.17,.17); E(m,.36,.10,.17,.17); poly(m,[(-.27,.0),(-.25,-.34),(-.20,-.40),(.20,-.40),(.25,-.34),(.27,.0)]); m=decal.melt(m,.02)
    for q in (1,-1): E(d,q*.215,.14,.145,.155,q*14); E(d,q*.040,-.075,.032,.062,-q*20)
    d=decal.melt(d,.008); n=decal.new()
    for x,h in ((-.125,.13),(0,.16),(.125,.13)): poly(n,[(x-.024,-.46),(x-.016,-.40+h),(x+.016,-.40+h),(x+.024,-.46)])
    hole=cv2.bitwise_or(d,n); O=[plate(g,cv2.bitwise_and(m,255-hole),'au',1.045,.10),plate(g,cv2.dilate(m,np.ones((3,3),np.uint8)),'shadow',1.062,.004,'back')]
    ey=decal.new()
    for q in (1,-1): E(ey,q*.215,.13,.105,.115,q*14)
    O.append(plate(g,ey,'fire',1.074,.004,'eye'))
    for a in (25,65,115,155): t=math.radians(a); x,z=math.cos(t)*.42*k,(.17+math.sin(t)*.325)*k; O.append(ball('riv',(x*1.15,-math.sqrt(1-x*x-z*z)*1.15,z*1.15),(.034,.034,.034),g['steel']))
    return O
def straps(g,n=3,R=1.0,off=.3):
    O=[]
    for k in range(n):
        pts=[(0,math.sin(a)*R*1.01,math.cos(a)*R*1.01) for a in [2*math.pi*j/60 for j in range(61)]]; o=tube('strap',pts,[.085,.085],g['brass'],n=140,seg=10,flat=1,cap=False,nrm=(1,0,0)); o.matrix_world=M.Rotation(math.pi*k/n+off,4,'Z'); O.append(o)
    return O
def puff(g,L,seed=1):
    """the Dud's puff, more of it: few round lobes, one outline each"""
    random.seed(seed)
    for i,(x,y,z,r) in enumerate(L):
        a0=random.uniform(0,6.28); E=[((x,y,z),r*.80)]+[((x+math.cos(a0+k*1.571)*r*.46,y,z+math.sin(a0+k*1.571)*r*.46),r*random.uniform(.56,.66)) for k in range(4)]; blob('puff',E,g['puff'],vox=max(.025,r*.05),smooth=5)
CAM=((0,-7.5,4.4),(0,0,.20),(0,0,1),4.0)
