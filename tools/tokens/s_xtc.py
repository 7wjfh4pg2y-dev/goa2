"""Barrier 3: the junkyard wall, and the one who always waits on it"""
from scrap import *
KEY=(-4.2,-5.0,4.6)
def vulture(g,x,z,k=1):
    q=lambda P:[(x+a*k,z+b*k) for a,b in P]
    for i,P in enumerate(([(-.10,.02),(-.34,.10),(-.46,.52),(-.30,.86),(-.02,.92),(.16,.62),(.12,.16)],)): poly(g,'feath',q(P),-.10,.24)
    for r_ in range(3):
        for i in range(4): x_=-.40+.13*i+.03*r_; z_=.70-.20*r_-.03*i; poly(g,'hide' if (i+r_)%2 else 'feath',q([(x_-.07,z_),(x_-.05,z_-.24),(x_+.02,z_-.32),(x_+.09,z_-.22),(x_+.08,z_)]),-.18-.015*(3-r_)-.01*i,.04,.010)
    for i in range(4): x_=-.40+.10*i; poly(g,'feath',q([(x_-.05,.20),(x_-.09+.02*i,-.30+.05*i),(x_+.0,-.36+.05*i),(x_+.07,.18)]),-.13-.01*i,.05,.010)
    for i in range(6): t=math.radians(200-26*i); poly(g,'bone2',q([(-.02+.10*math.cos(t),.86+.07*math.sin(t)),(-.02+.25*math.cos(t-.22),.86+.15*math.sin(t-.22)),(-.02+.25*math.cos(t+.22),.86+.15*math.sin(t+.22))]),-.22,.06,.006)
    tube('pl',[(x+.02*k,-.24,z+.88*k),(x+.22*k,-.26,z+1.04*k),(x+.30*k,-.26,z+.92*k)],[.075*k,.062*k,.075*k],g['skinp'],n=16,seg=10)
    poly(g,'skinp',q([(.20,.98),(.24,.80),(.40,.76),(.50,.84),(.44,.98),(.32,1.04)]),-.33,.12); poly(g,'obs',q([(.44,.94),(.50,.84),(.40,.77),(.52,.72),(.60,.58),(.66,.74),(.60,.90)]),-.36,.08); rivet(g,x+.365*k,z+.91*k,-.34,.040*k,'goldw'); rivet(g,x+.372*k,z+.908*k,-.38,.016*k,'obs')
    for dx in(-.10,.06): beam(g,'goldw',(x+dx*k,z+.10*k),(x+(dx+.02)*k,z-.14*k),.030,-.20,.05,2,.0)
