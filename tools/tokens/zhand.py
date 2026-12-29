"""a dead left hand throwing the horns, built joint by joint. palm to the viewer (-y), z up, x across"""
from zlib_ import *
I_=[(-.39,.0,.48),(-.50,-.05,.97),(-.545,-.10,1.30),(-.52,-.17,1.55)]; L_=[(.38,.02,.40),(.53,-.03,.80),(.60,-.07,1.06),(.59,-.13,1.27)]
MF=[(-.135,.02,.54),(-.140,-.37,.80),(-.135,-.60,.52),(-.12,-.42,.24)]; RF=[(.135,.02,.51),(.140,-.35,.755),(.140,-.58,.49),(.13,-.40,.22)]
TH=[(-.27,-.12,-.36),(-.55,-.30,.00),(-.40,-.70,.27),(.02,-.86,.36)]
WR=(.02,.02,-.58)
def seg(a,b,r0,r1,waist=.80,n=12):   # one phalanx: fat at the ends, hollow between
    a,b=V(a),V(b); return [(a.lerp(b,i/n),(q,q*1.02,q)) for i in range(n+1) for q in [(r0+(r1-r0)*i/n)*(1-(1-waist)*math.sin(math.pi*i/n))]]
def fing(J,R,waist=.80,kn=1.10):
    E=[]
    for k in range(3): E+=seg(J[k],J[k+1],R[k],R[k+1],waist)
    for k in(1,2): E.append((V(J[k]),(R[k]*kn,R[k]*kn,R[k]*.95)))
    return E
def bonep(g,a,b,r,T,mt='bonez'):   # a phalanx as bone: two heads and a shaft
    a,b=V(a),V(b); d=(b-a).normalized(); s=V((d.z,0,-d.x)); E=seg(a,b,r*.62,r*.55,.72,max(12,int((b-a).length/.03)))
    for p,k in((a,1.0),(b,.92)):
        for q in(-1,1): E.append((p+s*q*r*.45*k,(r*.62*k,r*.70*k,r*.58*k)))
    return B_(g,E,mt,vox=.014,sm=6,T=T)
class Ink:   # brush lines laid on the surface as the viewer sees it
    def __init__(s,g,T): s.g,s.T,s.t=g,T,[]
    def add(s,o): bpy.context.view_layer.update(); bm=bmesh.new(); bm.from_mesh(o.data); s.t.append(BVHTree.FromBMesh(bm)); bm.free(); return o
    def hit(s,x,z):
        h=[q[0] for q in (t.ray_cast(V((x,-8,z)),V((0,1,0))) for t in s.t) if q[0] is not None]; return min(h,key=lambda p:p.y) if h else None
    def line(s,P,r=.013,prof=(.25,1,.8,.12),n=30,mt='inkz'):
        S=spline([V((x,0,z)) for x,z in P],n); run=[]; out=[]
        for i,p in enumerate(S):
            h=s.hit(p.x,p.z)
            if h is None or (run and abs(h.y-run[-1][1].y)>.09): out.append(run); run=[]
            if h is not None: run.append((i/n,h+V((0,-.004,0))))
        for run in out+[run]:
            if len(run)>4: o=tube('ik',[p for _,p in run],[r*lerp1(prof,t) for t,_ in run],s.g[mt],n=len(run)*2,seg=6); o.matrix_world=s.T
    def fold(s,c,d,r,w=.8,bow=.35,th=.013,off=0):   # a crease across a finger at c, finger running along d
        d=V((d[0],0,d[2])).normalized(); q=V((d.z,0,-d.x)); c=V(c)+d*off; s.line([((c+q*r*u*w+d*r*bow*(1-u*u)).x,(c+q*r*u*w+d*r*bow*(1-u*u)).z) for u in(-1,-.5,0,.5,1)],th,(.2,1,1,.2),18)
