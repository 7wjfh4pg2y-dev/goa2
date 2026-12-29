"""a boulder caught as it bursts, the power inside holding the pieces"""
from rocks import *
KEY=(-4.2,-4.2,6)
def go(g):
    ground(g); C=V((0,0,.72)); r=(.98,.86,.98); random.seed(5); PL=[(V((.10,0,.12)),V((.85,-.25,.45)).normalized()),(V((-.06,0,-.05)),V((-.45,-.3,.85)).normalized()),(V((0,0,-.18)),V((.35,.55,.95)).normalized())]
    for k in range(8):
        bm=hull(r,21,20,(.84,1.0),0); 
        for i,(co,no) in enumerate(PL): cut(bm,co,no if k>>i&1 else -no)
        if len(bm.verts)<4: continue
        m=sum((v.co for v in bm.verts),V((0,0,0)))/len(bm.verts); chip(bm,9,(.02,.08),k); o=done(g,bm,'slate' if k%2 else 'slateb',None,.018,seed=k); e=m.normalized()*.20+m*.12; o.matrix_world=M.Translation(C+e)@M.Rotation(.10*(k%3-1),4,'Y')
    boulder(g,C,(.60,.45,.60),4,'lume',n=26)
    rubble(g,12,3,('slate','slateb'),(.7,1.5),s=(.10,.24)); flying(g,[(-1.45,1.15,.13),(-1.15,1.85,.10),(1.42,1.45,.12),(1.05,2.0,.08),(-1.55,.35,.10),(1.55,.55,.12)],5,('slate','slateb'))
    for k,P in enumerate(([(-.3,.9),(-.72,1.35),(-.62,1.55),(-1.12,2.0)],[(.3,.9),(.80,1.32),(.74,1.52),(1.30,1.85)],[(-.2,.4),(-.78,.12),(-.80,-.04),(-1.35,-.35)],[(.2,.4),(.82,.10),(.80,-.08),(1.32,-.36)])): 
        for a,b,w in zip(P,P[1:],(.045,.035,.022)): tube('bolt',[(a[0],-1.0,a[1]),((a[0]+b[0])/2,-1.0,(a[1]+b[1])/2),(b[0],-1.0,b[1])],[w,w*.9,w*.8],g['lume'],n=8,seg=6)
    camera((0,-7.8,2.2),(.0,0,.70),(0,0,1),4.35)
