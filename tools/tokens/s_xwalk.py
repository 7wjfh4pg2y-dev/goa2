from trees import *
KEY=(-4.2,-4.2,6)
def go(g):
    ground(g); B=V((.02,0,.10)); wb=g['wbark']
    for k,(a,rr) in enumerate(((200,.27),(330,.27),(90,.27))):   # the body, wrung like a cloth and leaning into its stride
        pts=[]
        for i in range(9): f=i/8; t=math.radians(a+190*f); q=.21*(1-.35*f); pts.append((math.cos(t)*q-.18+.42*f,math.sin(t)*q,.02+1.10*f))
        tube('trunk',pts,[.22,.25,.21,.18,.16],wb,n=60,seg=22,ridge=(8,.16))
    # legs: hip, high knee, foot, toes gripping
    for hx_,kx,kz,fx,fy,fz,w,up in ((-.30,-.84,.44,-1.08,-.35,-.34,.135,0),(.0,.72,.66,1.10,-.40,.04,.140,1),(-.22,-.42,.14,-.52,-.85,-.44,.115,0),(.10,.36,.20,.50,-.85,-.44,.115,0),(-.05,.10,.02,.30,.55,-.45,.12,0)):
        sg=1 if kx>0 else -1; K=V((kx,fy*.5,kz)); Fo=V((fx,fy,fz)); H=B+V((hx_*.4,0,.16)); tube('leg',[H,B+V((hx_+kx*.35,fy*.25,.24)),K,K.lerp(Fo,.55)+V((.09*sg,0,.02)),Fo],[w*1.3,w*1.15,w*1.0,w*.66,w*.60],wb,n=50,seg=18,ridge=(6,.18))
        if abs(kx)>.6: tube('knee',[K+V((0,0,.02)),K+V((-.05*sg,0,.16)),K+V((-.16*sg,0,.26))],[w*.50,w*.30,.006],wb,n=14,seg=10)
        for q in (-1.0,-.45,.1,.6):
            d=V((sg*.62+q*.42,-.55,0)); z=(-.30,-.55) if up else (-.12,-.30); tube('toe',[Fo+V((0,0,.05)),Fo+d*.24+V((0,0,.03+.03*up)),Fo+d*.46+V((0,0,z[0]*.7)),Fo+d*.54+V((0,0,z[1]*.8))],[w*.58,w*.42,w*.24,.008],wb,n=22,seg=10)
        if up: chunks(g,9,11,lambda i:(fx+random.uniform(-.1,.45),fy-random.uniform(.1,.4),fz-random.uniform(.25,.75)),g['dirt'],(.03,.08))
    for p,r in (([(.18,0,.95),(-.10,-.05,1.22),(-.55,-.05,1.30),(-1.0,0,1.22)],(.16,.11,.05)),([(.24,0,1.0),(.56,-.05,1.24),(1.0,-.05,1.34)],(.15,.11,.05)),([(.22,0,1.0),(.24,-.02,1.45),(.06,0,1.75)],(.15,.12,.06)),([(-.02,-.1,.72),(-.36,-.22,.80),(-.56,-.24,.98),(-.52,-.24,1.10)],(.08,.055,.012))): tube('bough',p,list(r),wb,n=40,seg=16,ridge=(5,.12))
    # the crown streams back behind it
    for i,(c,r,m) in enumerate((((-1.0,.25,1.56),.42,'leafb'),((1.02,.25,1.62),.44,'leafb'),((-.30,.35,1.95),.52,'leafb'),((.50,.3,2.02),.46,'leafb'),((-.86,-.10,1.44),.40,'leafa'),((-.18,-.15,1.66),.44,'leafa'),((.62,-.12,1.66),.44,'leafa'),((1.16,-.10,1.50),.34,'leafa'))): foliage(g,c,r,i+3,m)
    for i,(x,z,l) in enumerate(((-1.12,1.16,.55),(-.94,1.14,.38),(-.72,1.10,.52),(.86,1.28,.50),(1.06,1.26,.52),(1.26,1.28,.36),(-.60,1.16,.30))): tube('vine',[(x,-.30,z),(x-.04,-.32,z-l*.5),(x-.12,-.32,z-l)],[.026,.022,.010],g['vine'],n=16,seg=8); [leafbit(g,(x-.10*k/3,-.36,z-l*k/3.2),.13,i*7+k,'leafc') for k in (1,2,3)]
    for i,(x,y,z,s) in enumerate(((1.5,-.5,.62,.15),(1.6,-.5,.05,.17),(-1.55,-.6,.30,.15),(.30,-.8,-.30,.11))): leafbit(g,(x,y,z),s,i,'leafa' if i%2 else 'leafc')
    chunks(g,5,14,lambda i:((-1 if i%2 else 1)*random.uniform(.7,1.6),random.uniform(-1.0,-.1),random.uniform(-.55,.0)),g['dirt'],(.04,.11))
    camera((0,-7.8,1.7),(.05,0,.66),(0,0,1),4.40)