def hand(g,T,skin='flesh',bone=(),arm=-1.6,openarm=False,nail='claw',seed=3,glove=False):
    K=Ink(g,T); b_=lambda E,m=skin,v=.020,s=3: K.add(B_(g,E,m,vox=v,sm=s,T=T))
    # palm: heads of the long bones, heel of the hand, the hollow
    P=[((-.30,.02,.36),(.17,.16,.24)),((-.12,.03,.36),(.15,.15,.26)),((.10,.03,.34),(.15,.15,.26)),((.29,.03,.26),(.15,.15,.24)),((.02,.06,.02),(.36,.13,.44)),((.27,-.02,-.12),(.15,.16,.36),(0,-10,0)),((-.24,-.08,-.14),(.17,.18,.34),(0,20,0)),((.0,.03,-.40),(.25,.16,.20))]
    # forearm: narrow wrist, the ulna's knob, then the muscle
    A=chainE([WR,(.02,.04,-.85),(.03,.06,-1.2),(.03,.08,arm)],[.215,.200,.245,.29],sq=(1,.80,1))+[((.215,.05,-.72),(.085,.10,.11)),((-.17,.02,-.68),(.07,.09,.12))]
    if not openarm: P+=A
    else:
        P+=[((.02,.03,-.60),(.225,.17,.13))]
        for x0,x1,r in((-.125,-.16,.20),(.145,.185,.165)): bonep(g,(x0,.03,-.62),(x1,.06,-1.75),r,T)
        r_=random.Random(8)
        for x,L in((-.19,.22),(-.09,.12),(.02,.20),(.12,.10),(.21,.26)):   # skin torn off in tongues
            o=tube('fl',[(x,-.10+.6*x*x,-.60),(x*1.08,-.15+.6*x*x,-.60-L*.5),(x*1.02+r_.uniform(-.03,.03),-.12+.6*x*x,-.60-L)],[.075,.055,.006],g[skin],n=16,seg=10,flat=.5); K.add(o); o.matrix_world=T
        for P_,r in(([(.0,-.08,-.62),(.03,-.12,-.90),(-.03,-.07,-1.15),(.02,-.05,-1.6)],.034),([(.06,-.06,-.60),(.05,-.05,-1.0),(.09,-.05,-1.6)],.024)): o=tube('sinew',P_,[r,r,r*.8,r*.7],g['tong'],n=40,seg=8); o.matrix_world=T
    P+=seg(TH[0],TH[1],.17,.15,.95)
    b_(P)
    b_(fing(TH,[.16,.150,.130,.095],.84)+[((-.02,-.86,.355),(.13,.095,.105),(0,-10,0))])
    for J,k in((MF,1),(RF,.95)): b_(fing(J,[.150*k,.150*k,.135*k,.11*k],.88,1.08))
    for J,R,nm in((I_,[.150,.130,.112,.080],'I'),(L_,[.130,.112,.098,.070],'L')):
        if nm not in bone: b_(fing(J,R,.80,1.14))
        else:
            b_(seg(J[0],V(J[0]).lerp(V(J[1]),.42),R[0],R[0]*.88,.95)); r_=R[1]*.86
            bonep(g,V(J[0]).lerp(V(J[1]),.30),V(J[1])+(V(J[0])-V(J[1])).normalized()*.05,r_*1.05,T); bonep(g,V(J[1])+(V(J[2])-V(J[1])).normalized()*.05,V(J[2])+(V(J[1])-V(J[2])).normalized()*.045,r_*.92,T); bonep(g,V(J[2])+(V(J[3])-V(J[2])).normalized()*.045,V(J[3]),r_*.78,T)
        d=(V(J[3])-V(J[2])).normalized(); o=cone('cl',V(J[3])+d*.02,d,.30 if nm=='I' else .25,R[3]*.92,g[nail],bend=(.02 if nm=='I' else -.02,-.05,0),n=12,seg=12); o.matrix_world=T
    if glove:
        G=[(c,tuple(q+.040 for q in r),*k) for c,r,*k in P]
        for J,R in((I_,.150),(MF,.150),(RF,.145),(L_,.130)): t=.50 if J in(I_,L_) else .62; G+=seg(J[0],V(J[0]).lerp(V(J[1]),t),R+.035,R+.030,.97)
        G+=seg(TH[0],V(TH[1]).lerp(V(TH[2]),.30),.205,.195,.98); b_(G,'vest',.022,2)
        for J,R in((I_,.150),(L_,.130)):
            a_,b2=V(J[0]),V(J[1]); d=(b2-a_).normalized(); c=a_.lerp(b2,.50); q=V((d.z,0,-d.x)); u=d.cross(q); n=24
            o=tube('hem',[c+(q*math.cos(t)+u*math.sin(t))*(R+.028) for t in [2*math.pi*i/n for i in range(n+1)]],[.024]*3,g['trimz'],n=60,seg=8); o.matrix_world=T
        a_,b2=V(TH[1]),V(TH[2]); d=(b2-a_).normalized(); c=a_.lerp(b2,.32); q=d.cross(V((0,1,0))).normalized(); u=d.cross(q); o=tube('hem',[c+(q*math.cos(t)+u*math.sin(t))*.188 for t in [2*math.pi*i/24 for i in range(25)]],[.024]*3,g['trimz'],n=60,seg=8); o.matrix_world=T
    # the thumb's nail, seen full
    o=B_(g,[((-.005,-.955,.372),(.092,.030,.068),(0,-8,0)),((.055,-.950,.378),(.075,.028,.055),(0,-8,0))],nail,vox=.010,sm=1); o.matrix_world=T; K.add(o)
    # folds
    for J,R,nm in((I_,[.150,.130,.112],'I'),(L_,[.130,.112,.098],'L')):
        if nm in bone: continue
        for k in((1,2) if glove else (0,1,2)):
            d=V(J[k+1])-V(J[max(0,k-1)]) if k else V(J[1])-V(J[0])
            for off in((-.02,.045) if k else (.09,)): K.fold(J[k],d,R[k],.62,.16 if off<.02 else -.16,.0085,off)
    for J,k in((MF,1),(RF,.95)):   # backs of the bent knuckles
        x,z=J[1][0],J[1][2]
        for q,w in((.050,.45),(.0,.75),(-.055,.5)): K.line([(x-.12*w,z+q+.012),(x+.01,z+q-.010),(x+.12*w,z+q+.014)],.0075,(.2,1,1,.2),14)
    for q,w in((-.05,.8),(.0,1),(.05,.7)): K.line([(-.37+q-.03,.27+.10*w),(-.345+q,.27),(-.375+q,.27-.10*w)],.0115,(.2,1,1,.2),14)
    if glove:   # seams, eyelets, a strap: it was a garment
        K.line([(-.10,.12),(-.13,-.12),(-.06,-.40)],.014,(.3,1,1,.3)); 
        for k in range(6): z=.08-.085*k; x=-.115-.02*math.sin(k/5*3.1)+.012*k; K.line([(x-.045,z+.012),(x+.045,z-.012)],.0105,(1,1,1,1),8,'trimz')
        for x0,z0,x1,z1 in((.24,.10,.33,.02),(.20,-.02,.34,-.10),(-.36,-.10,-.24,-.20),(-.33,-.22,-.20,-.30)): K.line([(x0,z0),((x0+x1)/2,(z0+z1)/2-.025),(x1,z1)],.011,(.1,1,.8,.1),14)
        for x in(.17,.27,.37):
            h=K.hit(x,-.28+.10*abs(x-.27))
            if h: o=B_(g,[(h,(.034,.030,.034))],'studz',vox=.010,sm=1); o.matrix_world=T
        return K
    K.line([(-.05,.17),(-.10,.02),(-.09,-.18),(-.02,-.36)],.016,(.2,1,.9,.1)); K.line([(.10,.15),(.13,-.02),(.10,-.16)],.012,(.2,1,.7,.1)); K.line([(.33,.17),(.36,.0),(.35,-.22)],.010,(.1,1,.5,.1))
    if not openarm:
        for z,w in((-.50,.19),(-.555,.15)): K.line([(.01-w,z+.015),(.01,z-.015),(.01+w,z+.02)],.012,(.2,1,1,.2))
        for x0,x1,r in((-.045,-.06,.013),(.03,.035,.013),(.11,.13,.010)): K.line([(x0,-.62),(x0*1.0,-.85),(x1,-1.15)],r,(.2,1,.6,.05))
    return K

