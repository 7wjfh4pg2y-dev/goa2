from six import *
KEY=(-4.2,-4.0,6)
def go(g):   # weeping blossom
    blob('turf',[((x,.1,-1.08+.12*math.cos(x*1.4)),(.55,1.3,.46)) for x in (-1.8,-1.2,-.6,0,.6,1.2,1.8)],g['turf'],vox=.05,smooth=4); grass(g,90,3,z=lambda x,y:-.66+.12*math.cos(x*1.4),h=(.14,.28),lean=.2,w0=.036)
    L=bundle([(-.16,0,-.75),(-.02,0,-.1),(-.12,0,.55),(.10,0,1.15)],[.36,.25,.21,.18],5,.55,3,160); roots(L,(-.14,0,0),((-165,1.0,.12),(-120,.85,.12),(-70,.9,.14),(-25,1.05,.12)),.15,5,-.55,1)
    B=[[(.06,0,.95),(-.35,-.05,1.45),(-.85,-.05,1.60),(-1.20,-.05,1.36)],[(.10,0,1.05),(.52,-.05,1.55),(.95,-.05,1.62),(1.26,-.05,1.34)],[(.10,0,1.1),(.02,0,1.62),(-.22,0,1.92)],[(.10,0,1.1),(.28,.05,1.70),(.50,.05,1.86)],[(-.08,-.1,.65),(-.46,-.25,1.0),(-.62,-.28,1.05)]]
    for k,b in enumerate(B): L+=fork([V(p) for p in b],[.12,.09,.06,.03],k+9,2,.6,.4,.6,1,(0,0,.2),.08)
    wood(g,L,'barkk',vox=.016,ridges=8,deep=.40,twist=2.0)
    leaves(g,[((-.95,.25,1.55),.42),((-.35,.3,1.90),.48),((.35,.3,1.95),.48),((1.0,.25,1.60),.42)],3,'pinkb',ll=.19,den=190,droop=.4)
    random.seed(4)
    for layer,(y,mt,n) in enumerate(((.25,'pinkb',12),(-.30,'pink',13))):   # strands: a string of small blossoms each
        v=[];f=[]
        for i in range(n):
            x=-1.62+3.24*(i+.5)/n+random.uniform(-.05,.05); top=2.02-.42*x*x*.62-(.10 if layer else 0); ln=random.uniform(.75,1.45)*(1.1 if abs(x)>.6 else (.62 if layer else .8)); N=int(ln/.062)
            for j in range(N):
                t=j/N; c=V((x+(.10*x)*t+.04*math.sin(t*5+i),y-.12*t,top-ln*t)); w=.165*(1-.5*t)
                for q in range(3): a=random.uniform(0,6.28); d=V((math.cos(a),-.25,math.sin(a)-.35)).normalized(); s=d.cross(V((0,-1,0))); s=s.normalized(); L_=w*random.uniform(.9,1.3); k=len(v); v+=[c,c+d*L_*.55+s*L_*.36,c+d*L_*.5+V((0,-.02,0)),c+d*L_*.55-s*L_*.36,c+d*L_]; f+=[(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+2),(k+2,k+4,k+3)]
        mesh('leaf',v,f,g[mt])
    leaves(g,[((-.62,-.15,1.78),.30),((0,-.15,1.98),.34),((.62,-.15,1.80),.30)],8,'pink',ll=.19,den=190,droop=.3); drift(g,14,3,('pink','pinkb'),z=(-.5,1.2),s=(.07,.12))
    camera((0,-7.8,1.4),(0,0,.66),(0,0,1),4.30)
