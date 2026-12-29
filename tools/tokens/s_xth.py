"""Barrier A again, for the fine pen: every join worked out"""
from bastion import *
KEY=(-2.6,-6.4,4.0)
def chain(g,P,y,r=.050,mt='platd'):
    S=spline([V((x,y,z)) for x,z in P],160); L=0; k=0; last=S[0]
    for a,b in zip(S,S[1:]):
        L+=(b-a).length
        if L>=r*1.55:
            L=0; k+=1; u=(b-a).normalized(); s=V((-u.z,0,u.x)) if k%2 else V((0,1,0)); tube('pl',[b+u*math.cos(t)*r*1.15+s*math.sin(t)*r*(.72 if k%2 else .5) for t in [2*math.pi*i/14 for i in range(15)]],[r*.30]*15,g[mt],n=15,seg=6)
def nail(g,x,z,y,a): t=math.radians(a); tube('pl',[(x,y,z),(x+math.sin(t)*.10,y-.03,z+math.cos(t)*.10)],[.013,.013],g['platd'],n=3,seg=6); rivet(g,x+math.sin(t)*.10,z+math.cos(t)*.10,y-.03,.030,'plat',7)
def lash(g,x,z,w,y,a=0):
    for k in range(5): t=math.radians(a); o=(k-2)*.045; dx,dz=math.cos(t),-math.sin(t); tube('pl',[(x-dx*w+dz*-o,y+.02,z-dz*w+o),(x+o*.3,y-.05,z+o+.012*(-1)**k),(x+dx*w,y+.02,z+dz*w+o)],[.024,.026,.024],g['bone2'],n=8,seg=7)
def splinter(g,x,z,a,L,y,mt):
    t=math.radians(a); poly(g,mt,[(x-.02*math.cos(t),z+.02*math.sin(t)),(x+math.sin(t)*L,z+math.cos(t)*L),(x+.025*math.cos(t),z-.025*math.sin(t))],y,.03,.004)
def pipe(g,P,r,y,mt='rustm'):
    tube('pl',[(x,y,z) for x,z in P],[r]*len(P),g[mt],n=40,seg=10)
    for (x,z) in (P[0],P[-1]): rivet(g,x,z,y-r*.7,r*1.35,'platd',9)
def go(g):
    wall(g,62)
    chain(g,[(-.46,.40),(-.28,.16),(.0,.06),(.26,.16),(.46,.44)],-.62,.066,'plat'); chain(g,[(.70,.80),(.98,.56),(1.30,.60)],-.62,.058,'plat')
    put(M.Translation(V((.30,-.64,-.40))),lambda:cog(g,(0,0),.20,0,False)); put(M.Translation(V((.53,-.60,-.66)))@Rm(14,'Y'),lambda:cog(g,(0,0),.15,0,False)); put(M.Translation(V((-.30,-.62,-.70)))@Rm(8,'Y'),lambda:cog(g,(0,0),.17,0,False)); rivet(g,.30,-.40,-.71,.06,'platd'); rivet(g,.53,-.66,-.67,.05,'platd'); rivet(g,-.30,-.70,-.69,.05,'platd')
    pipe(g,[(-.52,-.86),(-.50,-.40),(-.62,-.16),(-.60,.06)],.050,-.50); pipe(g,[(1.40,.20),(1.44,-.10),(1.60,-.30),(1.58,-.60)],.045,-.62)
    lash(g,-.40,.20,.13,-.62,-8); lash(g,.47,.31,.12,-.62,-6)
    for x,z,a in((-.98,1.02,-30),(-.70,1.10,20),(-.90,.52,40),(-1.02,.30,-50),(.95,.72,35),(.62,1.06,-20),(1.32,.52,20),(-1.34,.60,-15)): nail(g,x,z,-.52,a)
    for x,z,a,L,m_ in((-.36,.32,70,.16,'oakw'),(.46,.40,-60,.15,'redw')): splinter(g,x,z,a,L,-.50,m_)
    for x,z,r,s in((-1.30,.86,.05,2),(-1.16,.70,.035,3),(.86,1.16,.045,4),(.74,1.02,.03,5),(.18,1.44,.04,6),(-.16,1.24,.03,7),(.22,.30,.035,8)): random.seed(s); rivet(g,x,z,-.50,r*1.3,'platd',7); rivet(g,x,z,-.53,r*.8,'obs',7)
    # loose feathers, bones at the foot
    for x,z,a in(): t=math.radians(a); poly(g,'hide',[(x,z),(x+math.sin(t+.3)*.13,z+math.cos(t+.3)*.13),(x+math.sin(t)*.30,z+math.cos(t)*.30),(x+math.sin(t-.3)*.13,z+math.cos(t-.3)*.13)],-.4,.02,.004)
    for x,z,a in((-.72,-.98,70),(.86,-1.02,-60)): t=math.radians(a); tube('pl',[(x-math.sin(t)*.16,-1.0,z-math.cos(t)*.16),(x+math.sin(t)*.16,-1.0,z+math.cos(t)*.16)],[.026,.026],g['bone2'],n=3,seg=8); [rivet(g,x+e*math.sin(t)*.17+math.cos(t)*k*.032,z+e*math.cos(t)*.17-math.sin(t)*k*.032,-1.02,.038,'bone2',7) for e in(-1,1) for k in(-1,1)]
    camera((0,-7.8,.7),(.02,0,.66),(0,0,1),5.85)
