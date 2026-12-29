"""the totem again from nothing: turned three-quarters, jaws open, every feather and tuft cut on its own"""
from carved import *; from carve import horn as fang_
KEY=(-4.6,-4.4,4.6)
Rz=lambda a:M.Rotation(math.radians(a),4,'Z')
def loft(g,mt,S,T,n=12,name='pl',ex=.8,sub=1):
    """a carved form through rings (y, z, half width, height up, height down)"""
    if sub:
        Q=[]
        for a,b in zip(S,S[1:]): Q+=[a,tuple((p+q)/2 for p,q in zip(a,b))]
        S=Q+[S[-1]]
    v=[];f=[]
    for y,z,rx,u,d in S:
        for j in range(n): a=2*math.pi*(j+.5)/n; c,s=math.cos(a),math.sin(a); v.append((rx*math.copysign(abs(c)**ex,c),y,z+(u if s>0 else d)*math.copysign(abs(s)**ex,s)))
    for i in range(len(S)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n))[::-1],tuple((len(S)-1)*n+j for j in range(n))]; o=mesh(name,v,f,g[mt]); o.matrix_world=T; return o
def tuft(g,mt,p,d,nn,L,w,T,h=.28):
    """one gouged lock: keel down the middle, tip turned"""
    p,d,nn=V(p),V(d).normalized(),V(nn).normalized(); s=d.cross(nn).normalized(); nn=s.cross(d); q=lambda a,b,c:p+d*a*L+s*b*w+nn*c*w
    v=[q(0,-.55,0),q(0,.55,0),q(.45,1,.0),q(.45,-1,.0),q(1,.1,-.2),q(0,0,h*2),q(.45,0,h*2.6),q(.3,0,-.5)]
    o=mesh('pl',v,[(0,5,6,3),(5,1,2,6),(3,6,4),(6,2,4),(0,7,5),(5,7,1),(1,7,2),(2,7,4),(4,7,3),(3,7,0)],g[mt]); o.matrix_world=T; return o
def quill(g,mt,p,a,L,w,y,T,seed,mr='goldw',s=1):
    """a carved feather: two vanes with torn edges, a raised rib"""
    random.seed(seed); t=math.radians(a)*s; F=T@M.Translation(V((s*p[0],y,p[1])))@M.Rotation(t,4,'Y'); n1,n2=random.uniform(.45,.60),random.uniform(.62,.76)
    for e in(-1,1):
        k=n1 if e>0 else n2; P=[(0,0,-.022),(e*w*.55,.03*L,0),(e*w*.92,.30*L,.0),(e*w,k*L,.0),(e*w*.62,(k+.02)*L,.0),(e*w*.93,(k+.10)*L,.0),(e*w*.55,.93*L,.0),(0,L,-.01)]
        plate(g,mt,P,dep=.03,bev=.010,T=F)
    hullp(g,[(x*ww,yy,z) for z,ww in((-.02,.016),(L*.92,.005)) for x in(-1,1) for yy in(-.045,.0)],mr,'pl',T=F)
def rope(g,c,rx,ry,r,T,n=26,mt='clay',a0=0,a1=360,dz=0):
    """a lay of cord, twist by twist"""
    for k in range(n):
        a=math.radians(a0+(a1-a0)*k/n); b=math.radians(a0+(a1-a0)*(k+1.35)/n); z=c[2]+dz*math.sin(a)
        tube('pl',[(c[0]+math.cos(a)*(rx+r*.2),c[1]+math.sin(a)*(ry+r*.2),z-r*.75),(c[0]+math.cos((a+b)/2)*(rx+r*.75),c[1]+math.sin((a+b)/2)*(ry+r*.75),z),(c[0]+math.cos(b)*(rx+r*.2),c[1]+math.sin(b)*(ry+r*.2),z+r*.75)],[r*.35,r*.62,r*.35],g[mt],n=8,seg=8).matrix_world=T
