from wood import *
KEY=(-4.2,-4.2,6)
def go(g):   # the sprout of light, and its roots seen through the earth
    blob('dirt',[((x,.35,-.64+.07*math.sin(x*3.1+1)),(.42,.9,.28)) for x in (-1.9,-1.4,-.9,-.4,.1,.6,1.1,1.6,2.0)],g['dirt'],vox=.04,smooth=3)
    random.seed(9); E=[]   # the cut face: lumps of dark soil, not a flat board
    for k in range(150): E.append(((random.uniform(-2.2,2.2),-.30+random.uniform(-.04,.06),random.uniform(-2.3,-.66)),(random.uniform(.14,.34),random.uniform(.10,.20),random.uniform(.10,.22)),(0,random.uniform(-20,20),0)))
    blob('soil',E,g['earth'],vox=.035,smooth=2); grass(g,90,4,x=(-1.7,1.7),y=(-.55,-.2),z=lambda x,y:-.46+.07*math.sin(x*3.1+1),h=(.12,.30),lean=.12,w0=.034)
    J=[(0,-.55,-.62),(.05,-.55,-.18),(-.10,-.55,.22),(.10,-.55,.62),(-.02,-.55,.98),(.12,-.55,1.32),(.06,-.55,1.72)]; L=[(J,[.135,.10,.080,.066,.052,.036,.006])]
    for a,pts,r in ((2,[(-.10,-.55,.22),(-.34,-.55,.40),(-.42,-.55,.66),(-.70,-.55,.84),(-.76,-.55,1.10)],.075),(3,[(.10,-.55,.62),(.36,-.55,.74),(.46,-.55,1.0),(.74,-.55,1.10),(.80,-.55,1.36)],.070),(4,[(-.02,-.55,.98),(-.22,-.55,1.14),(-.24,-.55,1.42),(-.40,-.55,1.60)],.052),(5,[(.0,-.55,.10),(.30,-.55,.26),(.44,-.55,.48),(.82,-.55,.62)],.060),(6,[(.02,-.55,-.10),(-.26,-.55,.06),(-.46,-.55,.12),(-.72,-.55,.34)],.055)): r*=.80; L+=fork([V(p) for p in pts],[r,r*.8,r*.6,r*.4,.006],a*11,3,.9,.46,.62,1,(0,0,.30),.13)
    for a,(x,z,r) in enumerate(((-1.35,-.95,.085),(-.95,-1.35,.085),(-.42,-1.55,.080),(.15,-1.7,.085),(.62,-1.5,.080),(1.05,-1.25,.085),(1.45,-.88,.080))): L+=fork(kink((0,-.56,-.58),(x,-.56,z),6,.055,a+30),[r*.95,r*.66,r*.48,r*.32,.006],a+50,3,.85,.42,.6,1,(0,0,-.12),.13,.25)
    wood(g,L,'lumen',vox=.011,ridges=5,deep=.30)
    TIP=[(l[0][-1],(V(l[0][-1])-V(l[0][-2])).normalized()) for l in L if V(l[0][-1]).z>-.2]; MID=[(V(l[0][2]),(V(l[0][3])-V(l[0][2])).normalized()) for l in L if V(l[0][-1]).z>.1]; random.seed(5)
    for k,(p,d) in enumerate(TIP+MID):   # young leaves at every twig, lit from within
        for q in ((-55,0,55) if k<len(TIP) else (70,)):
            t=math.atan2(d.z,d.x)+math.radians(q+random.uniform(-15,15)); s_=random.uniform(.22,.32)*(1 if k<len(TIP) else .85); blade(g,V(p)+V((0,-.06-.01*k%3,0)),(math.cos(t),-.12,math.sin(t)),s_,s_*.27,.12,'leafc' if (k+q)%2 else 'leafa')
    random.seed(4)
    for k in range(16): shard(g,(random.uniform(-1.6,1.6),-.50,random.uniform(-1.7,-.72)),(random.uniform(-1,1),-.3,random.uniform(-.4,.4)),random.uniform(.10,.26),random.uniform(.05,.10),k+5,'slateb',5,.85,.4,.2)
    camera((0,-7.8,.6),(0,0,.22),(0,0,1),4.35)
