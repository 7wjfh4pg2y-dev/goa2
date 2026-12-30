"""NebKher's head: a skull in a cobra hood, on a gold collar. faces -y"""
from zhand import *
def nm(g):
    zm(g)
    for n,c in dict(inkz='#0a0812',skullz='#40c8d0',skinz='#4a6a90',hoodz='#2050a0',goldz='#d8a840',goldd='#a87828',ribz='#d8b050',redz='#b02838',stripz='#2a5a90',cloakz='#101838',lapis='#1a3a90',tealz='#20a0a0',socket='#06060e',toothz='#e8fff8').items(): g[n]=mat(n,c)
def two(E): return E+[((-c[0],)+tuple(c[1:]),r)+(((q[0][0],-q[0][1],-q[0][2]),) if q else ()) for c,r,*q in E]
def skull(g,T,jaw=0.,mood=0):
    """one head for all of them. mood +1 delighted, -1 wretched, 0 himself: only brow, eyes and the line of the teeth change"""
    h=mood>0; sd=mood<0; K=Ink(g,T); b_=lambda E,m='skullz',v=.018,s=3: K.add(B_(g,E,m,vox=v,sm=s,T=T)); j=.20-jaw
    brow=((.23,-.41,.205),(.245,.15,.085),(0,-24,0)) if not mood else ((.235,-.41,.285),(.240,.14,.078),(0,12,0)) if h else ((.225,-.43,.245),(.250,.15,.085),(0,31,0))
    chk=((.36,-.30,-.10),(.165,.19,.085),(0,26,0)) if not mood else ((.36,-.31,-.09),(.170,.20,.105),(0,4,0)) if h else ((.355,-.30,-.13),(.160,.19,.082),(0,34,0))
    mx=[((0,-.38,-.30),(.225,.20,.22)),((0,-.42,-.40),(.20,.16,.09))]
    if h: mx+=two([((.17,-.35,-.31),(.13,.16,.10),(0,-26,0))])
    if sd: mx+=two([((.17,-.36,-.43),(.095,.14,.12),(0,24,0))])
    if mood:
        wu,wl=(.245,.205) if h else (.215,.180); cu,cl=(2.1,2.0) if h else (-2.3,-1.9); zu,zl=(-.420 if h else -.375),-.735+j+(-.055 if h else .02)
        yu=lambda x:-.560+1.5*x*x; yl=lambda x:-.515+1.5*x*x; U=lambda x:V((x,yu(x),zu+cu*x*x)); Lw=lambda x:V((x,yl(x),zl+cl*x*x))
        rg=lambda f,w,r:[(tuple(f(w*1.06*(-1+2*i/22))),(r,r*1.05,r)) for i in range(23)]
        mx+=rg(U,wu,.046)+[((x,yu(x)+.05,zu+cu*x*x+.07),(.075,.09,.085)) for x in [wu*.9*(-1+2*i/8) for i in range(9)]]
    b_([((0,.16,.36),(.55,.60,.56)),((0,-.20,.42),(.36,.30,.34)),((0,-.46,.02),(.075,.13,.22))]+mx+two([brow,chk,((.43,-.06,-.03),(.07,.26,.075)),((.17,-.42,-.20),(.10,.12,.17),(0,14,0)),((.40,.05,.20),(.13,.30,.28))]))
    ch=lambda x:chainE([(x*.42,-.04,-.12),(x*.40,-.12,-.42+j*.55),(x*.28,-.27,-.80+j),(x*.07,-.40,-1.02+j)],[.075,.100,.110,.095])
    lo=[((0,-.42,-1.03+j),(.115,.12,.12)),((0,-.38,-.84+j),(.19,.13,.10))]
    if h: lo=[lo[0],((0,-.38,-.90+j),(.20,.13,.09))]+two([((.19,-.33,-.80+j),(.12,.12,.10),(0,-34,0))])
    if sd: lo=[lo[0],((0,-.40,-.80+j),(.15,.13,.12))]+two([((.17,-.34,-.90+j),(.11,.12,.09),(0,34,0))])
    if mood: lo+=rg(Lw,wl,.044)+[((x,yl(x)+.05,zl+cl*x*x-.07),(.075,.09,.085)) for x in [wl*.9*(-1+2*i/8) for i in range(9)]]
    b_(ch(1)+ch(-1)+lo)
    B_(g,[((0,-.10,-.52+j*.45),(.27,.26,.24-j*.45))]+(two([((.20,-.12,-.44+j*.4),(.12,.22,.15))]) if mood else []),'socket',vox=.035,T=T)
    for s in(-1,1):
        a=s*(-22 if not mood else 8 if h else 24); K.add(B_(g,[((s*.215,-.455,.045 if not h else .070),(.165 if not mood else .155,.10,.125),(0,a,0))],'socket',vox=.014,sm=2,T=T))
        if h: tube('gl',[(s*.212+.105*math.cos(q),-.570,.015+.100*math.sin(q)) for q in [math.pi*i/10 for i in range(11)]],[.012,.030,.035,.030,.012],g['glowz'],n=30,seg=10).matrix_world=T
        else: B_(g,[((s*.205,-.545,.040 if not sd else .012),(.098,.030,.036 if not sd else .040),(0,s*(-24 if not sd else 28),0))],'glowz',vox=.008,sm=1,T=T)
        hullp(g,[(s*.012,-.60,-.10),(s*.085,-.56,-.245),(s*.014,-.585,-.265),(s*.012,-.47,-.12),(s*.075,-.46,-.24)],'socket','pl').matrix_world=T
    if not mood:
        for x in(-.150,-.090,-.030,.030,.090,.150): cone('tu',V((x,-.555+1.6*x*x,-.42)),V((0,0,-1)),.125,.038,g['toothz'],n=8,seg=8).matrix_world=T
        for x in(-.115,-.057,.0,.057,.115): cone('tl',V((x,-.50+1.6*x*x,-.80+j)),V((0,0,1)),.15,.035,g['toothz'],n=8,seg=8).matrix_world=T
    else:   # the same teeth set in a ridge of bone that carries the smile or the wail; they shrink towards the corners
        for f,w,n,L,sg in((U,wu,6,.165 if h else .185,-1),(Lw,wl,5,.145 if h else .165,1)):
            for i in range(n):
                x=w*(-1+2*i/(n-1)); e=abs(x)/w; k=1-.38*e*e; p=f(x)+V((0,.022 if h or sg>0 else .058,sg*(.030 if h or sg>0 else .040))); sl=2*(cu if sg<0 else cl)*x
                cone('to',p,V((-sg*sl*-.28 if sg<0 else -sl*.28,-.05,sg)),L*k,min(.047,w/(n-1)*1.02)*(1-.12*e),g['toothz'],n=10,seg=10).matrix_world=T
    for s in(-1,1): tx=.200 if not mood else .262 if h else .235; cone('tk',V((s*tx,-.44+(.03 if mood else 0),-.78+j+(.10 if h else -.05 if sd else 0))),V((s*.10,-.12,1)),.42 if not mood else .36,.068 if not mood else .060,g['toothz'],bend=(s*.10,-.03,0),n=16,seg=10).matrix_world=T
    LN=[([(.05,.14),(.075,.24),(.06,.36)],.013),([(.12,.32),(.24,.40),(.36,.40)],.012),([(.14,.40),(.24,.48),(.33,.47)],.009)] if not mood else [([(.10,.44),(.24,.50),(.38,.44)],.011),([(.12,.54),(.23,.58),(.33,.55)],.008),([(.42,.13),(.49,.17)],.010),([(.43,.08),(.51,.08)],.010)] if h else [([(.05,.30),(.09,.42),(.20,.46)],.013),([(.04,.42),(.09,.53),(.19,.56)],.011),([(.21,-.10),(.18,-.20)],.012)]
    # brush: furrows, temples, seams in the bone, cheek hollows
    for s in(-1,1):
        for P,r in(*(LN),([(.40,.16),(.43,.02),(.40,-.06)],.011),([(.30,-.20),(.25,-.32),(.265,-.44)],.014),([(.35,-.22),(.32,-.34),(.33,-.46)],.010),([(.40,-.34),(.34,-.60),(.22,-.84)],.010),([(.10,-.92+j),(.05,-.98+j),(.055,-1.07+j)],.010)): K.line([(s*x,z) for x,z in P],r,(.1,1,.7,.08),20)
    for s in(-1,1):
        for P,r in(([(.06,.80),(.14,.72),(.12,.62),(.20,.56)],.007),([(.30,.72),(.26,.62),(.34,.55),(.30,.48)],.0065),([(.44,.42),(.38,.34),(.43,.28)],.006),([(.03,.02),(.055,-.05)],.007),([(.02,.06),(.06,.0)],.006),([(.44,-.02),(.38,-.07),(.30,-.05)],.007),([(.45,-.08),(.38,-.13),(.31,-.115)],.006),([(.13,-.30),(.12,-.40)],.006),([(.17,-.28),(.165,-.39)],.006),([(.07,-.33),(.07,-.41)],.0055),([(.41,-.42),(.35,-.52),(.30,-.70)],.006),([(.38,-.40),(.31,-.56),(.26,-.72)],.0055),([(.02,.26),(.045,.33)],.007),([(.16,.29),(.27,.345),(.37,.335)],.006),([(.18,.345),(.27,.375),(.34,.37)],.005)): K.line([(s*x,z) for x,z in P],r,(.1,1,.7,.08),16)
    K.line([(.02,.70),(-.03,.58),(.03,.50),(-.01,.40),(.02,.30)],.010,(.6,1,.7,.1),24); K.line([(.03,.50),(.12,.53),(.16,.60)],.007,(1,.7,.4,.1),12)
    return K
