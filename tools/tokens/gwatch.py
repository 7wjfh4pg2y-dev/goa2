"""Emmitt's pocket watch: brass case, enamel dial, an open heart that glows. faces -y, 12 o'clock at +z"""
from nbust import *
from tur import gear
C=lambda a,r,y=0:V((r*math.sin(a),y,r*math.cos(a)))     # clock angle: 0 = twelve, clockwise
TAU=2*math.pi
def gm(g):
    nm(g)
    for n,c in dict(dialz='#f0e0b8',steelz='#9aa8c0',bluez='#182a60',glassz='#c0f0ff').items(): g[n]=mat(n,c)
def ringt(g,r,m,mt,y=0,n=96,seg=14): return tube('rng',[C(TAU*i/n,r,y) for i in range(n+1)],[m]*3,g[mt],n=n*2,seg=seg)
def quad(g,mt,a0,a1,r0,r1,y,d=.03,nm_='pl',n=2):
    P=[C(a0+(a1-a0)*i/n,r,yy) for i in range(n+1) for r in(r0,r1) for yy in(y,y+d)]; return hullp(g,P,mt,nm_)
def bar(g,mt,p,q,w0,w1,y,d=.012):   # a pen stroke on the dial: p,q in x,z
    p,q=V((p[0],0,p[1])),V((q[0],0,q[1])); u=(q-p).normalized(); n=V((-u.z,0,u.x)); return hullp(g,[c+n*s*w+V((0,yy,0)) for c,w in((p,w0),(q,w1)) for s in(-1,1) for yy in(y,y+d)],mt,'pl')
ROM=['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI']
def roman(g,txt,a,r,h,y,mt='inkz',k=1.):
    """drawn strokes, thick and thin, feet towards the centre"""
    W=dict(I=.076,V=.175,X=.175); wd=sum(W[c] for c in txt)*h/.24*k; x=-wd/2; T=M.Rotation(a,4,'Y')@M.Translation(V((0,0,r)))
    def f():
        nonlocal x
        for c in txt:
            w=W[c]*h/.24*k; m=x+w/2; t,s=.021*h/.24,.008*h/.24; H=h/2
            if c=='I': bar(g,mt,(m,-H),(m,H),t,t,y)
            if c=='V': bar(g,mt,(m-w*.36,H),(m,-H),t,t*.8,y); bar(g,mt,(m+w*.36,H),(m,-H),s,s,y)
            if c=='X': bar(g,mt,(m-w*.36,H),(m+w*.36,-H),t,t,y); bar(g,mt,(m+w*.36,H),(m-w*.36,-H),s,s,y)
            x+=w
        for z in(-H,H): bar(g,mt,(-wd/2+.004,z),(wd/2-.004,z),s*1.1,s*1.1,y)
    moved(T,f)
