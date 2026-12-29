"""six-sided columns of basalt, pushed up like a giant's staircase"""
from rocks import *
KEY=(-4.0,-2.6,8)
def go(g):
    ground(g); R=.30; random.seed(6); H={(0,0):1.55,(1,0):1.02,(-1,0):1.12,(0,1):1.88,(-1,1):1.62,(1,-1):.50,(0,-1):.72,(2,-1):.16,(-1,-1):.30,(-2,0):.55,(-2,1):.90,(1,1):1.30,(2,0):.52,(0,-2):-.18,(1,-2):.06,(-1,-2):-.35,(2,-2):-.30,(-2,-1):-.12,(-3,0):.0,(-3,1):.22,(3,-1):-.12}
    for k,((a,b),h) in enumerate(H.items()):
        x=R*1.75*(a+b/2)*1.0; y=R*1.52*b; z=-.95; lean=x*.055
        while z<h-.02:
            l=min(random.uniform(.36,.75),h-z)
            if h-z-l<.16: l=h-z
            bm=bmesh.new(); vs=[[bm.verts.new((math.sin(math.pi/3*i)*R*random.uniform(.95,1.0),math.cos(math.pi/3*i)*R*random.uniform(.95,1.0),s*l/2)) for i in range(6)] for s in (-1,1)]; bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1]); [bm.faces.new((vs[0][i],vs[0][(i+1)%6],vs[1][(i+1)%6],vs[1][i])) for i in range(6)]
            chip(bm,5,(.012,.05),k*9+int(z*50)); zc=z+l/2; o=done(g,bm,('slate','slateb','obs')[(k*5)%3],place((x+lean*(zc+.9)+random.uniform(-.012,.012),y+random.uniform(-.012,.012),zc),(0,math.degrees(lean)*1.0,random.uniform(-3,3))),.010,seed=k); z+=l
    tufts(g,[(-1.0,-1.5,1.2),(.2,-1.75,1.1),(1.0,-1.5,1.2)],4); mossy(g,-1.0,-.42,.92,.30,3,.30); mossy(g,.58,-.72,.84,.26,5,.26); rubble(g,8,8,('slate','slateb'),(1.35,1.75),s=(.08,.16))
    camera((0,-7.6,4.0),(.0,0,.66),(0,0,1),4.3)
