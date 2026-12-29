"""the totem as a solid thing that can be walked round: faceted wolf with its jaws open, plank wings thrown up, horned owl"""
from carved import *
def Hb(g,P,mt,T,s=1,seed=0,ch=0): return hullp(g,[(s*x,y,z) for x,y,z in P],mt,'pl',seed=seed,ch=ch,T=T)
def fang(g,p,d,L,r,T,mt='bone2'):
    p,d=V(p),V(d).normalized(); a=d.cross(V((.3,1,.1))).normalized(); b=d.cross(a); P=[p+(a*math.cos(t)+b*math.sin(t))*r for t in [2*math.pi*i/5 for i in range(5)]]+[p+d*L]; return hullp(g,[tuple(q) for q in P],mt,'pl',T=T)
def wolf3(g,T,gape=.42):
    shut=gape<.1
    A,B,W,I='cyanw','cyanw','redw','tealw'; J=T@M.Translation(V((0,.05,-.18)))@M.Rotation(gape,4,'X')@M.Translation(V((0,-.05,.18)))   # jaw swings on its hinge
    sy=lambda P:P+[(-x,y,z) for x,y,z in P if abs(x)>1e-6]
    Hb(g,sy([(.52,.10,.72),(.60,.62,.55),(.40,.95,.0),(.60,.12,.10),(.46,.15,-.42),(.44,.70,-.5),(.30,-.10,.86),(.30,.6,.80)]),W,T)
    # muzzle: a ridge, two flanks, a palate
    Hb(g,[(-.12,-.40,.32),(.12,-.40,.32),(0,-.36,.40),(.13,-1.12,-.02),(-.13,-1.12,-.02),(0,-1.12,.06),(.10,-.4,.1),(-.10,-.4,.1),(.1,-1.1,-.12),(-.1,-1.1,-.12)],A,T)
    for s in(-1,1):
        Hb(g,[(.12,-.42,.28),(.34,-.30,.14),(.14,-1.10,-.03),(.21,-1.02,-.16),(.36,-.32,-.12),(.27,-.70,-.22),(.10,-1.05,-.20),(.12,-.3,-.1)],B,T,s)
        Hb(g,[(.35,-.31,.12),(.52,-.06,.10),(.48,-.02,-.22),(.28,-.68,-.20),(.36,-.32,-.13),(.3,.0,-.1)],A,T,s)
        # brow and eye
        Hb(g,[(.02,-.44,.38),(.14,-.52,.30),(.40,-.36,.40),(.68,-.06,.62),(.56,-.02,.80),(.18,-.22,.78),(.02,-.32,.62),(.4,.1,.6)],B,T,s)
        Hb(g,[(.14,-.44,.30),(.60,-.06,.50),(.62,-.02,.16),(.34,-.28,.14),(.3,.1,.3)],'obs',T,s)
        Hb(g,[(.19,-.475,.245),(.40,-.35,.36),(.58,-.15,.44),(.52,-.20,.28),(.34,-.37,.19),(.4,-.1,.3)],'lume',T,s)
        # cheek fins, swept back
        for i,(P,m_) in enumerate((([(.60,-.10,.50),(.62,-.04,.20),(1.22,.42,.66),(1.02,.34,.30),(.7,.2,.4)],A),([(.58,-.08,.18),(.54,-.02,-.10),(1.12,.42,.18),(.90,.36,-.10),(.6,.2,.0)],I),([(.52,-.06,-.10),(.46,.0,-.34),(.94,.42,-.26),(.72,.36,-.46),(.5,.2,-.2)],A),([(.44,.0,-.32),(.36,.06,-.52),(.66,.42,-.66),(.46,.36,-.78),(.4,.2,-.4)],I))): Hb(g,P,m_,T,s)
        # ears
        Hb(g,[(.14,-.10,.80),(.62,.02,.62),(.66,.34,.60),(.24,.38,.84),(.62,.30,1.78),(.34,.0,1.14),(.72,.14,1.10)],W,T,s)
        Hb(g,[(.30,-.09,.90),(.56,-.02,.80),(.60,.21,1.52),(.62,.07,1.08),(.38,.0,1.14),(.5,.1,1.0)],I,T,s)
        for k,(y,L) in enumerate(((-1.00,.24),) if shut else ((-1.02,.38),(-.80,.17),(-.60,.18))): fang(g,(s*(.155+.055*k),y,-.17-.008*k),(s*.03,-.05,-1),L,.070 if k==0 else .058,T)
        # lower jaw
        Hb(g,[(.0,-1.00,-.36),(.13,-.98,-.34),(.30,-.30,-.30),(.42,.05,-.20),(.38,.10,-.52),(.24,-.40,-.60),(.09,-.92,-.52),(.0,-.95,-.55),(.0,.1,-.3),(.0,-.4,-.62)],B if s>0 else B,J,s)
        for k,(y,L) in enumerate(() if shut else ((-.92,.32),(-.70,.15),(-.50,.15))): fang(g,(s*(.115+.06*k),y,-.36+.012*k),(s*.03,-.05,1),L,.062 if k==0 else .050,J)
        Hb(g,[(.10,-.94,-.55),(.24,-.42,-.62),(.36,.0,-.54),(.30,.10,-.80),(.12,-.55,-.82),(.2,.0,-.5)],I,J,s)
    Hb(g,[(-.135,-1.10,.075),(.135,-1.10,.075),(.17,-1.16,-.02),(-.17,-1.16,-.02),(.08,-1.20,-.12),(-.08,-1.20,-.12),(0,-1.21,.05),(.1,-1.0,-.05),(-.1,-1.0,-.05)],'obs',T)
    Hb(g,[(-.16,-.26,.62),(.16,-.26,.62),(0,-.40,.42),(0,-.16,.98),(-.13,.0,.86),(.13,.0,.86),(0,.1,.5)],I,T)
    # a dark gullet, the fire down in it, the tongue
    Hb(g,sy([(.10,-1.02,-.19),(.26,-.62,-.25),(.32,-.20,-.20),(.10,-1.0,-.12),(.28,-.2,-.05)]),'maw',T)
    Hb(g,sy([(.07,-.90,-.325),(.27,-.28,-.275),(.36,.02,-.17),(.08,-.88,-.42),(.3,.0,-.4)]),'maw',J)
    for s in(-1,1): Hb(g,[(.30,-.30,-.10),(.40,.10,.0),(.38,.12,-.5),(.24,-.14,-.42),(.30,.2,-.2)],'maw',T,s)
    if shut: return
    Hb(g,[(-.24,-.26,-.20),(.24,-.26,-.20),(-.24,-.12,-.60),(.24,-.12,-.60),(0,-.36,-.26),(0,-.24,-.56),(0,.2,-.3)],'lume',T)
    Hb(g,[(-.10,-.78,-.27),(.10,-.78,-.27),(-.18,-.28,-.20),(.18,-.28,-.20),(0,-.90,-.22),(0,-.3,-.18),(0,-.5,-.36)],'crim',J)