def dial(g,y=-.03,heart=.47,skip=()):
    """enamel ring, railway track, numerals, a thread of guilloche"""
    n=96; bm=bmesh.new(); R=[[bm.verts.new(C(TAU*i/n,r,y+(0 if r>heart+.02 else .03))) for i in range(n)] for r in(1.05,heart+.03,heart)]
    for a,b in zip(R,R[1:]): [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for i in range(n)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('dial',bm,g['dialz'])
    ringt(g,.995,.0075,'inkz',y-.006,seg=6); ringt(g,.945,.0060,'inkz',y-.006,seg=6); ringt(g,heart+.075,.0055,'inkz',y-.006,seg=6)
    for i in range(60): a=TAU*i/60; w=.030 if i%5==0 else .008; quad(g,'inkz',a-w/1.0*.5,a+w*.5,.945,.995,y-.012,.01,n=1)
    for i,t in enumerate(ROM):
        if i not in skip: roman(g,t,TAU*i/12,.775,.255,y-.014,k=.86 if len(t)>3 else 1.)
def heart_(g,y=.14,r=.50,lit=True,spin=0):
    """the works behind the dial, black against the light"""
    disc_=[C(TAU*i/48,r,y) for i in range(48)]; hullp(g,disc_+[p+V((0,.05,0)) for p in disc_],'glowz' if lit else 'socket','pl')
    F=lambda x,z,yy,a:M.Translation(V((x,yy,z)))@M.Rotation(math.radians(90),4,'X')@M.Rotation(a,4,'Z')
    gear('g',F(-.17,.13,y-.06,.1+spin),.27,g['steelz'],14,5,.05); gear('g',F(.23,-.02,y-.05,.3-spin),.21,g['goldd'],12,4,.05); gear('g',F(-.06,-.27,y-.05,.2+spin),.18,g['ribz'],10,4,.05)
    ringt(g,.475,.030,'goldz',-.035)
def spade(g,a,L,w,y,mt='bluez',tail=.16,bend=0.):
    """a pierced spade hand"""
    T=M.Rotation(a,4,'Y')
    def f():
        bar(g,mt,(0,-tail),(0,L*.60),w*.42,w*.26,y); z=L*.66
        for s in(-1,1): tube('lp',[V((0,y,z-.085*w/.07)),V((s*w*1.15,y,z-.01)),V((s*w*.95,y,z+.055*w/.07)),V((0,y,z+.10*w/.07))],[w*.20,w*.30,w*.30,w*.22],g[mt],n=20,seg=8)
        bar(g,mt,(0,z+.09*w/.07),(0,L),w*.40,.004,y); hullp(g,[V((q*w*.55,y+d,-tail+z2)) for q in(-1,1) for d in(0,.012) for z2 in(-.03,.03)]+[V((0,y,-tail-.06))],mt,'pl')
    moved(T,f)
def hub(g,y): 
    for r,m,yy in((.085,'goldz',y),(.050,'goldd',y-.03),(.024,'socket',y-.05)): hullp(g,[C(TAU*i/20,r,yy+d) for i in range(20) for d in(0,.03)],m,'pl')
def case_(g,notch=72):
    """bezel, a chased band, the milled edge"""
    P=[C(TAU*i/64,1.30,.22) for i in range(64)]; hullp(g,P+[p+V((0,.12,0)) for p in P],'socket','pl')
    n=96; bm=bmesh.new(); R=[[bm.verts.new(C(TAU*i/n,r,-.085)) for i in range(n)] for r in(1.32,1.07)]; [bm.faces.new((R[0][i],R[0][(i+1)%n],R[1][(i+1)%n],R[1][i])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update(); obj('band',bm,g['goldd'])
    ringt(g,1.325,.068,'goldz',-.06); ringt(g,1.070,.044,'goldz',-.08); ringt(g,1.137,.010,'inkz',-.09,seg=6); ringt(g,1.250,.010,'inkz',-.09,seg=6)
    for i in range(notch): a=TAU*(i+.5)/notch; quad(g,'ribz',a-.030,a+.030,1.375,1.435,-.07,.14,n=1)
    for i in range(12):   # a stud on each hour, leaves chased between
        a=TAU*i/12; c=C(a,1.193,-.09); hullp(g,[c+V((.040*math.cos(t),0,.040*math.sin(t))) for t in [TAU*k/10 for k in range(10)]]+[c+V((0,-.045,0))],'tealz' if i%3 else 'lapis','pl')
        for s in(-1,1):
            f=lambda da,r:C(a+s*da,r-.007,-.098); tube('ik',[f(.055,1.20),f(.12,1.245),f(.19,1.20),f(.16,1.165),f(.135,1.195)],[.010,.010,.009,.007,.004],g['inkz'],n=20,seg=6); tube('ik',[f(.17,1.245),f(.225,1.235),f(.255,1.20)],[.004,.009,.004],g['inkz'],n=8,seg=6)
def crown(g,bow=True):
    """pendant, winding crown, bow"""
    def lat(prof,mt): 
        n=28; bm=bmesh.new(); R=[[bm.verts.new((r*math.cos(TAU*i/n),r*math.sin(TAU*i/n)*.8,z)) for i in range(n)] for z,r in prof]
        for a,b in zip(R,R[1:]): [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for i in range(n)]
        bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('cr',bm,g[mt])
    lat([(1.30,.26),(1.40,.17),(1.47,.13),(1.52,.15),(1.55,.15)],'goldz'); lat([(1.55,.13),(1.57,.215),(1.62,.235),(1.76,.225),(1.81,.18),(1.84,.09),(1.85,.02)],'goldd')
    for i in range(13): t=math.radians(-180+15*i); x=.236*math.cos(t); yy=.236*.8*math.sin(t); hullp(g,[V((x*q+dx,yy*q-.0,z)) for q in(1.0,1.10) for dx in(-.017,.017) for z in(1.60,1.77)],'ribz','pl')
    if bow: 
        P=[V((.36*math.sin(t)*(1.05),.05,1.86-.37*math.cos(t)*1.0)) for t in [math.radians(38+284*i/24) for i in range(25)]]; tube('bow',P,[.052,.062,.070,.062,.052],g['goldz'],n=60,seg=14)
        for s in(-1,1): rivet(g,s*.235,1.565,-.12,.055,'goldz',10)
def chain(g,P,n,r=.115,y=0,mt='steelz'):
    S=spline([V((x,y,z)) for x,z in P],n*6)
    for i in range(n):
        c=S[i*6+3]; u=(S[i*6+5]-S[i*6+1]).normalized(); w=V((-u.z,0,u.x)); fl=i%2==0
        if fl: tube('ln',[c+u*r*1.25*math.cos(t)+w*r*.72*math.sin(t) for t in [TAU*k/16 for k in range(17)]],[.034]*3,g[mt],n=36,seg=8)
        else: tube('ln',[c+V((0,-.05,0))-u*r*1.05,c+V((0,-.075,0)),c+V((0,-.05,0))+u*r*1.05],[.030,.036,.030],g[mt],n=8,seg=8)