def tooth(g,p,d,L,r,T,mt='bone2'): p,d=V(p),V(d).normalized(); b=V((0,-1,0)) if abs(d.y)<.9 else V((0,0,1)); o=tube('pl',[p,p+d*L*.5+b*L*.06,p+d*L-b*L*.04],[r,r*.72,.002],g[mt],n=12,seg=9); o.matrix_world=T; return o
def head(g,T):
    loft(g,'cyanw',[(.55,.25,.52,.52,.6),(.10,.28,.66,.62,.60),(-.20,.27,.57,.50,.42),(-.44,.12,.37,.38,.24),(-.78,.02,.275,.26,.17),(-1.10,-.03,.225,.20,.15),(-1.27,-.05,.15,.13,.11)],T,14)
    loft(g,'cyanw',[(.25,-.42,.40,.22,.22),(-.20,-.58,.33,.10,.17),(-.62,-.76,.235,.06,.13),(-.98,-.93,.175,.05,.11),(-1.13,-.98,.09,.03,.07)],T,12)
    loft(g,'maw' if 'maw' in g else 'obs',[(.2,-.25,.40,.2,.25),(-.30,-.34,.27,.18,.24),(-.62,-.38,.17,.16,.26)],T,10,sub=0)
    loft(g,'crim',[(-.1,-.46,.17,.06,.05),(-.5,-.62,.155,.05,.04),(-.86,-.79,.13,.045,.03),(-1.06,-.83,.07,.03,.02)],T,8)
    hullp(g,[(x,y,z) for x,y,z in((.13,-1.26,.10),(-.13,-1.26,.10),(.17,-1.30,.0),(-.17,-1.30,.0),(.07,-1.37,-.09),(-.07,-1.37,-.09),(.09,-1.36,.06),(-.09,-1.36,.06),(0,-1.2,.13),(.1,-1.1,-.08),(-.1,-1.1,-.08))],'obs','pl',T=T)
    for s in(-1,1):
        tooth(g,(s*.165,-1.13,-.12),(s*.05,-.08,-1),.34,.055,T)
        for k in range(6): y=-.98+k*.115; tooth(g,(s*(.19+.012*k),y,-.13+.002*k),(s*.1,-.05,-1),.115+.03*(k==4),.036,T)
        for k in range(3): tooth(g,(s*(.025+.045*k),-1.235+.02*k,-.125),(0,-.1,-1),.08,.022,T)
        tooth(g,(s*.125,-1.04,-.92),(s*.05,-.15,1),.29,.048,T)
        for k in range(5): y=-.90+k*.12; tooth(g,(s*(.175+.018*k),y,-.86+.055*k),(s*.08,-.1,1),.10,.030,T)
        # eye sunk under a heavy brow
        J=lambda P:[(s*x,y,z) for x,y,z in P]
        hullp(g,J([(.16,-.50,.30),(.50,-.24,.44),(.52,-.22,.20),(.30,-.44,.10),(.3,-.1,.3)]),'obs','pl',T=T)
        hullp(g,J([(.15,-.62,.215),(.30,-.575,.315),(.53,-.36,.415),(.45,-.47,.255),(.30,-.59,.185),(.34,-.3,.28)]),'lume','pl',T=T)
        hullp(g,J([(.325,-.60,.315),(.365,-.58,.325),(.36,-.60,.225),(.325,-.61,.215),(.34,-.5,.27)]),'obs','pl',T=T)
        for k,(m_,P) in enumerate((('tealw',[(.06,-.50,.40),(.12,-.60,.30),(.34,-.52,.42),(.58,-.28,.52),(.62,-.14,.66),(.34,-.40,.60),(.3,-.2,.5)]),('redw',[(.05,-.40,.58),(.10,-.50,.46),(.34,-.42,.62),(.62,-.12,.76),(.34,-.24,.80),(.3,-.1,.6)]))): hullp(g,J(P),m_,'pl',T=T)
        # the bridge of the nose: chevrons; whisker cuts
        for k in range(4): y=-.62-.14*k; z=.29-.055*k; w=.17-.018*k; hullp(g,J([(0,y-.06,z+.005),(0,y+.0,z+.03),(w,y+.05,z-.09),(w,y+.10,z-.075),(0,y-.03,z-.05),(w,y+.08,z-.13)]),'goldw' if k%2 else 'tealw','pl',T=T)
        for k in range(5): a=k*.055; tuft(g,'tealw' if k%2 else 'redw',(s*(.27+.012*k),-.80+k*.10,.02-.02*(k%2)),(s*.35,1,-.10-.12*k),(s,-.2,.3),.26,.05,T)
        # ears
        hullp(g,J([(.16,.0,.80),(.60,.02,.62),(.70,.25,.55),(.30,.35,.78),(.60,.16,1.62),(.36,-.06,1.10),(.68,.08,1.05)]),'redw','pl',T=T)
        plate(g,'tealw',[(s*.34,.90,-.075),(s*.565,1.45,.075),(s*.63,1.02,.035),(s*.55,.78,-.01)],dep=.05,T=T); plate(g,'obs',[(s*.42,.94,-.085),(s*.555,1.27,.02),(s*.585,1.0,.0),(s*.53,.86,-.04)],dep=.04,bev=.008,T=T)
        for k in range(4): tuft(g,'cyanw',(s*(.36+.065*k),-.09+.03*k,.80-.03*k),(s*(.02+.1*k),-.05,1),(0,-1,.2),.26-.03*k,.05,T)
        # ruff: four ranks of locks thrown back round the jaw
        for r_,(y,R,L,w,ms) in enumerate(((.42,.60,.62,.125,('redw','redw','tealw')),(.26,.62,.52,.115,('tealw','tealw','redw')),(.08,.60,.44,.10,('cyanw','tealw','cyanw')),(-.08,.52,.34,.085,('cyanw','cyanw','tealw')))):
            for k in range(8-r_//2):
                a=math.radians(38-(148-8*r_)*k/(7-r_//2)); cx,cz=math.cos(a),math.sin(a); tuft(g,ms[k%3],(s*cx*R,y,.12+cz*R*.98),(s*cx,.45,cz-.42),(s*cx*.5,-1,cz*.4),L*(1+.12*math.sin(k*2.4+r_)),w,T)
        # inlay up the brow
        o=tube('pl',[(s*.05,-.56,.45),(s*.10,-.40,.70),(s*.22,-.22,.83),(s*.20,-.05,.92)],[.014,.026,.022,.006],g['goldw'],n=24,seg=8); o.matrix_world=T
    for k in range(5): tuft(g,('redw','cyanw')[k%2],(0,-.30+.16*k,.70+.05*k),(0,.55,1),(0,-1,.5),.34,.085,T)
def owlf(g,T):
    loft(g,'redw',[(.5,.0,.60,.62,.95),(-.05,.0,.62,.60,.95),(-.22,-.05,.50,.48,.80)],T,12,sub=0)
    for s in(-1,1):
        c=(s*.285,.06)
        for r_,(R0,L,w,y,m_) in enumerate(((.30,.27,.078,-.22,'tealw'),(.185,.23,.068,-.29,'cyanw'))):
            for k in range(11): a=2*math.pi*(k+.5*r_)/11; tuft(g,m_ if k%4 else 'cyanw' if r_==0 else 'tealw',(c[0]+math.cos(a)*R0*.75,y,c[1]+math.sin(a)*R0*.75),(math.cos(a),.18,math.sin(a)),(0,-1,0),L,w,T)
        disc(g,'goldw',c[0],c[1],-.36,.165,16,.1,T); disc(g,'obs',c[0],c[1],-.385,.128,16,.05,T); disc(g,'lume',c[0]-s*.01,c[1]-.005,-.41,.085,12,.04,T)
        hullp(g,[(s*x,y,z) for x,y,z in((.03,-.50,.06),(.05,-.40,.22),(.40,-.40,.27),(.74,-.18,.50),(.78,-.10,.62),(.36,-.32,.40),(.10,-.50,.10),(.3,-.1,.3))],'cyanw','pl',T=T)
        for k in range(5): tuft(g,'redw' if k%2 else 'tealw',(s*(.16+.12*k),-.28+.03*k,.34+.045*k),(s*(.25+.12*k),.1,1),(0,-1,.2),.27+.035*k,.065,T)
        # horns that curl in on themselves, ringed
        P=[(s*(.36+.33*math.cos(t)*(1-.05*i)),-.16-.012*i,.86+.36*math.sin(t)*(1-.04*i)) for i,t in enumerate([math.radians(a) for a in range(-105,125,23)])]; R=[.105,.100,.094,.088,.080,.072,.062,.050,.036,.006]
        S_=spline([V(p) for p in P],40); vr=[lerp1(R,i/39)*(1+.13*(i%3==0)-.05*(i%3==1)) for i in range(40)]; o=tube('pl',S_,vr,g['bone2'],n=80,seg=10); o.matrix_world=T
    loft(g,'goldw',[(-.30,-.03,.12,.12,.12),(-.52,-.06,.095,.10,.12),(-.66,-.18,.060,.09,.12),(-.68,-.36,.022,.08,.07)],T,8,sub=0)
    for r_ in range(4):
        for k in range(7-(r_%2)): x=(k-(6-(r_%2))/2)*.165; tuft(g,('tealw','cyanw','redw','tealw')[(r_+k)%4 if r_%2 else r_],(x,-.30+.35*x*x+.02*r_,-.34-.13*r_),(x*.25,-.06,-1),(x*.4,-1,.1),.27,.085,T)
def wing(g,s,T):
    A=[(.36,.84),(.62,.92),(.88,.95),(1.08,1.11),(1.25,1.38),(1.36,1.66)]; q=spline([V((x,0,z)) for x,z in A],60); at_=lambda t:q[min(59,int(t*59))]
    # arm: a squared timber with an elbow
    for i in range(5):
        a,b=A[i],A[i+1]; r0,r1=.125-.018*i,.120-.022*i; u=V((b[0]-a[0],0,b[1]-a[1])).normalized(); n=V((-u.z,0,u.x)); hullp(g,[tuple(V((s*(p[0]+n.x*r*e+u.x*o_),y,p[1]+n.z*r*e+u.z*o_))) for p,r,o_ in((a,r0,.0),(b,r1,-.012)) for e in(-1,1) for y in(-.17,.10)]+[tuple(V((s*(p[0]+n.x*r*e*.6),-.21,p[1]+n.z*r*e*.6))) for p,r in((a,r0),(b,r1)) for e in(-1,1)],'redw','pl',T=T,seed=i,ch=2)
    for t,w in ((.03,.15),(.30,.145),(.47,.14),(.72,.10)):
        p=at_(t); d=(at_(min(1,t+.05))-at_(max(0,t-.05))).normalized(); n=V((-d.z,0,d.x)); hullp(g,[(s*(p.x+n.x*w*e+d.x*.035*k),y,p.z+n.z*w*e+d.z*.035*k) for e in(-1,1) for k in(-1,1) for y in(-.235,.12)],'iron','pl',T=T); [disc(g,'brass',s*(p.x+n.x*w*e*.62),p.z+n.z*w*e*.62,-.26,.024,8,.05,T,.005) for e in(-1,1)]
    p=at_(.40); disc(g,'brass',s*p.x,p.z,-.25,.085,14,.1,T); disc(g,'obs',s*p.x,p.z,-.27,.045,10,.05,T,.006)
    # flight feathers, seconds, coverts: three ranks laid like shingles
    for k in range(8): t=.06+.92*k/7; p=at_(t); quill(g,'tealw' if k%3 else 'cyanw',(p.x,p.z-.02),178-(108*t**1.5),.64-.10*abs(t-.45)-.22*t**3,.112,.10-.012*k,T,k+50*(s>0),s=s)
    for k in range(7): t=.08+.84*k/6; p=at_(t); quill(g,'cyanw' if k%3 else 'tealw',(p.x,p.z-.01),176-(104*t**1.5),.38-.08*t,.095,-.02-.008*k,T,k+90+50*(s>0),mr='redw',s=s)
    for k in range(9):
        t=.07+.84*k/8; p=at_(t); a=math.radians(174-100*t**1.5); tuft(g,'redw' if k%2 else 'goldw',(s*p.x,-.13,p.z-.03),(s*math.sin(a),0,math.cos(a)),(0,-1,0),.21-.05*t,.066,T)
    # charms swinging from the arm
    for t,L in ((.17,.62),(.56,.60)):
        p=at_(t); x=s*p.x; o=tube('pl',[(x,-.25,p.z-.08),(x+.01,-.27,p.z-.08-L*.5),(x,-.27,p.z-.08-L)],[.010,.010,.010],g['clay'],n=12,seg=6); o.matrix_world=T; z=p.z-.08-L; hullp(g,[(x+dx*.045,-.28+dy*.04,z+.03+dz*.05) for dx,dy,dz in((1,0,0),(-1,0,0),(0,-1,0),(0,1,0),(0,0,1),(0,0,-1))],'crim','pl',T=T); tooth(g,(x,-.27,z),(0,-.05,-1),.20,.040,T)
def go(g):
    mats(g); lowearth(g,-.55); B=Rz(-13); H=Rz(-27)
    loft_=[(-1.3,.50),(-.4,.44),(.3,.40),(1.1,.38)]; o=mesh('pl',[(math.cos(2*math.pi*j/14)*r,math.sin(2*math.pi*j/14)*r+.2,z) for z,r in loft_ for j in range(14)],[(i*14+j,i*14+(j+1)%14,i*14+14+(j+1)%14,i*14+14+j) for i in range(3) for j in range(14)],g['redw']); o.matrix_world=B
    head(g,M.Translation(V((.02,-.12,1.25)))@H@M.Rotation(math.radians(-4),4,'X')@M.Scale(.66,4))
    owlf(g,M.Translation(V((0,-.16,-.36)))@B@M.Scale(.80,4))
    for s in(-1,1): wing(g,s,M.Translation(V((0,.12,-.06)))@Rz(-8)@M.Scale(.93,4))
    rope(g,(0,.12,.66),.43,.44,.052,B); rope(g,(0,.12,.57),.44,.45,.052,B); rope(g,(0,.10,-1.05),.50,.50,.05,B)
    for k in range(9): a=math.radians(-90+(k-4)*17); x,y=.50*math.cos(a),.12+.52*math.sin(a); tooth(g,(x,y,.52),(x*.25,-.25,-1),.24-.022*abs(k-4),.044,B)
    camera((0,-7.8,.9),(0,0,.62),(0,0,1),4.85)