def owl3(g,T):
    sy=lambda P:P+[(-x,y,z) for x,y,z in P if abs(x)>1e-6]
    Hb(g,sy([(.60,-.02,.60),(.60,.95,.60),(.66,-.02,-1.1),(.66,.95,-1.1)]),'redw',T)
    owl(g,T)
    for s in(-1,1): Hb(g,[(.62,.04,.55),(.84,.30,.62),(.62,.8,.5),(.66,.0,-.9),(.88,.32,-1.0),(.66,.8,-1.0)],'tealw',T,s)
def wing3(g,s,T,lift=0,n=7):
    """a two-boned timber arm and long planks hung from it"""
    A=[V((.34,0,.0)),V((.86,-.04,.20+lift*.3)),V((1.18,.02,.92+lift))]
    for i in(0,1):
        a,b=A[i],A[i+1]; u=(b-a).normalized(); n_=V((-u.z,0,u.x)); r0,r1=((.17,.15),(.14,.05))[i]; P=[]
        for p,r in((a,r0),(b+u*(.05 if i==0 else .2),r1)): P+=[tuple(p+n_*r*e+V((0,y,0))) for e in(-1,1) for y in(-.10,.12)]+[tuple(p+n_*r*e*.5+V((0,-.16,0))) for e in(-1,1)]
        Hb(g,P,'redw',T,s,ch=2,seed=i)
        for f in((.55,) if i==0 else (.30,.62)):
            p=a.lerp(b,f); r_=r0+(r1-r0)*f*(.8 if i else 1); Hb(g,[tuple(p+n_*(r_+.022)*e+u*d+V((0,yy,0))) for e in(-1,1) for d in(-.035,.035) for yy in(-.13,.13)]+[tuple(p+n_*(r_+.02)*e*.5+u*d+V((0,-.19,0))) for e in(-1,1) for d in(-.035,.035)],'goldw' if f>.5 else 'tealw',T,s)
    for p,r in((A[1],.105),(A[0]+V((.16,0,.03)),.07)): Hb(g,[(p.x+math.cos(t)*r*q,p.y+y,p.z+math.sin(t)*r*q) for t in [2*math.pi*k/8 for k in range(8)] for y,q in((-.17,1),(-.23,.7))],'goldw',T,s)
    for k in range(n):
        f=k/(n-1); p=(A[0].lerp(A[1],f/.42) if f<.42 else A[1].lerp(A[2],(f-.42)/.58)); a=math.radians(176-122*f**1.1); u=V((math.sin(a),.06,math.cos(a))).normalized(); n_=V((u.z,0,-u.x)).normalized(); L=.60+.46*math.sin(math.pi*min(1,f*.95+.08)); w=.165+.03*math.sin(math.pi*f); y=.13-.030*k
        q=lambda e,l,d=0:tuple(p+u*L*l+n_*w*e+V((0,y+d,0)))
        def slab_(R,mt,lf=0): Hb(g,[q(e,l,-lf) for e,l in R]+[q(e*.98,l,.045-lf) for e,l in R],mt,T,s)
        slab_([(-.55,-.05),(-1,.45),(-1.0,.72),(1.0,.62),(1.0,.40),(.55,-.05)],'tealw')
        slab_([(-1.02,.735),(-.72,.97),(.30,1.12),(.86,.90),(1.02,.635)],'cyanw' if k%2 else 'redw',.006)
        Hb(g,[q(e*.09,l,d) for e in(-1,1) for l,d in((-.05,-.012),(.60,-.012),(.60,.0),(-.05,.0))],'goldw',T,s)