W_=[(0,.95),(.18,1.10),(.40,1.24),(.58,1.21),(.74,1.02),(.86,.76),(.94,.48),(1,.06)]
def hood(g,T,Z0=-.95,Z1=1.80,N=7):
    wv=lambda v:float(np.interp(v,[a for a,_ in W_],[b for _,b in W_])); nz=36
    def S(u,v,o=0.):   # u across, v up; cloth puffed between the ribs, which sweep down to the sides
        q=v+.13*abs(u)**1.3; puff=abs(math.sin(math.pi*N*q)); w=wv(v)*(1+.050*puff*abs(u)**2); d=.62*math.sqrt(max(0,1-u*u*.97))*min(1,.35+w)
        return V((u*w,.42-d-.05*puff-o,Z0+(Z1-Z0)*v))
    bm=bmesh.new(); U=[-1+2*i/72 for i in range(73)]; R=[[bm.verts.new(S(u,k/110)) for u in U] for k in range(111)]
    for a,b in zip(R,R[1:]): [bm.faces.new((a[i],a[i+1],b[i+1],b[i])) for i in range(72)]
    B=[[bm.verts.new(V((u*wv(k/110)*.97,.62,Z0+(Z1-Z0)*k/110))) for u in(-1,1)] for k in range(111)]
    for k in range(110): bm.faces.new((R[k][0],R[k+1][0],B[k+1][0],B[k][0])); bm.faces.new((R[k][72],B[k][1],B[k+1][1],R[k+1][72]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update(); obj('hood',bm,g['hoodz']).matrix_world=T
    for k in range(1,N+1):
        for s in(-1,1):
            P=[]
            for i in range(15):
                u=.05+.95*i/14; v=k/N-.13*u**1.3
                if .0<v<.985: P.append(S(s*u,v,.02))
            if len(P)>4: tube('rib',P,[.050,.046,.040,.036],g['ribz'],n=40,seg=10).matrix_world=T
    r_=random.Random(12)
    def along(f,u0,u1,r,mt='inkz',n=60,o=.012):
        for s in(-1,1):
            P=[]
            for i in range(29):
                u=u0+(u1-u0)*i/28; v=f(u)-.13*u**1.3
                if .02<v<.97: P.append(S(s*u,v,o))
            if len(P)>5: tube('ik',P,r,g[mt],n=n,seg=6).matrix_world=T
    for k in range(N):
        for q in(.30,.44,.58,.80):
            a=r_.uniform(.05,.30); b=r_.uniform(.62,1.0); along(lambda u,k=k,q=q:(k+q+.03*math.sin(u*9+k))/N,a,b,[.002,.0085,.007,.002])
        if k%2==0: along(lambda u,k=k:(k+.69+.075*(2*abs((u*15)%1-.5)-.5)*2)/N,.10,.96,[.0095]*3,'ribz',n=110,o=.016)
    for k in range(1,N+1):
        for i in range(12):
            u=.12+.075*i; v=k/N-.13*u**1.3
            if 0<v<.97:
                for s in(-1,1): p=S(s*u,v,.055); o=hullp(g,[p+V((.021*math.cos(a),0,.021*math.sin(a))) for a in [math.pi*j/3 for j in range(6)]]+[p+V((0,-.016,0))],'goldz','pl'); o.matrix_world=T
    # spine band and the eye on it
    P=[S(0,v,.045) for v in(.60,.68,.76,.84,.92,.98)]; tube('spine',P,[.115,.105,.09,.06],g['goldz'],n=30,seg=14,flat=.5,nrm=(0,1,0)).matrix_world=T
def eye(g,T,c,r):
    c=V(c)
    def f():
        P=lambda k,y:[(c.x+r*k*math.cos(t),c.y+y,c.z+r*k*.78*math.sin(t)*abs(math.sin(t))**.35) for t in [2*math.pi*i/28 for i in range(28)]]
        hullp(g,P(1.35,.06)+P(1.25,-.03),'goldz','pl'); hullp(g,P(.92,-.03)+P(.88,-.05),'socket','pl'); B_(g,[(tuple(c+V((0,-.06,0))),(r*.40,.05,r*.40))],'glowz',vox=.010,sm=1)
        hullp(g,[c+V((-r*.5,0,r*.7)),c+V((r*.5,0,r*.7)),c+V((0,-.03,r*1.9)),c+V((0,.08,r))],'goldz','pl')
    moved(T,f)
def coil(g,P,R,n,T=None,mt='ribz'):
    N=n*8; S=spline([V(p) for p in P],N); rad=[lerp1(R,i/N)*(.80+.24*abs(math.sin(math.pi*i/8))**.55) for i in range(N+1)]; O=[tube('hs',P,rad,g[mt],n=N,seg=18)]
    for k in range(1,n):
        i=k*8; d=(S[i+1]-S[i-1]).normalized(); q=d.cross(V((0,1,.01))).normalized(); u=d.cross(q); r=lerp1(R,i/N)*.86; O.append(tube('ik',[S[i]+(q*math.cos(a)+u*math.sin(a))*r for a in [2*math.pi*j/16 for j in range(17)]],[.017]*3,g['inkz'],n=32,seg=6))
    if T is not None:
        for o in O: o.matrix_world=T
def hoses(g,T):
    for s in(-1,1):
        for P,r,n in(([(.15,-.60,.80),(.24,-.86,1.02),(.40,-.80,1.22),(.54,-.24,1.30)],.100,9),([(.36,-.56,.66),(.58,-.82,.82),(.78,-.66,.96),(.92,-.10,.92)],.097,9),([(.52,-.40,.44),(.76,-.66,.48),(.97,-.50,.52),(1.10,.02,.38)],.090,8)): coil(g,[(s*x,y,z) for x,y,z in P],[r*.85,r,r,r*.85],n,T)
def bighose(g):
    for s in(-1,1): coil(g,[(s*x,y,z) for x,y,z in((.56,-.10,-.10),(.78,-.45,-.32),(.98,-.60,-.28),(1.20,-.50,-.06),(1.42,-.25,.10),(1.60,.10,-.02),(1.66,.25,-.60))],[.12,.145,.15,.15,.14],17)
IN=[(0,-1.22),(.36,-1.16),(.66,-.95),(.92,-.70),(1.25,-.50),(1.62,-.38),(2.0,-.30),(2.3,-.30)]; OU=[(0,-1.76),(.55,-1.68),(1.0,-1.44),(1.28,-1.20),(1.56,-1.04),(1.88,-.98),(2.2,-1.0),(2.4,-1.04)]
def collar(g):
    a=[V((x,0,z)) for x,z in IN]; b=[V((x,0,z)) for x,z in OU]; n=60; A=spline([V((-p.x,0,p.z)) for p in a[:0:-1]]+a,n*2); Bb=spline([V((-p.x,0,p.z)) for p in b[:0:-1]]+b,n*2); yy=lambda x:-.95+.30*x*x-.02*x**4; m=8
    bm=bmesh.new(); R=[]
    for p,q in zip(A,Bb): R.append([bm.verts.new((lambda c:V((c.x,yy(c.x)-.10*math.sin(math.pi*k/m)+.02*k/m,c.z)))(p.lerp(q,k/m))) for k in range(m+1)])
    for u,v in zip(R,R[1:]): [bm.faces.new((u[k],u[k+1],v[k+1],v[k])) for k in range(m)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update(); obj('col',bm,g['goldd'])
    for C,r in((A,.085),(Bb,.105)): tube('rim',[V((c.x,yy(c.x)-.05,c.z)) for c in C[::3]],[r]*5,g['goldz'],n=160,seg=12)
    # a broad collar: lapis and gold cells between the rims, a bead row above, bolts where it meets
    def cell(f0,f1,k0,k1,mt,h):
        P=[]
        for f in(f0,(f0+f1)/2,f1):
            i=f*2*n; j=min(int(i),2*n-1); p=A[j].lerp(A[j+1],i-j); q=Bb[j].lerp(Bb[j+1],i-j)
            for k in(k0,k1): c=p.lerp(q,k); y=yy(c.x)-.10*math.sin(math.pi*k)+.02*k; P+=[(c.x,y-h,c.z),(c.x,y+.05,c.z)]
        hullp(g,P,mt,'pl')
    N=18
    for i in range(N): cell((i+.05)/N,(i+.95)/N,.40,.84,('lapis','tealz','lapis','goldz')[int(abs(i-(N-1)/2))%4],.045)
    def L_(f,k,h=.05): i=f*2*n; j=min(int(i),2*n-1); p=A[j].lerp(A[j+1],i-j); q=Bb[j].lerp(Bb[j+1],i-j); c=p.lerp(q,k); return V((c.x,yy(c.x)-.10*math.sin(math.pi*k)+.02*k-h,c.z))
    for i in range(N):
        f0=i/N; w=1/N; G=i%4
        E=[[(.5,.48),(.5,.78)],[(.5,.54),(.26,.48)],[(.5,.54),(.74,.48)],[(.5,.64),(.26,.58)],[(.5,.64),(.74,.58)],[(.5,.74),(.26,.68)],[(.5,.74),(.74,.68)]] if G in(0,2) else [[(.5+.26*math.cos(a),.62+.13*math.sin(a)) for a in [2*math.pi*j/12 for j in range(13)]],[(.5+.08*math.cos(a),.62+.04*math.sin(a)) for a in [2*math.pi*j/8 for j in range(9)]]]
        for P in E: tube('ik',[L_(f0+w*x,k) for x,k in P],[.0085]*3,g['inkz'],n=max(6,len(P)*3),seg=6)
    for i in range(44):
        f=(i+.5)/44; p=L_(f,1.0,.02); q=(L_(f,1.0,.02)-L_(f,.8,.02)).normalized(); B_(g,[(tuple(p+q*.15),(.034,.030,.034)),(tuple(p+q*.21),(.044,.034,.052))],('goldz','lapis','tealz')[i%3],vox=.016,sm=1)
    for i in range(N*2): cell((i+.03)/N/2,(i+.97)/N/2,.17,.31,'goldd',.045)
def robes(g):
    B_(g,[((0,.0,-1.3),(1.5,.55,.7)),((0,.1,-.8),(1.15,.4,.45))],'cloakz',vox=.05)
    for k in range(9):
        x=(k-4)*.36; z0=-1.62+.42*(abs(x)/1.4)**1.6; c=V((x*.95,0,z0)); y=-.66+.25*x*x; q=.215
        hullp(g,[(x*.95-q*.8,y,z0),(x*.95+q*.8,y+.06,z0),(x*.95-q*.2,y-.14,z0),(x*1.20-q,y,z0-2.7),(x*1.20+q,y+.06,z0-2.7),(x*1.20-q*.3,y-.16,z0-2.7)],'redz','pl')
    for x,t in((-.40,-.05),(0,.02),(.40,.06)):
        P=[(x,-.86,-1.55),(x+t*.5,-.95,-1.95),(x+t,-.90,-2.6)]; tube('sp',P,[.145]*3,g['stripz'],n=20,seg=10,flat=.25,nrm=(0,1,0))
        for k in range(5): z=-2.0-.12*k; xx=x+t*.9*(k/6); beam(g,'toothz',(xx-.085,z),(xx+(.085 if k%2 else .0),z),.019,-1.02,.02,1,0); k%2 or beam(g,'toothz',(xx+.075,z+.02),(xx+.075,z-.02),.03,-1.02,.02,1,0)
def bust(g,turn=0,nod=0,jaw=0.):
    T=M.Translation(V((0,0,.02)))@Rm(turn,'Z')@Rm(nod,'X'); TS=T@M.Translation(V((0,-.14,.06)))@M.Scale(1.36,4); robes(g); collar(g); bighose(g); hood(g,T); hoses(g,T); K=skull(g,TS,jaw); eye(g,T,(0,-.72,1.32),.14); return K

def moodbust(g,mood):
    T=M.Translation(V((0,0,.02))); TS=T@M.Translation(V((0,-.14,.06)))@M.Scale(1.36,4); robes(g); collar(g); bighose(g); hood(g,T); hoses(g,T); skull(g,TS,.20,mood); eye(g,T,(0,-.72,1.32),.14)

def puppet(g):
    """the hand that holds the strings, reaching down out of the dark. gauntlet, dead blue skin, gilded claws"""
    T=M.Identity(4); K=Ink(g,T); b_=lambda E,m='skinz',s=4: K.add(B_(g,E,m,vox=.018,sm=s))
    J=[[(-.40,.0,.22),(-.64,-.24,.0),(-.74,-.24,-.36),(-.70,-.12,-.62)],[(-.14,.0,.15),(-.23,-.34,-.10),(-.28,-.34,-.50),(-.25,-.20,-.82)],[(.14,.0,.15),(.21,-.32,-.08),(.25,-.32,-.44),(.22,-.18,-.74)],[(.39,.0,.24),(.62,-.22,.05),(.74,-.22,-.26),(.72,-.10,-.50)]]; TH2=[(-.32,-.04,.72),(-.68,-.24,.62),(-.96,-.34,.34),(-1.02,-.30,.04)]
    b_([((-.28,.02,.42),(.16,.15,.30)),((-.09,.0,.40),(.14,.16,.32)),((.10,.0,.40),(.14,.16,.32)),((.27,.02,.44),(.15,.15,.28)),((0,.05,.70),(.36,.16,.30)),((-.28,-.02,.68),(.18,.16,.20))]+chainE([(0,.04,.85),(0,.06,1.15),(0,.08,2.2)],[.24,.22,.30],sq=(1,.8,1)))
    for j in J: b_(fing([V(p) for p in j],[.125,.112,.096,.066],.74,1.20))
    b_(fing([V(p) for p in TH2],[.145,.125,.105,.072],.78,1.16))
    for j in J+[TH2]: d=(V(j[3])-V(j[2])).normalized(); cone('cl',V(j[3])-d*.03,d,.34,.074,g['goldz'],bend=(0,-.04,0),n=12,seg=12); a=V(j[2]).lerp(V(j[3]),.55); q=d.cross(V((0,1,0))).normalized(); u=d.cross(q); tube('rg',[a+(q*math.cos(t)+u*math.sin(t))*.094 for t in [2*math.pi*k/20 for k in range(21)]],[.022]*3,g['goldz'],n=40,seg=8)
    for j in J:   # tendons fan from the wrist to each knuckle; creases over the joints
        a,b=j[0],j[1]; K.line([(a[0]*.25,.86),(a[0]*.7,.56),(a[0],.28)],.013,(.1,.8,1,.2),24); K.line([(a[0]*.25+.045,.80),(a[0]*.7+.05,.55),(a[0]+.05,.32)],.007,(.1,.8,1,.2),24)
        for p,q in((j[1],(V(j[2])-V(j[0]))),(j[2],(V(j[3])-V(j[1])))):
            for off in(-.05,0,.05): K.fold(p,q,.105,.62,.22,.0075,off)
        K.fold(j[0],V(j[1])-V(j[0]),.12,.6,-.3,.009,.0)
    for p,q in((TH2[1],V(TH2[2])-V(TH2[0])),(TH2[2],V(TH2[3])-V(TH2[1]))):
        for off in(-.05,0,.05): K.fold(p,q,.115,.6,.2,.0075,off)
    # bracer: banded gold with an inlaid eye
    for z,r,m in((1.02,.31,'goldz'),(1.52,.36,'goldz'),(1.98,.39,'goldz')): band(g,(0,.06,z),r,.065,m)
    band(g,(0,.06,1.27),.295,.20,'goldd'); band(g,(0,.06,1.75),.335,.18,'lapis')
    for i in range(9): t=math.radians(-170+20*i); d=V((math.cos(t),math.sin(t)*.92,0)); rivet(g,d.x*.32,1.02,.06+d.y*.32-.01,.034,'goldd',8)
    eye(g,T,(0,-.27,1.27),.105)
    for i in range(7): x=-.27+.09*i; y=.06-.92*math.sqrt(max(0,.345**2-x*x))-.012; tube('ik',[V((x,y,1.62)),V((x,y,1.88))],[.012]*3,g['ribz'],n=6,seg=6)
def gates(g):
    """a gate inside a gate inside a gate, each one farther off"""
    for i in range(6):
        k=.74**i; y=1.0*i; w=1.62*k; W=2.55*k; top=1.55*k+.42*(1-k); H_=.62*k; f=.40*k
        T=M.Translation(V((0,y,.0)))
        def one():
            for s in(-1,1): hullp(g,[(s*w,0,-4),(s*W,0,-4),(s*w*.94,0,top),(s*W*.90,0,top),(s*w,.4,-4),(s*W,.4,-4),(s*w*.94,.4,top),(s*W*.90,.4,top)],'tomb','pl')
            hullp(g,[(-W*.92,-.02,top),(W*.92,-.02,top),(-W*.92,-.02,top+H_*.45),(W*.92,-.02,top+H_*.45),(-W*.92,.4,top),(W*.92,.4,top),(-W*.92,.4,top+H_*.45),(W*.92,.4,top+H_*.45)],'tomb','pl')
            tube('tor',[(-W*.95,-.06,top+H_*.50),(0,-.06,top+H_*.50),(W*.95,-.06,top+H_*.50)],[.055*k]*3,g['goldd'],n=6,seg=10)
            for j in range(9): a0=-1+2*j/9; a1=-1+2*(j+.90)/9; hullp(g,[(a0*W*.95,.05,top+H_*.56),(a1*W*.95,.05,top+H_*.56),(a0*W*1.06,-.22*k,top+H_),(a1*W*1.06,-.22*k,top+H_),(a0*W*.95,.3,top+H_*.56),(a1*W*1.06,.3,top+H_)],'lapis' if j%2 else 'tealz','pl')
            # winged sun over the door
            c=(0,-.06,top+H_*.22); B_(g,[(c,(.105*k,.05,.105*k))],'goldz',vox=.012*max(k,.5),sm=1)
            for s in(-1,1):
                for q in range(3): tube('wg',[(s*.12*k,-.05,c[2]+(.05-.05*q)*k),(s*(.55-.10*q)*k,-.06,c[2]+(.10-.07*q)*k),(s*(1.05-.20*q)*k,-.05,c[2]+(.02-.08*q)*k)],[.034*k,.030*k,.008*k],g['goldz'],n=16,seg=6)
            for s in(-1,1):   # carving down the jambs
                for q in range(9): z=top-(.30+.36*q)*k; x=s*(w+W)/2*.95; r=.13*k; [tube('ik',[V((x+u*r,-.015,z+v*r)) for u,v in P],[.017*k]*3,g['inkz'],n=max(4,len(P)*3),seg=6) for P in ([[(-1,0),(-.4,.5),(.4,.5),(1,0),(.4,-.4),(-.4,-.4),(-1,0)],[(-.1,.1),(.1,.1),(.1,-.1),(-.1,-.1),(-.1,.1)],[(.2,-.4),(.6,-1)]],[[(-1,.5),(-.5,1),(0,.5),(.5,1),(1,.5)],[(-1,-.1),(-.5,.4),(0,-.1),(.5,.4),(1,-.1)],[(-1,-.7),(-.5,-.2),(0,-.7),(.5,-.2),(1,-.7)]],[[(0,0),(0,-1.1)],[(-.6,-.2),(.6,-.2)],[(0,0),(-.4,.6),(0,1),(.4,.6),(0,0)]])[(q+i)%3]]
                for x in(w*1.03,W*.87): tube('ik',[V((s*x,-.012,-3)),V((s*x*.945,-.012,top*.98))],[.010*k]*3,g['inkz'],n=4,seg=6)
        put(T,one)