def grave(g,T,skull=False,hot=False,wide=1.0,th=.50):
    """a thick old stone, split from the crown to the shoulder, the loose piece slipping"""
    K=Ink(g,T); w=wide; arc=[(-.98*w*math.cos(t),.42+.84*math.sin(t)) for t in [math.pi*i/18 for i in range(0,19)]]
    cut=[(.20,1.27),(.10,1.04),(.27,.86),(.16,.62),(.44,.44),(.36,.20),(.66,.04),(.62,-.22),(.98*w,-.40)]
    L=[(-1.02*w,-1.9),(-.98*w,-.2),(-.94*w,-.10),(-.98*w,.02)]+[p for p in arc if p[0]<.19]+cut+[(1.02*w,-1.9)]; R=[p for p in arc if p[0]>.21]+[(1.0*w,.05),(.93*w,-.08),(.98*w,-.30)]+cut[::-1]
    def pc(P,Tm): poly(g,'tomb',P,0,th,.055); o=[q for q in bpy.data.objects][-1]; return o
    a=set(bpy.data.objects); poly(g,'tomb',L,0,th,.055); A=list(set(bpy.data.objects)-a); a=set(bpy.data.objects); poly(g,'tomb',R,0,th,.055); B=list(set(bpy.data.objects)-a)
    Q=M.Translation(V((.035,-.05,-.05)))@M.Translation(V((.9,0,-.4)))@Rm(3.5,'Y')@M.Translation(V((-.9,0,.4)))
    bpy.context.view_layer.update()
    for o in A+B:
        bake(o); 
        if o in B: o.data.transform(Q)
        K.add(o); o.matrix_world=T
    if skull:
        o=K.add(B_(g,[((-.16,-.24,.44),(.40,.14,.36)),((-.16,-.24,.12),(.25,.13,.20))],'tomb',vox=.03,sm=2)); o.matrix_world=T
        for s in(-1,1): o=B_(g,[((-.16+s*.17,-.36,.40),(.115,.05,.12),(0,s*14,0))],'darkz',vox=.018,sm=1); o.matrix_world=T
        o=hullp(g,[(-.16,-.40,.25),(-.21,-.40,.14),(-.11,-.40,.14),(-.16,-.30,.2)],'darkz','pl'); o.matrix_world=T
        for k in range(4): K.line([(-.28+.08*k,.10),(-.28+.08*k,-.05)],.012,(.5,1,.8,.3),10)
    # the border cut into the face, and the breaks that did not quite go through
    bd=[(-.78*w*math.cos(t),.40+.64*math.sin(t)) for t in [math.pi*i/18 for i in range(0,19)]]
    K.line([(-.80*w,-1.3),(-.80*w,-.3)]+bd+[(.80*w,-.3),(.80*w,-1.3)],.017,(1,1,1,1),160)
    if hot: K.line([(.17,1.20),(.09,1.02),(.24,.84),(.13,.62),(.40,.44),(.33,.18),(.62,.02),(.58,-.22)],.022,(1,1,1,.4),80,'glowz')
    for P,r in(([(.16,.62),(-.02,.50),(-.08,.34),(-.26,.24)],.018),([(.44,.44),(.52,.62),(.66,.66),(.72,.80)],.014),([(.66,.04),(.55,-.14),(.62,-.40),(.50,-.62),(.55,-.86)],.018),([(-.98,.30),(-.82,.24),(-.76,.08)],.015),([(.62,-.40),(.80,-.50),(.86,-.66)],.012)): K.line(P,r,(1,.8,.6,.05),40,'glowz' if hot and P[0]!=(-.98,.30) else 'inkz')
    return K