def body3(g,T):
    sy=lambda P:P+[(-x,y,z) for x,y,z in P if abs(x)>1e-6]
    Hb(g,sy([(.42,-.26,.95),(.46,.35,.95),(.40,-.26,.0),(.42,.35,.0)]),'redw',T)
    for s in(-1,1):
        Hb(g,[(.05,-.30,.42),(.20,-.29,.30),(.50,-.24,.80),(.42,-.24,.96),(.05,-.40,.45),(.40,-.36,.84),(.2,-.1,.5)],'tealw',T,s)
        Hb(g,[(.22,-.29,.28),(.34,-.28,.12),(.52,-.22,.48),(.50,-.23,.74),(.26,-.37,.27),(.46,-.33,.56),(.3,-.1,.4)],'redw',T,s)
    gem(g,'cyanw',0,.36,-.34,.15,.20,T)
def pcam(loc,to,lens,roll=0):
    camera(loc,to,(math.sin(math.radians(roll)),0,math.cos(math.radians(roll))),4); c=bpy.context.scene.camera.data; c.type='PERSP'; c.lens=lens; c.sensor_width=36; c.clip_start=.01
def totem(g,head=(0,0,0),lift=0,gape=.42,wy=0,ws=1,hz=1.42,hs=.62,gz=-.55,oz=(0,-.16,-.28),os_=.52,ot=0,rl=None,pole=0):
    mats(g); (lowearth(g,gz) if gz is not None else None); R=lambda a,x:M.Rotation(math.radians(a),4,x)
    owl3(g,at(*oz,os_)@R(ot,'X')); body3(g,M.Translation(V((0,0,.08))))
    for s in(-1,1): wing3(g,s,M.Translation(V((0,.10,.86)))@R(-s*wy,'Z')@M.Scale(ws,4),lift if rl is None or s<0 else rl)
    if pole: hullp(g,[(x*.36*q,y*.32*q+oz[1]+.2,z) for z,q in((oz[2]-.3,1),(-6,.9)) for x in(-1,1) for y in(-1,1)],'redw','pl'); [hullp(g,[(x*.42,y*.38+oz[1]+.2,z+d) for d in(0,.09) for x in(-1,1) for y in(-1,1)],m_,'pl') for z,m_ in((oz[2]-.95,'goldw'),(oz[2]-1.15,'tealw'),(oz[2]-1.7,'cyanw'),(oz[2]-2.4,'goldw'))]
    wolf3(g,M.Translation(V((0,-.06,hz)))@R(head[0],'Z')@R(head[1],'X')@R(head[2],'Y')@M.Scale(hs,4),gape)

