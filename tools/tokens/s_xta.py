"""Barrier 1: the card's own post, steel-faced, shot at and still standing"""
from scrap import *
KEY=(-4.2,-5.0,4.6)
def go(g):
    yard(g); floor_(g,-1.30)
    # rails right across, then the flanking posts
    for z,s,t in ((.62,1,.10),(-.28,2,-.06)): beam(g,'redw',(-2.1,z-t),(2.1,z+t),.20,.30,.16,s); 
    for cx,l in ((-1.18,-.05),(1.20,.04)):
        poly(g,'oakw',house(cx,-1.3,1.18+l,.37,.36),.16,.2); poly(g,'plat',house(cx,-.85,.94+l,.235,.25),.08,.08); [rivet(g,cx+dx,z,.07,.042,'platd') for dx,z in((0,.58),(0,.10),(0,-.42))]
    # the great post
    poly(g,'redw',house(.0,-1.5,2.12,.66,.60),.02,.3); poly(g,'oakw',house(.0,-1.5,2.02,.56,.53),-.06,.12)
    poly(g,'platd',house(.0,-.86,1.74,.455,.46),-.12,.08); poly(g,'plat',house(.0,-.78,1.63,.385,.40),-.17,.08,.022)
    for z in(1.16,-.52): beam(g,'rustm',(-.72,z),(.72,z),.105,-.23,.10,int(z*10),.012); [rivet(g,x,z,-.25,.052,'brass') for x in(-.60,-.30,.30,.60)]
    for x,z in((-.26,.86),(.26,.86),(-.26,-.22),(.26,-.22),(0,1.42)): rivet(g,x,z,-.20,.05,'platd')
    # what it has stopped
    dent(g,-.20,.10,-.195,.085,5); dent(g,.10,-.05,-.195,.06,6)
    axe(g,.46,.66,22,1.0,-.24); arrow(g,-.22,-.10,-44,.92,-.18,'goldw'); arrow(g,-1.16,.60,-24,.72,.05); arrow(g,1.22,.42,30,.66,.07)
    # stakes driven in at the foot, wire strung over them
    for i,(a,b) in enumerate((((-1.62,-1.45),(-.62,.16)),((-.52,-1.5),(-1.36,.02)),((1.62,-1.45),(.60,.10)),((.52,-1.5),(1.40,.06)))):
        u=V((b[0]-a[0],0,b[1]-a[1])).normalized(); n=V((-u.z,0,u.x)); w=.135; poly(g,'oakw' if i%2 else 'redw',[(a[0]-n.x*w,a[1]-n.z*w),(b[0]-n.x*w-u.x*.22,b[1]-n.z*w-u.z*.22),b,(b[0]+n.x*w-u.x*.22,b[1]+n.z*w-u.z*.22),(a[0]+n.x*w,a[1]+n.z*w)],-.42-.08*(i%2),.12)
    wire(g,[(-1.9,-.55),(-1.35,-.36),(-1.0,-.66),(-.62,-.44),(-.2,-.72),(.25,-.62),(.62,-.40),(1.0,-.64),(1.4,-.34),(1.9,-.5)],4,y=-.66)
    wire(g,[(-1.9,-.72),(-1.2,-.88),(-.8,-.62),(-.3,-.90),(.3,-.86),(.85,-.66),(1.25,-.86),(1.9,-.7)],9,y=-.70)
    camera((0,-7.8,.9),(0,0,.36),(0,0,1),4.75)
