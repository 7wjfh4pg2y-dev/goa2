from wood import *
KEY=(-4.2,-4.0,6)
def go(g):   # a tall palm taking the wind
    hill=lambda x,y:-.66+.16*math.cos(x*1.2-.3)-.10*max(0,-y)
    blob('turf',[((x,.1,-1.12+.16*math.cos(x*1.2-.3)),(.55,1.3,.50)) for x in (-1.8,-1.2,-.6,0,.6,1.2,1.8)],g['turf'],vox=.05,smooth=4); grass(g,120,3,y=(-1.1,.3),z=hill,h=(.20,.42),lean=.55,w0=.040); grass(g,34,5,y=(-1.25,-.7),z=hill,h=(.34,.60),lean=.6,mt='bladel',w0=.050)
    P=[(-.98,.05,-.85),(-.94,.05,-.30),(-.70,.05,.32),(-.32,.05,.86),(.06,.05,1.32)]; S=spline([V(p) for p in P],60)
    # rings: each old leaf base flares out over the one below, chipped and uneven
    vs=[];SG=28;N=17; SS=spline([V(p) for p in P],N*4); random.seed(3); tilt=[random.uniform(-.5,.5) for _ in range(N+1)]
    for i in range(N*4+1):
        p=SS[i]; t=(SS[min(i+1,N*4)]-SS[max(i-1,0)]).normalized(); n=V((0,1,0)); n=(n-t*n.dot(t)).normalized(); b=t.cross(n); f=i/(N*4); r=(.20-.090*f**.6)*(1+max(0,.10-f)*5); k,q=divmod(i,4); pr=(.84,.98,1.14,1.24)[q]
        for j in range(SG): a=2*math.pi*j/SG; chip=.07*NZ.noise(V((math.cos(a)*2.2,math.sin(a)*2.2,k*3.7)))*q; vs.append(p+(n*math.cos(a)+b*math.sin(a))*r*(pr+chip)+t*(.022*q*math.cos(a+tilt[k]*6)*tilt[k]))
    mesh('trunk',vs,[(i*SG+j,i*SG+(j+1)%SG,(i+1)*SG+(j+1)%SG,(i+1)*SG+j) for i in range(N*4) for j in range(SG)],g['pbark'],False)
    c=S[-1]; random.seed(2)
    F=((-.8,.5,1.15,.80,.60,'leafb'),(1,.6,1.45,.70,.95,'leafb'),(.25,.7,1.0,1.10,.45,'leafb'),(-.3,.6,.95,1.10,.45,'leafb'),(-1,.0,1.30,.20,1.05,'leafa'),(-.75,.1,1.20,.66,.62,'leafa'),(.35,.0,1.20,1.02,.62,'leafa'),(1,-.05,1.60,.62,1.05,'leafa'),(1,-.25,1.55,.18,1.30,'leafa'),(-.65,-.5,.95,.0,1.20,'leafa'),(.70,-.55,1.15,-.10,1.30,'leafa'))
    for i,(ox,oy,L,h,dr,m) in enumerate(F): plume(g,c+V((0,0,.02)),(ox,oy,0),L,h,dr,i+1,m,wind=.30)
    for x,y,z in ((-.10,-.14,-.10),(.10,-.16,-.13),(.0,-.20,-.22),(.17,-.06,-.06)): ball('nut',c+V((x,y,z)),(.115,.115,.125),g['nut'])
    for i in range(9): leafbit(g,(random.uniform(-1.5,1.6),-.6,random.uniform(-.1,1.5)),.13,i,'leafa')
    camera((0,-7.8,1.5),(.06,0,.60),(0,0,1),4.50)
