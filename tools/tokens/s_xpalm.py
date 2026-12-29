from trees import *
KEY=(-4.2,-4.2,6)
def go(g):
    ground(g); P=lambda f:V((-.78+1.0*f**1.6-.16*math.sin(f*math.pi),.05,-.85+2.15*f))   # a trunk that has been swung on
    N=15
    for i in range(N):
        a,b=P(i/N),P((i+1)/N); d=(b-a).normalized(); r=.25-.115*(i/N)**.7; L=(b-a).length; lathe('seg',[(-.03,r*.80),(L*.55,r*.98),(L*.92,r*1.16),(L*1.04,r*1.10),(L*1.0,r*.7)],g['pbark'],14,.5*(i%2),along(a,d))
    c=P(1.0)
    for a in (200,235,265,300,335,20,150): t=math.radians(a); u=V((math.cos(t),math.sin(t)*.6,0)); tube('proot',[P(0)+V((0,0,.10)),P(0)+u*.34+V((0,0,.05)),P(0)+u*.62+V((0,0,-.22))],[.12,.08,.02],g['pbark'],n=20,seg=10)
    for i,(ox,oy,L,h,dr,m) in enumerate(((-1,.35,1.45,1.05,1.35,'leafb'),(1,.35,1.45,1.05,1.35,'leafb'),(-.35,.6,1.30,1.60,1.2,'leafb'),(.45,.6,1.25,1.55,1.2,'leafb'),(-1,-.15,1.60,.62,1.55,'leafa'),(1,-.15,1.55,.60,1.55,'leafa'),(-.62,-.45,1.35,1.05,1.75,'leafa'),(.66,-.45,1.25,1.0,1.75,'leafa'),(.05,-.5,.95,1.45,1.6,'leafa'))): frond(g,c+V((0,0,.04)),(ox,oy,0),L,h,dr,i+1,m)
    # a fat hand of bananas under the crown
    for r_,(n,zz,ln,yy) in enumerate(((7,-.10,.50,-.20),(6,-.30,.46,-.26),(4,-.48,.40,-.28))):
        for k in range(n):
            a=(k/(n-1)-.5)*2.3; s=math.sin(a); b=c+V((.16+s*.12,yy,zz)); o=tube('ban',[b,b+V((s*.17,-.10,-ln*.36)),b+V((s*.24,-.13,-ln*.72)),b+V((s*.20,-.16,-ln))],[.045,.088,.085,.026],g['banana'],n=20,seg=8); ball('tip',b+V((s*.20,-.16,-ln)),(.030,.030,.030),g['shadow'])
    tube('stalk',[c+V((.02,-.1,.0)),c+V((.16,-.18,.02)),c+V((.17,-.2,-.60))],[.07,.07,.03],g['bananb'],n=24,seg=10)
    for i,(x,y,z,s) in enumerate(((-1.35,-.6,.10,.18),(1.45,-.6,.30,.18),(.95,-.7,-.1,.14),(-1.0,-.7,-.25,.13))): leafbit(g,(x,y,z),s,i,'leafa' if i%2 else 'leafc')
    tuft(g,(.55,-.85,-.55),7,.5); tuft(g,(-1.2,-.7,-.6),6,.45)
    camera((0,-7.8,2.2),(.06,0,.62),(0,0,1),4.62)
