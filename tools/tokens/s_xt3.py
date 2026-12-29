"""the spirit totem: lacquer wolf, antlers holding the moon, pieces adrift on light, a fan of painted feathers"""
from carved import *
KEY=(-4.0,-5.2,5.0)
def feather(g,c,a,r0,r1,w,y,cols):
    """eye feather along angle a (degrees from straight up): rings inside one another"""
    t=math.radians(a); T=M.Translation(V((c[0],0,c[1])))@M.Rotation(t,4,'Y')
    def leaf(b,tz,ww,n=9):
        P=[]; 
        for i in range(n+1): q=i/n; P.append((ww*math.sin(math.pi*min(1,.06+q*.94))**.62*(.45+.75*q) if q<1 else 0,b+(tz-b)*q))
        return P+[(-x,z) for x,z in P[-2:0:-1]]
    L=r1-r0
    plate(g,cols[0],[(x,z,y) for x,z in leaf(r0,r1,w)],dep=.03,bev=.010,T=T)
    plate(g,cols[1],[(x,z,y-.035) for x,z in leaf(r0+L*.25,r1-w*.42,w*.68)],dep=.03,bev=.008,T=T)
    e=r1-w*1.25; n=14
    for k,(rr,m_) in enumerate(((.56,cols[2]),(.36,'fd'),(.17 if w>.2 else .24,'lume'))): plate(g,m_,[(rr*w*math.sin(2*math.pi*i/n),e+rr*w*1.25*math.cos(2*math.pi*i/n),y-.07-.03*k) for i in range(n)],dep=.03,bev=.006,T=T)
def go(g):
    mats(g); c=(0,.56)
    F=(('f0','f2','f6'),('f1','f3','f0'),('f2','f4','f0'),('f3','f5','f1'),('f4','f6','f2'),('f5','f3','f0'),('f6','f4','f1'),('f5','f2','f0'))
    for k in range(-7,8):
        if abs(k)<2: continue
        a=k*20.5; r=1.70-.20*abs(math.sin(math.radians(a)))-.0*abs(k); feather(g,c,a,.35,r,.25,.50+.012*abs(k),F[abs(k)])
    for k in range(-6,6):
        if abs(k+.5)<1.6: continue
        a=(k+.5)*21; feather(g,c,a,.25,1.13,.17,.34+.01*abs(k+.5),F[(abs(int(k+.5+(.5 if k>=0 else -.5)))+3)%7])
    wolf(g,at(0,-.25,.98,.60),A='lacw',B='lacb',W='lacw',I='f2',nose='goldw',deep='fd')
    # antlers: gold, sweeping out over the fan, the moon held between them
    for s in(-1,1):
        P=[(s*.15,-.30,1.52),(s*.24,-.42,1.80),(s*.46,-.48,1.93),(s*.76,-.48,1.86),(s*1.02,-.46,1.98)]; tube('an',P,[.062,.060,.055,.044,.008],g['goldw'],n=60,seg=10)
        for b,m_,e,r in (((s*.25,-.42,1.81),(s*.28,-.44,1.98),(s*.31,-.46,2.17),.046),((s*.50,-.48,1.93),(s*.50,-.50,2.05),(s*.62,-.50,2.18),.042),((s*.76,-.48,1.86),(s*.90,-.50,1.80),(s*1.08,-.50,1.74),.036)): tube('an',[b,m_,e],[r,r*.85,.006],g['goldw'],n=24,seg=10)
    arc(g,'lume',0,2.09,-.5,lambda t:(.205-.150*math.sin(math.pi*t)**.8,.205),140,400,40)
    # adrift: gem, owl, drops
    gem(g,'lume',0,.265,-.62,.085,.115)
    for s in(-1,1): gem(g,'goldw',s*.17,.30,-.58,.055,.09); gem(g,'f2',s*.29,.36,-.54,.045,.075)
    owl(g,at(0,-.25,-.36,.50),A='lacw',B='lacc',W='lacw',H='goldw',deep='fd')
    for x,z,w,h,m_ in ((0,-.96,.10,.17,'goldw'),(-.19,-.88,.065,.12,'f2'),(.19,-.88,.065,.12,'f2'),(0,-1.17,.05,.09,'lume')): gem(g,m_,x,z,-.4,w,h)
    camera((0,-7.8,1.0),(0,0,.60),(0,0,1),4.85)