def go(g):
    yard(g); floor_(g,-1.30)
    for i,(a,b,w,m_,y) in enumerate((((-1.42,-1.3),(-1.30,1.02),.20,'redw',.20),((-.98,-1.3),(-1.02,1.32),.21,'oakw',.24),((1.05,-1.3),(1.00,1.20),.20,'redw',.22),((1.46,-1.3),(1.42,.86),.20,'oakw',.20),((.58,-1.3),(.62,1.42),.22,'oakw',.26),((-.52,-1.3),(-.50,1.10),.23,'redw',.26))): beam(g,m_,a,b,w,y,.14,i+3,.09)
    beam(g,'redw',(-1.95,-.55),(1.95,-.30),.13,.10,.12,21); beam(g,'oakw',(-1.95,.62),(1.95,.46),.14,.08,.12,22)
    # a cartwheel, a door plate, a dented shield, a saw blade: whatever was lying about
    c=(-1.10,-.34); R=.58
    for k in range(10): t0,t1=[2*math.pi*(k+d)/10 for d in(.03,.97)]; poly(g,'oakw' if k%2 else 'redw',[(c[0]+math.cos(t)*q,c[1]+math.sin(t)*q) for t,q in((t0,R),(t0,R-.13),(t1,R-.13),(t1,R))],-.10,.10,.010)
    for k in range(8): t=2*math.pi*k/8; beam(g,'redw',(c[0]+math.cos(t)*.08,c[1]+math.sin(t)*.08),(c[0]+math.cos(t)*(R-.10),c[1]+math.sin(t)*(R-.10)),.035,-.06,.06,k,.0)
    rivet(g,*c,-.12,.13,'platd',10); rivet(g,*c,-.18,.06,'brass')
    beam(g,'oakw',(-.86,-.78),(.80,1.30),.13,-.06,.10,31,.05); beam(g,'redw',(.86,-.80),(-.74,1.34),.13,-.12,.10,32,.05)
    c0=(.02,.34)
    for k in range(9): x0=-.72+.16*k; hh=math.sqrt(max(.01,.73**2-(abs(x0+.08)-.0)**2)); poly(g,'oakw' if k%2 else 'redw',[(c0[0]+x0+.008,c0[1]-hh),(c0[0]+x0+.008,c0[1]+hh),(c0[0]+x0+.152,c0[1]+hh),(c0[0]+x0+.152,c0[1]-hh)],-.20,.10,.010)
    m=28
    for k in range(m): t0,t1=[2*math.pi*(k+d)/m for d in(0,1.02)]; poly(g,'plat' if k%7 else 'platd',[(c0[0]+math.cos(t)*q,c0[1]+math.sin(t)*q) for t,q in((t0,.80),(t0,.65),(t1,.65),(t1,.80))],-.24,.12,.004)
    for k in range(8): t=2*math.pi*(k+.5)/8; rivet(g,c0[0]+math.cos(t)*.725,c0[1]+math.sin(t)*.725,-.26,.045,'brass')
    beam(g,'rustm',(c0[0]-.70,c0[1]+.02),(c0[0]+.70,c0[1]-.02),.075,-.25,.06,9,.012); rivet(g,*c0,-.27,.24,'platd',12); rivet(g,*c0,-.35,.16,'plat',12); rivet(g,*c0,-.42,.06,'brass')
    n=22; c2=(1.20,-.36); P=[]
    for k in range(n): t=2*math.pi*k/n; P+=[(c2[0]+.42*math.cos(t),c2[1]+.42*math.sin(t)),(c2[0]+.56*math.cos(t+.05),c2[1]+.56*math.sin(t+.05))]
    hull_=[(c2[0]+.44*math.cos(2*math.pi*i/20),c2[1]+.44*math.sin(2*math.pi*i/20)) for i in range(20)]; poly(g,'plat',hull_,-.14,.05,.008)
    for k in range(n): t=2*math.pi*k/n; poly(g,'plat',[(c2[0]+q*math.cos(t+d),c2[1]+q*math.sin(t+d)) for q,d in((.42,-.12),(.57,.06),(.42,.13))],-.13,.04,.004)
    rivet(g,*c2,-.15,.13,'rustm',10); rivet(g,*c2,-.21,.05,'platd'); arrow(g,.40,.62,36,.86,-.24); arrow(g,-.34,.02,-40,.70,-.24,'goldw')
    # spikes pushed out through the foot, wire across
    for i,(x,x2) in enumerate(((-1.35,-1.62),(-.70,-.86),(-.12,-.16),(.55,.64),(1.10,1.34))): u=V((x2-x,0,.95)).normalized(); n_=V((-u.z,0,u.x)); w=.095; b=(x2,-.30-.10*(i%2)); poly(g,'oakw' if i%2 else 'redw',[(x-n_.x*w,-1.5),(b[0]-n_.x*w-u.x*.2,b[1]-.2),b,(b[0]+n_.x*w-u.x*.2,b[1]-.2),(x+n_.x*w,-1.5)],-.46,.12)
    wire(g,[(-1.9,-.62),(-1.4,-.50),(-1.0,-.78),(-.5,-.58),(0,-.82),(.5,-.60),(1.0,-.78),(1.5,-.52),(1.9,-.66)],4,y=-.70); wire(g,[(-1.9,1.02),(-1.3,1.16),(-.9,1.02),(-.55,1.24)],6,y=-.02); wire(g,[(.55,1.28),(.9,1.42),(1.3,1.10),(1.9,1.2)],7,y=-.02)
    beam(g,'redw',(-.75,-1.02),(1.0,-.86),.22,.05,.10,44,.05); beam(g,'oakw',(.22,-1.6),(.20,-.4),.18,.14,.10,45)
    vulture(g,-.06,1.30,.86)
    camera((0,-7.8,.9),(0,0,.50),(0,0,1),4.85)