def frozen(g,go):
    """the same thing cut from ice; its fire only shows in the true render"""
    import os; ex=set(bpy.data.objects); go(g); MP=dict(cyanw='glac',tealw='glab',redw='glab',goldw='glac',obs='glab',bone2='glac',crim='glab',maw='glab',icea='glac')
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o not in ex and o.name[:2] in('pl','sn')]:
        m=o.data.materials[0].name
        if m!='lume': o.data.materials[0]=g[MP.get(m,m)]

def drift_(g,T,A,B,w,seed,h=.07,s=1,hang=3,L=(.10,.24)):
    """snow packed along a ledge from A to B, broken into slabs, icicles off its lip"""
    random.seed(seed); A,B=V(A),V(B); d=B-A; n=max(2,int(d.length/.16)); u=d.normalized(); f=u.cross(V((0,0,1))).normalized()
    if f.y>0: f=-f
    for i in range(n):
        a,b=A+d*(i/n),A+d*((i+1.12)/n); h0=h*random.uniform(.7,1.3)*(math.sin(math.pi*(i+.7)/(n+.4))**.5); w0=w*random.uniform(.85,1.15); P=[]
        for p in(a,b): P+=[p+f*w0+V((0,0,-.02)),p-f*w0+V((0,0,-.02)),p+f*w0*.92+V((0,0,h0*.45)),p-f*w0*.8+V((0,0,h0*.5)),p+f*w0*.30+V((0,0,h0)),p-f*w0*.3+V((0,0,h0))]
        hullp(g,[(s*p.x,p.y,p.z) for p in P],'frost','sn',T=T)
    for k in range(hang):
        p=A.lerp(B,(k+random.uniform(.25,.75))/hang)+f*w*.85; l=random.uniform(*L); r_=l*.16; hullp(g,[(s*(p.x+math.cos(t)*r_),p.y+math.sin(t)*r_,p.z+.01) for t in [2*math.pi*j/5 for j in range(5)]]+[(s*(p.x+.01),p.y,p.z-l)],'icea','sn',T=T)
