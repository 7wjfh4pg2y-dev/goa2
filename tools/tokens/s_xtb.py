"""Barrier 2: the pop-up bastion. A strongbox kicked open, three armoured leaves slammed up on springs and rams"""
from scrap import *
KEY=(-4.2,-5.0,4.6)
def leaf(g,cx,cz,a,w,h,y,big=0):
    t=math.radians(a); R_=lambda P:[(cx+x*math.cos(t)+z*math.sin(t),cz-x*math.sin(t)+z*math.cos(t)) for x,z in P]
    H=lambda q,z0,z1,k: R_([(-w*q*.62,z0),(-w*q*.86,z0+.40*h),(-w*q*1.12,z1-k*1.25),(-w*q*.98,z1-k*.95),(0,z1),(w*q*.98,z1-k*.95),(w*q*1.12,z1-k*1.25),(w*q*.86,z0+.40*h),(w*q*.62,z0)])
    k_=.62*w/.62
    poly(g,'rustm',H(1,0,h,k_),y,.2); poly(g,'lume',H(.84,.08,h-.12,k_*.86),y-.03,.06,.008); poly(g,'platd',H(.77,.12,h-.18,k_*.80),y-.07,.08); poly(g,'plat',H(.55,.24,h-.38,k_*.60),y-.12,.08,.022)
    for x,z in((-.86,.50*h),(.86,.50*h),(-1.0,.70*h),(1.0,.70*h),(-.50,h-.36*w/.62),(.50,h-.36*w/.62),(0,h-.09)): X,Z=R_([(x*w,z)])[0]; rivet(g,X,Z,y-.03,.046,'brass')
    for z in(.40,.62): beam(g,'platd',*R_([(-w*.52,z*h),(w*.52,z*h)]),.030,y-.15,.05,3,.004,.006)
def go(g):
    yard(g); floor_(g,-1.34)
    leaf(g,-.40,-.60,-64,.42,1.72,.34); leaf(g,.40,-.60,64,.42,1.72,.34); leaf(g,-.40,-.52,-32,.50,2.15,.20); leaf(g,.40,-.52,32,.50,2.15,.20); 
    for s in(-1,1):
        coil_(g,(s*.50,-.50),(s*1.06,.62),.12,-.06,7); tube('pl',[(s*.62,.0,-.60),(s*1.10,.0,-.34)],[.085,.085],g['platd'],n=3,seg=10); tube('pl',[(s*1.05,.0,-.37),(s*1.52,.0,-.12)],[.048,.048],g['plat'],n=3,seg=10)
        rivet(g,s*1.54,-.11,-.04,.09,'brass',10); rivet(g,s*1.08,.66,-.10,.09,'brass',10)
    leaf(g,0,-.55,0,.66,2.66,-.02)
    # the maker's mark: a cog
    n=10; P=[]; 
    for k in range(n*4): t=2*math.pi*(k+.5)/(n*4); q=.27 if k%4<2 else .20; P.append((q*math.cos(t),.80+q*math.sin(t)))
    for k in range(n): t=2*math.pi*k/n; poly(g,'brass',[(.0+math.cos(t+d)*q,.98+math.sin(t+d)*q) for d,q in((-.17,.17),(-.12,.29),(.12,.29),(.17,.17))],-.19,.07,.008)
    rivet(g,0,.98,-.185,.22,'brass',16); rivet(g,0,.98,-.24,.10,'lume',12)
    # the box it came out of
    poly(g,'rustm',[(-.95,-1.12),(-.86,-.42),(.86,-.42),(.95,-1.12)],-.36,.4); poly(g,'platd',[(-.80,-1.02),(-.74,-.54),(.74,-.54),(.80,-1.02)],-.42,.08)
    for k in range(5): x=-.60+.30*k; poly(g,'goldw' if k%2==0 else 'obs',[(x-.15,-.98),(x-.06,-.60),(x+.12,-.60),(x+.03,-.98)],-.46,.04,.006)
    for x,z in((-.86,-.50),(.86,-.50),(-.92,-1.04),(.92,-1.04)): rivet(g,x,z,-.38,.05,'brass')
    for s in(-1,1): poly(g,'platd',[(s*.92,-.62),(s*1.36,-.92),(s*1.52,-1.38),(s*1.22,-1.10),(s*.94,-.98)],-.40,.12); rivet(g,s*1.05,-.84,-.44,.055,'brass')
    # earth it threw up
    for k,(x,z,w) in enumerate(((-1.5,.85,.09),(-1.30,1.30,.06),(1.46,.95,.08),(1.62,.55,.055),(1.18,1.62,.05),(-1.05,1.72,.045),(-1.7,.35,.06))): boulder(g,(x,-.3,z),(w,w*.8,w*.8),91+k,'dirt',(k*47,k*31,k*83),8,(.65,1),5)
    camera((0,-7.8,.9),(0,0,.46),(0,0,1),4.75)
