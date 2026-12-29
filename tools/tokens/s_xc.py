from wood import *
KEY=(-3.8,-5.2,4.6)
def go(g):   # an old banyan walking off into the sunset
    ground(g); L=[]
    for k,a in enumerate((190,250,310,20,80,135)):   # the trunk, plaited and leaning into the walk
        L.append(([(math.cos(math.radians(a+110*f))*(.21-.07*f)+.02+.08*math.sin(f*3)-.02*f,math.sin(math.radians(a+110*f))*(.20-.06*f),  .46+.90*f) for f in [i/6 for i in range(7)]],[.15,.145,.125,.115,.12]))
    H=V((.02,0,.56))   # hip
    lead=[H,(.42,-.16,.58),(.80,-.30,.34),(.86,-.36,-.06),(.98,-.46,-.32)]; back=[H,(-.38,-.12,.46),(-.62,-.24,.12),(-1.00,-.32,-.10),(-1.16,-.42,-.40)]
    for P,R,sd in ((lead,[.21,.20,.165,.13,.11],3),(back,[.21,.20,.165,.125,.10],8)):
        for j in range(3): o=V((.075*math.cos(j*2.1+sd),.075*math.sin(j*2.1+sd),.05*math.cos(j*2.1))); L.append(([V(p)+o*(1-.3*i/4) for i,p in enumerate(P)],[r*.78 for r in R]))
        F=V(P[-1])
        for q in range(5): u=V(((.60,.46,.16,-.20,-.44)[q]*(1 if sd==3 else .8)-(0 if sd==3 else .25),(-.10,-.42,-.55,-.45,-.15)[q],0)); L.append(([F+V((-.02,0,.10)),F+u*.32+V((0,0,.10)),F+u*.66+V((0,0,.04)),F+u*.95+V((0,0,-.10)),F+u*1.10+V((0,0,-.34))],[.10,.085,.065,.045,.010]))
    for k,(x,z0,z1) in enumerate(((-.72,1.46,.96),(-.56,1.42,1.12),(.62,1.46,1.02),(.80,1.48,.86),(1.0,1.50,1.12))): L.append((kink((x,-.12,z0),(x-.10,-.18,z1),5,.05,k+31),[.040,.034,.026,.008]))
    for k,(e,r) in enumerate((((-1.15,.0,1.34),.13),((-.55,-.1,1.72),.11),((.30,.05,1.95),.12),((.98,-.05,1.70),.12),((1.38,0,1.34),.10))): L+=fork(kink((.06+e[0]*.10,0,1.24),e,4,.09,k+80),[r,r*.85,r*.6,r*.3],k+90,3,.7,.5,.6,1,(0,0,.2),.10)
    wood(g,L,'wbark',vox=.015,ridges=10,deep=.42,twist=1.4,lum=1.3)
    leaves(g,[((-1.18,.35,1.72),.38),((-.58,.40,2.06),.44),((.20,.45,2.24),.46),((.92,.40,2.08),.42),((1.36,.35,1.74),.34)],3,'leafb',wind=(-.35,0,0),ll=.20,den=170); leaves(g,[((-1.24,-.10,1.46),.29),((-.80,-.15,1.74),.35),((-.18,-.10,1.98),.37),((.50,-.10,2.0),.37),((1.06,-.12,1.80),.34),((1.40,-.10,1.52),.27)],7,'leafa',wind=(-.35,0,0),ll=.20,den=190)
    random.seed(8)
    for i in range(12): leafbit(g,(random.uniform(-1.8,-.2),-.7,random.uniform(-.1,1.1)),.12,i,'leafa')
    chunks(g,5,14,lambda i:((-1 if i%2 else 1)*random.uniform(.5,1.7),random.uniform(-1.1,-.4),random.uniform(-.6,-.2)),g['dirt'],(.04,.10))
    random.seed(12)
    for i in range(12): shard(g,(random.uniform(-1.5,1.5),random.uniform(-1.0,-.5),random.uniform(-.62,-.2)),(random.uniform(-1,1),-.3,random.uniform(-1,1)),random.uniform(.08,.18),random.uniform(.03,.06),i+90,'dirt',5,.85,.4,.2)
    camera((0,-7.8,1.6),(-.02,0,.72),(0,0,1),4.45)