def carving(g,rise=.16,hs=.80,hz=1.40):
    """the totem as an object: square on its pole, mouth shut, snowed on"""
    mats(g); I=M.Identity(4)
    owl3(g,at(0,-.16,-.28,.54)); body3(g,M.Translation(V((0,0,.08)))); hullp(g,[(x*.36,y*.32+.04,z) for z in(-.8,-5) for x in(-1,1) for y in(-1,1)],'redw','pl')
    for z,m_ in((-.98,'goldw'),(-1.20,'tealw')): hullp(g,[(x*.42,y*.38+.04,z+d) for d in(0,.09) for x in(-1,1) for y in(-1,1)],m_,'pl')
    TW=[M.Translation(V((0,.10,.86)))@M.Rotation(math.radians(-s*6),4,'Z') for s in(-1,1)]
    for s,T in zip((-1,1),TW): wing3(g,s,T,rise)
    H=M.Translation(V((0,-.06,hz)))@M.Scale(hs,4); wolf3(g,H,-.13)
    for s in(-1,1):
        drift_(g,H,(.10,-.36,.77),(.58,-.03,.79),.10,3+s,.10,s,3)          # brow
        drift_(g,H,(.66,.02,.52),(1.20,.40,.66),.055,13+s,.07,s,2,(.08,.16))     # first cheek fin
        drift_(g,TW[(s+1)//2],(.40,-.04,.18),(.84,-.08,.36),.11,23+s,.09,s,0)     # upper arm
        drift_(g,I,(.06,-.42,.12),(.40,-.30,.16),.05,33+s,.05,s,2,(.08,.16))
        for x,z,l in((.50,.66,.30),(.66,.74,.42),(.82,.84,.26)): hullp(g,[(s*(x+math.cos(t)*.045),-.06+math.sin(t)*.045,z) for t in [2*math.pi*j/5 for j in range(5)]]+[(s*x,-.06,z-l)],'icea','sn')
    drift_(g,H,(-.02,-.42,.385),(-.0,-1.08,.055),.085,43,.075,1,0)          # down the muzzle
    for x,l in((-.10,.16),(.03,.26),(.12,.14)): hullp(g,[(x+math.cos(t)*.034,-.86+math.sin(t)*.034,-.60) for t in [2*math.pi*j/5 for j in range(5)]]+[(x,-.86,-.60-l)],'icea','sn',T=H)

def ledge(g,T,P,w,seed,h=.07,s=1,name='sn'):
    """packed snow along a path, one body, its top wind-cut"""
    random.seed(seed); Q=spline([V(p) for p in P],14); n=len(Q); v=[];f=[]
    for i,p in enumerate(Q):
        k=math.sin(math.pi*(i+.25)/(n-.5))**.5; H=h*k*random.uniform(.65,1.25); W=w*k*random.uniform(.85,1.15)
        for dy,dz in ((-1,-.25),(-.85,.45),(-.2,1),(.6,.7),(1,-.1)): v.append((s*p.x,p.y+dy*W,p.z+dz*H))
    for i in range(n-1):
        for j in range(5): f.append((i*5+j,i*5+(j+1)%5,i*5+5+(j+1)%5,i*5+5+j))
    f+=[(0,1,2,3,4),tuple(range(5*n-5,5*n))]; o=mesh(name,v,f,g['frost']); o.matrix_world=T; return o
def ice_tooth(g,T,p,L,s=1): r_=.026+L*.09; hullp(g,[(s*p[0]+math.cos(t)*r_,p[1]+math.sin(t)*r_,p[2]) for t in [2*math.pi*j/5 for j in range(5)]]+[(s*p[0],p[1],p[2]-L)],'frost','sn',T=T)
def wingS(g,s,T,n=9,L0=1.36):
    """a wing lowered as a roof: the arm arches out and forward, long planks hang from it edge over edge"""
    A=[V((.28,.06,-.02)),V((.86,-.14,.30)),V((1.42,-.58,.02))]
    for i in(0,1):
        a,b=A[i],A[i+1]; u=(b-a).normalized(); o_=u.cross(V((0,0,1))).normalized(); o_=o_ if o_.y<0 else -o_; n_=o_.cross(u); n_=n_ if n_.z>0 else -n_; r0,r1=((.17,.16),(.15,.07))[i]; P=[]
        for p,r in((a,r0),(b+u*(.05 if i==0 else .14),r1)): P+=[tuple(p+n_*r*e+o_*d) for e in(-1,1) for d in(-.10,.10)]+[tuple(p+n_*r*e*.5+o_*.155) for e in(-1,1)]
        Hb(g,P,'redw',T,s,ch=2,seed=i)
        for q in((.60,) if i==0 else (.32,.70)):
            p=a.lerp(b,q); r=r0+(r1-r0)*q+.022; Hb(g,[tuple(p+n_*r*e+u*c+o_*d) for e in(-1,1) for c in(-.035,.035) for d in(-.12,.12)]+[tuple(p+n_*r*e*.5+u*c+o_*.18) for e in(-1,1) for c in(-.035,.035)],'goldw' if q>.5 else 'tealw',T,s)
    p=A[1]; Hb(g,[tuple(p+V((math.cos(t)*.11*q,y,math.sin(t)*.11*q))) for t in [2*math.pi*k/8 for k in range(8)] for y,q in((-.18,1),(-.25,.7))],'goldw',T,s)
    for k in range(n):
        f=(k+.15)/(n-.4); p=(A[0].lerp(A[1],f/.5) if f<.5 else A[1].lerp(A[2],(f-.5)/.5)); al=(A[1]-A[0] if f<.5 else A[2]-A[1]).normalized(); a=math.radians(2+20*f**1.5); u=(V((math.sin(a),-.10-.12*f,-math.cos(a)))).normalized(); n_=(al-u*al.dot(u)).normalized(); o_=n_.cross(u); o_=o_ if o_.y<0 else -o_; L=L0*(.86+.30*math.sin(math.pi*min(1,f*.9+.12)))*(1-.16*f); w=.128; off=.02+.022*(n-k)
        q=lambda e,l,d=0:tuple(p+u*L*l+n_*w*e-o_*(off-d))
        def slab_(R,mt,lf=0): Hb(g,[q(e,l,lf) for e,l in R]+[q(e*.98,l,lf-.05) for e,l in R],mt,T,s)
        slab_([(-1,-.04),(-1.08,.5),(-1.05,.74),(1.05,.68),(1.08,.5),(1,-.04)],'tealw'); slab_([(-1.10,.75),(-.75,.95),(.1,1.05),(.85,.90),(1.10,.69)],'cyanw' if k%2 else 'redw',.008)
        c_=p+u*L*.60-o_*(off-.012); Hb(g,[tuple(c_+n_*math.cos(z)*.030+u*math.sin(z)*.030+o_*y) for z in [2*math.pi*j/6 for j in range(6)] for y in(0,.02)],'goldw',T,s)
def soldier(g,T):
    """one of the line: round copper helm with its single lens and grille, round shield, short blade"""
    h=lambda P,m_: hullp(g,P,m_,'mn',T=T); ring=lambda r,z,y0=0,n=10,k=1: [(math.cos(2*math.pi*i/n)*r,math.sin(2*math.pi*i/n)*r*k+y0,z) for i in range(n)]
    h([(x*w,y,z) for x in(-1,1) for w,y,z in((.24,-.17,.10),(.31,-.20,.44),(.22,-.13,.60),(.24,.17,.10),(.31,.20,.44),(.22,.15,.60),(.10,-.29,.40),(.08,-.24,.12))],'iron'); h([(x*w,y,z) for x in(-1,1) for w,y,z in((.20,-.235,.30),(.26,-.235,.50),(.06,-.33,.44),(.05,-.30,.24),(.18,-.2,.56),(.1,-.1,.4))],'f1')
    for s in(-1,1): h([(s*(.14+x),y-.02,z) for x in(-.09,.09) for y in(-.14,.10) for z in(-.22,.10)],'iron'); h([(s*(.14+x),y-.05,z) for x in(-.075,.075) for y in(-.15,.0) for z in(-.20,-.02)],'f1'); h([(s*(.14+x),y-.06,z) for x in(-.10,.10) for y in(-.20,.12) for z in(-.27,-.19)],'iron')
    for s in(-1,1): h([(s*(.34+x),y,.50+z) for x,y,z in((-.14,-.19,-.02),(.19,-.13,-.10),(-.14,.19,-.02),(.19,.13,-.10),(-.08,-.15,.17),(-.08,.15,.17),(.14,-.02,.12),(.02,-.22,-.08))],'f1'); h([(s*(.36+x),y,z) for x in(-.07,.07) for y in(-.09,.07) for z in(.12,.42)],'iron')
    h(ring(.24,.62)+ring(.315,.80)+ring(.30,.98)+ring(.19,1.14)+ring(.07,1.19),'f1')
    h([(x,-.27-.05*(1-abs(x)/.2),z) for x,z in((-.20,.70),(.20,.70),(-.22,.92),(.22,.92),(0,.64),(0,.96))]+[(0,-.1,.8)],'obs')
    for x in(-.12,-.04,.04,.12): h([(x+dx,-.335+abs(x)*.25+dy,z) for dx in(-.018,.018) for dy in(0,.06) for z in(.66,.80)],'bone2')
    h([(math.cos(t)*.065,-.35+dy,.885+math.sin(t)*.065) for t in [2*math.pi*i/8 for i in range(8)] for dy in(0,.08)],'goldw')
    h([(x,y,z) for x in(-.035,.035) for y,z in((-.27,1.02),(-.10,1.24),(.18,1.22),(.0,1.0))],'iron')
    c=(-.30,-.42,.28)
    for r,d,m_ in((.29,0,'iron'),(.235,-.03,'f1'),(.12,-.06,'iron'),(.075,-.095,'goldw')): h([(c[0]+math.cos(t)*r,c[1]+d+dy,c[2]+math.sin(t)*r) for t in [2*math.pi*i/12 for i in range(12)] for dy in(0,.06)],m_)
    h([(.46+dx,-.20+dy,z) for dx,dy,z in((-.065,0,.40),(.065,0,.40),(0,-.03,.40),(0,.03,.40),(-.055,0,1.02),(.055,0,1.02),(0,0,1.22))],'steel' if 'steel' in g else 'iron'); h([(.46+dx,-.20+dy,z) for dx in(-.11,.11) for dy in(-.03,.03) for z in(.36,.41)],'goldw')
def shelter(g,bow=25,hs=.88,hz=1.66,sold=(.04,-1.05,-.80,.60)):
    """the totem doing its one job: wings down as a roof of planks, a soldier dry underneath, the storm kept off"""
    mats(g); I=M.Identity(4); R=lambda a,x:M.Rotation(math.radians(a),4,x)
    hullp(g,[(x*.38,y*.34+.06,z) for z in(-1.5,.3) for x in(-1,1) for y in(-1,1)],'redw','pl')
    for z,m_ in((-.52,'goldw'),(-.72,'tealw')): hullp(g,[(x*.43,y*.40+.06,z+d) for d in(0,.10) for x in(-1,1) for y in(-1,1)],m_,'pl')
    owl(g,at(0,-.22,.06,.52)); body3(g,M.Translation(V((0,-.02,.30))))
    for s in(-1,1):
        T=M.Translation(V((0,.02,1.16))); wingS(g,s,T); ledge(g,T,[(.36,.0,.17),(.64,-.08,.36),(.90,-.17,.44),(1.14,-.36,.29),(1.44,-.60,.13)],.19,5+s,.13,s)
        for x,y,z,l in((.50,-.18,.02,.22),(.66,-.24,.09,.36),(1.08,-.50,.05,.30),(1.26,-.62,-.02,.18)): ice_tooth(g,T,(x,y,z),l,s)
    H=M.Translation(V((0,-.10,hz)))@R(bow,'X')@M.Scale(hs,4); wolf3(g,H,-.13)
    for s in(-1,1): ledge(g,H,[(.20,-.20,.84),(.42,-.08,.84),(.60,.0,.74)],.12,9+s,.10,s)
    # ground: bare earth in the lee, snow heaped where the wings end
    blob('gr',[((0,-.35,-1.36),(1.15,1.15,.42))],g['dirt'],vox=.05,smooth=6)
    x,y,z,k=sold; soldier(g,M.Translation(V((x,y,z)))@R(-14,'Z')@M.Scale(k,4))

def pile(g,T,P,w,h,seed,drip=.10,s=1):
    """snow heaped on a ledge: a soft crest, a ragged lip hanging over the front"""
    random.seed(seed); Q=spline([V(p) for p in P],34); n=len(Q); v=[];f=[]; lip=[random.uniform(.1,1) for _ in range(n//3+2)]; hh=[random.uniform(.75,1.2) for _ in range(n//5+2)]
    L=lambda A,x: A[int(x)]*(1-(x%1))+A[min(int(x)+1,len(A)-1)]*(x%1)
    for i,p in enumerate(Q):
        k=max(.02,math.sin(math.pi*(i+.2)/(n-.6)))**.45; H=h*k*L(hh,i/5); W=w*k; d=drip*k*L(lip,i/3)
        for dy,dz in ((-1.02,-d),(-1.12,-d*.4),(-1.0,H*.35),(-.62,H*.82),(-.1,H),(.5,H*.8),(1,.0),(0,-.03)): v.append((s*p.x,p.y+dy*W,p.z+dz))
    m_=8
    for i in range(n-1):
        for j in range(m_): f.append((i*m_+j,i*m_+(j+1)%m_,(i+1)*m_+(j+1)%m_,(i+1)*m_+j))
    f+=[tuple(range(m_)),tuple(range(m_*(n-1),m_*n))]; o=mesh('sn',v,f,g['frost'],True); o.matrix_world=T; return o
def drawn(g):
    """the same guardian set out flat for the pen: square to the paper, cel ice, buried in snow"""
    ex=set(bpy.data.objects); mats(g); I=M.Identity(4); R=lambda a,x:M.Rotation(math.radians(a),4,x)
    hullp(g,[(x*.40,y*.30+.06,z) for z in(-1.6,.3) for x in(-1,1) for y in(-1,1)],'redw','pl')
    for z,m_ in((-.56,'goldw'),(-.78,'tealw')): hullp(g,[(x*.45,y*.36+.06,z+d) for d in(0,.12) for x in(-1,1) for y in(-1,1)],m_,'pl')
    owl(g,at(0,-.22,.02,.58)); body3(g,M.Translation(V((0,-.02,.34)))@M.Diagonal((1.05,1,1,1)))
    for s in(-1,1):
        T=M.Translation(V((0,.02,1.20))); wingS(g,s,T,8,1.42); pile(g,T,[(.30,-.05,.13),(.60,-.10,.29),(.88,-.18,.40),(1.12,-.38,.27),(1.46,-.62,.08)],.15,.17,5+s,.13,s)
        for x,y,z,l in((.52,-.22,.02,.24),(.68,-.28,.08,.42),(.80,-.32,.12,.22),(1.05,-.50,.06,.36),(1.20,-.60,.0,.22),(1.36,-.68,-.05,.30)): ice_tooth(g,T,(x,y,z),l,s)
        pile(g,at(0,-.22,.02,.58),[(.16,-.42,.40),(.50,-.24,.60),(.92,-.02,.76)],.09,.13,31+s,.07,s)
    H=M.Translation(V((0,-.10,1.66)))@R(12,'X')@M.Scale(.86,4); wolf3(g,H,-.13)
    pile(g,H,[(-.56,-.10,.80),(-.28,-.24,.86),(0,-.26,.98),(.28,-.24,.86),(.56,-.10,.80)],.12,.17,9,.13)
    pile(g,H,[(0,-.42,.38),(0,-.70,.26),(0,-1.04,.09)],.02,.05,12,.0)
    for s in(-1,1): pile(g,H,[(.72,.02,.50),(.94,.20,.62),(1.18,.40,.68)],.07,.12,14+s,.06,s)
    for x,l in((-.12,.12),(.0,.24),(.11,.15)): ice_tooth(g,H,(x,-.84,-.60),l)
    MP=dict(cyanw='glac',tealw='glab',redw='glab',goldw='glac',bone2='glac',crim='glab',maw='glab')
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o not in ex and o.name.startswith('pl')]: m=o.data.materials[0].name; o.data.materials[0]=g[MP.get(m,m)]