def cuffA(g,T,z=-.86,r=.235,h=.115,sp=1.0,rows=1):
    """a wrist strap: flat pyramid studs across the front, spikes only where they break the outline"""
    c=V((.02,.04,z))
    def f():
        band(g,tuple(c),r,h,'cuffz',ry=.86)
        for q in range(rows):
            zz=z+(q-(rows-1)/2)*h*.95
            for i in range(4):
                t=math.radians(-144+36*i*1.0); d=V((math.cos(t),math.sin(t)*.86,0)); p=V((c.x,c.y,zz))+d*(r+.02); u=V((-math.sin(t),math.cos(t)*.86,0)).normalized(); k=.066*(1.15 if rows==1 else .85)
                hullp(g,[p+u*k,p-u*k,p+V((0,0,k*1.1)),p-V((0,0,k*1.1)),p+d*.075],'studz','pl')
            for sd in(-1,1): spikez(g,V((c.x+sd*(r+.01),c.y-.03,zz)),V((sd,-.12,.18)),.30*sp,.078)
    moved(T,f)

def sleeve(g,T,z=-.74):
    """the end of a stage coat: purple, zipper teeth round the hem, torn at one side"""
    def f():
        n=44; bm=bmesh.new(); cy=.06
        rad=lambda i:1+.05*math.sin(3*2*math.pi*i/n+.6)+.03*math.sin(7*2*math.pi*i/n)
        hem=lambda i:.045*math.sin(2*2*math.pi*i/n+1)
        R=[]
        for zz,r in((-1.95,.42),(-1.45,.385),(-1.12,.385),(z-.03,.440),(z,.440),(z,.390),(z-.30,.30)):
            R.append([bm.verts.new((.03+math.cos(2*math.pi*i/n)*r*rad(i),cy+math.sin(2*math.pi*i/n)*r*.86*rad(i),zz+(hem(i) if zz>-1.05 else 0))) for i in range(n)])
        for a,b in zip(R,R[1:]): [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for i in range(n)]
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update(); obj('slv',bm,g['vest'])
        for i in range(0,n,2):
            t=2*math.pi*(i+.5)/n; r=.455*rad(i+.5); d=V((math.cos(t),math.sin(t)*.86,0)); u=V((-math.sin(t),math.cos(t)*.86,0)); p=V((.03,cy,z-.045+hem(i+.5)))+d*r
            hullp(g,[p+u*a*.026+d*b*.034+V((0,0,c*.078)) for a in(-1,1) for b in(-1,1) for c in(-1,1)],'trimz','pl')
    a=set(bpy.data.objects); moved(T,f); K=Ink(g,T)
    for o in set(bpy.data.objects)-a:
        if o.name.startswith('slv'): K.add(o)
    for P in([(-.26,-1.00),(-.08,-1.09),(.12,-1.06)],[(-.32,-1.16),(-.12,-1.27),(.08,-1.24)],[(.34,-.98),(.22,-1.12),(.26,-1.34)],[(.06,-.96),(.02,-1.02),(.05,-1.10)],[(-.30,-1.34),(-.10,-1.43),(.16,-1.38)]): K.line(P,.012,(.1,1,.7,.1))
