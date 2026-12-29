from six import *
KEY=(-4.2,-4.0,6)
def go(g):   # the blood oak
    ground(g); L=bundle(kink((-.12,0,-.75),(.06,0,.85),5,.05,4),[.40,.30,.26,.23,.21,.19],5,.52,3,220); roots(L,(-.1,0,0),((-172,1.45,.22),(-145,1.4,.26),(-112,1.25,.22),(-75,1.3,.24),(-42,1.4,.28),(-12,1.5,.22)),.16,5,-.50,3)
    for k,(e,r) in enumerate((((-1.35,-.05,1.02),.12),((-1.10,.05,1.66),.13),((-.34,0,2.05),.13),((.46,.05,2.0),.13),((1.18,-.05,1.60),.13),((1.40,.05,.92),.11))): L+=fork(kink((.04+e[0]*.08,0,.70+.05*k%3),e,5,.075,k+50),[r,r*.85,r*.62,r*.42,r*.25,.01],k+70,4,.95,.42,.55,2,(0,0,.10),.14,.30)
    wood(g,L,'barkk',vox=.015,ridges=7,deep=.40,twist=1.7,lum=.8)
    for i,(x,y,z,r,m) in enumerate(((-1.22,.2,1.25,.34,'crimb'),(-.78,.25,1.80,.38,'crimb'),(.02,.3,2.10,.38,'crimb'),(.82,.25,1.86,.38,'crimb'),(1.28,.2,1.28,.34,'crimb'),(-1.30,-.15,.98,.26,'crim'),(-1.02,-.15,1.58,.32,'crim'),(-.36,-.15,1.92,.32,'crim'),(.44,-.15,1.92,.32,'crim'),(1.08,-.15,1.60,.32,'crim'),(1.36,-.15,1.0,.25,'crim'))): leaves(g,[((x,y,z),r)],i+2,m,ll=.25,den=250,droop=.45,core=.60)
    random.seed(11)
    for i in range(11):   # leaves coming down, curled and turning
        x=random.choice((-1,1))*random.uniform(.42,1.6); a=random.uniform(0,6.28); L_=random.uniform(.17,.23); blade(g,(x,-1.0,random.uniform(-.25,1.05)),(math.cos(a),-.3,math.sin(a)),L_,L_*.24,random.uniform(-.4,.6),'crim' if i%3 else 'crimb',nrm=(random.uniform(-.6,.6),-1,random.uniform(-.2,.8)),pt=1.7)
    for i in range(16):   # and lying where they fell
        x=random.uniform(-1.3,1.3); y=random.uniform(-1.75,-.95); a=random.uniform(0,6.28); L_=random.uniform(.17,.23); blade(g,(x,y,-.43-.16*max(0,-y-1.0)),(math.cos(a),math.sin(a)*.5,.15),L_,L_*.27,.10,'crim' if i%2 else 'crimb',nrm=(0,-.7,1),pt=1.7)
    camera((0,-7.8,1.5),(0,0,.68),(0,0,1),4.35)
