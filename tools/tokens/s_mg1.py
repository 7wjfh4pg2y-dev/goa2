"""Magma 1: a crown of black spires with the earth's blood coming up through it"""
from rocks import *
KEY=(-3.6,-5.0,5.0)
def melt(g,strands,vox=.026,sm=4,mt='jet',name='jet'):
    E=[]
    for P,R in strands:
        n=int(12*len(P)); S=spline(P,n)
        for i,p in enumerate(S): r=lerp1(R,i/n); E.append((p,(r,r*.8,r)))
    return blob(name,E,g[mt],vox=vox,smooth=sm)
def go(g):
    g['jet']=mat('jet','#ff9020'); g['lava']=mat('lava','#ff7010')
    # the cone it broke out of
    for k,(x,y,z,w,h) in enumerate(((-.95,.0,-1.35,.75,.62),(.95,.05,-1.38,.78,.60),(0,.45,-1.2,1.0,.62),(-.50,-.50,-1.52,.62,.50),(.52,-.50,-1.55,.60,.48),(-1.5,-.2,-1.75,.7,.55),(1.52,-.2,-1.78,.7,.55),(0,-.70,-1.78,.60,.40))): boulder(g,(x,y,z),(w,.6,h),k+3,'slateb' if k%2 else 'slate',(0,0,k*40),n=11,ch=14,dep=(.06,.26),rough=.03)
    # spires, leaning away from the blast
    SP=[(-.30,.55,-.95,-.42,1.42,.30),(.34,.55,-.95,.50,1.22,.29),(-.72,.35,-1.1,-1.02,1.02,.31),(.74,.35,-1.1,1.12,.86,.31),(-1.08,.05,-1.25,-1.62,.42,.29),(1.10,.05,-1.25,1.66,.30,.28),(-.80,-.35,-1.45,-1.16,-.12,.26),(.82,-.35,-1.45,1.20,-.20,.25),(-.40,-.55,-1.60,-.60,-.50,.20),(.44,-.55,-1.62,.66,-.58,.19),(-1.38,-.45,-1.7,-1.72,-.55,.20),(1.40,-.45,-1.7,1.74,-.62,.20)]
    for k,(x,y,z,tx,tz,r) in enumerate(SP):
        a,b=V((x,y,z)),V((tx,y+.05,tz)); m=a.lerp(b,.5)+V((-(tx-x)*.16,0,.05)); spike(g,[a,a.lerp(m,.55),m,m.lerp(b,.55),b],[r*1.15,r,r*.72,r*.40,.012],k*7+2,'slate' if k%2 else 'slateb',sides=6,rough=.02)
        q=a.lerp(b,.18)+V((.17*(1 if k%2 else -1),-.12,0)); spike(g,[q,q.lerp(b,.30),q.lerp(b,.52)],[r*.52,r*.34,.01],k*7+90,'slateb' if k%2 else 'slate',sides=5,rough=.016)
    # what runs down the front
    melt(g,[([(0,-.30,-.95),(.03,-.95,-1.25),(-.08,-1.12,-1.55),(.05,-1.25,-1.95),(0,-1.3,-2.3)],[.30,.20,.17,.24,.34]),([(-.06,-.9,-1.3),(-.40,-1.05,-1.62),(-.52,-1.2,-2.0),(-.8,-1.3,-2.3)],[.13,.10,.12,.2]),([(.04,-.9,-1.35),(.42,-1.05,-1.60),(.66,-1.15,-1.92),(.8,-1.3,-2.3)],[.13,.10,.11,.2])],mt='lava',name='lava')
    camera((0,-8,1.5),(0,0,-.10),(0,0,1),5.55)
