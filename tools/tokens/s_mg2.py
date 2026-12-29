"""Magma 2: the ground itself, broken into plates that float and tilt, seen from above where it is boiling up"""
from s_mg1 import *
from scipy.spatial import Voronoi
KEY=(-4.0,-1.8,4.2)
def go(g):
    g['jet']=mat('jet','#ff9020'); g['lava']=mat('lava','#ff7010'); r=np.random.RandomState(11) if 'np' in globals() else __import__('numpy').random.RandomState(11)
    P=[]
    for ring,(n,q) in enumerate(((7,1.06),(11,1.70),(16,2.45),(22,3.2))): P+=[(q*math.cos(2*math.pi*(k+.5*(ring%2)+r.uniform(-.22,.22))/n)*r.uniform(.93,1.07),q*math.sin(2*math.pi*(k+.5*(ring%2)+r.uniform(-.2,.2))/n)*1.12) for k in range(n)]
    P=[(0,0)]+P; vo=Voronoi(P)
    for i in range(1,len(P)):
        reg=vo.regions[vo.point_region[i]]
        if -1 in reg or len(reg)<3 or math.hypot(*P[i])>2.9: continue
        c=V((P[i][0],P[i][1],0)); d=c.length; gap=.115+.05*r.rand(); bm=bmesh.new(); h=r.uniform(.10,.24)+(.10 if d<1.3 else 0)
        Q=[]
        for q in reg:
            v=V((*vo.vertices[q],0)); e=(v-c); e=e*(1-gap/max(e.length,.2)); Q.append(e)
        A=sorted(Q,key=lambda e:math.atan2(e.y,e.x)); D=[]
        for a,b in zip(A,A[1:]+A[:1]): D+=[a*r.uniform(.95,1.02),a.lerp(b,r.uniform(.4,.6))*r.uniform(.93,1.05)]
        for e in D: bm.verts.new((e.x,e.y,h)); bm.verts.new((e.x*1.05,e.y*1.05,h*.45)); bm.verts.new((e.x*.80,e.y*.80,-.34))
        bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.dissolve_limit(bm,angle_limit=.03,verts=bm.verts[:],edges=bm.edges[:]); chip(bm,7,(.02,.09),i)
        out=c.normalized(); ti=(.42 if d<1.3 else .16)*r.uniform(.6,1.2); T=M.Translation(c+V((0,0,.02)))@M.Rotation(-ti,4,out.cross(V((0,0,1))))@M.Rotation(r.normal()*.07,4,out); done(g,bm,'slate' if i%2 else 'slateb',T,.022,seed=i)
        for k in range(r.randint(0,3)): t=r.uniform(0,6.28); boulder(g,tuple(c+V((math.cos(t)*.22,math.sin(t)*.22,h+.05))),(r.uniform(.04,.09),)*3,i*9+k,'slate',(k*50,20,9),8,(.7,1),5)
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=2,y_segments=2,size=6); o=obj('lava',bm,g['lava']); o.location=(0,0,-.06)
    # the boil: a crown of splashes thrown out of a dome
    for x,y,q in((-.10,.05,.36),(.36,-.16,.21),(.10,-.42,.15),(-.42,-.28,.13),(.42,.28,.11),(1.25,-.72,.12),(-1.38,.52,.13),(-1.16,-1.0,.10)): 
        bm=bmesh.new(); ell(bm,V((x,y,-.05)),(q,q,q*.92),u=40,v=24); obj('jet',bm,g['jet'])
    camera((0,-5.6,6.6),(0,0,.08),(0,0,1),4.9)
