"""a sheer wall of clear ice, split along its own faults"""
from wolfice import *
KEY=(-4.4,-4.6,5.0); LOOK=dict(card=1.05,ck=.5,crackle=1.5,edge=.085)
def pillar(g,x,y,w,d,h,yaw,lean,cuts,seed,S,mt='glac'):
    H=(h+1.0)/2; bm=box_((w,d,H)); random.seed(seed)
    for cx,nx,ny,dz in cuts: cut(bm,V((cx*w,0,H-dz)),V((nx,ny,1)).normalized())
    for a,b in ((1,-1),(-1,-1),(1,1),(-1,1)): cut(bm,V((a*w,b*d,0))-V((a*.7,b,0)).normalized()*random.uniform(.03,.13),V((a*.7,b,random.uniform(-.05,.05))).normalized())
    chip(bm,6,(.02,.07),seed); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=obj('ice',bm,g[mt],False); o.matrix_world=place((x,y,-1.0+H),(0,lean,yaw)); S.append(o); return o
def fault(g,x,y,z,w,h,rx,rz,seed):
    """a cloudy crack hanging inside the ice (only the true render sees it)"""
    if os.environ.get('REAL')!='1': return
    random.seed(seed); n=11; v=[(0,0,0)]+[(math.cos(t)*w*random.uniform(.6,1.1),random.uniform(-.04,.04),math.sin(t)*h*random.uniform(.6,1.1)) for t in [6.283*i/n for i in range(n)]]; o=mesh('crk',v,[(0,i+1,(i+1)%n+1) for i in range(n)],g['bolt']); o.matrix_world=place((x,y,z),(rx,0,rz))
import os
def go(g):
    earth(g); S=[]
    # x y halfwidth halfdepth height yaw lean, then the breaks across its head
    for k,a in enumerate(((-1.40,.22,.27,.30,1.00,-18,-13,((.1,1.7,-.2,.35),)),(-.96,.18,.29,.34,1.62,-10,-8,((-.3,-2.2,-.3,.30),(.8,1.2,0,.5))),(-.40,.12,.33,.40,2.30,-5,-3,((.25,2.3,-.3,.42),(-.8,-1.6,0,.9))),(.24,.16,.31,.38,1.84,6,3,((-.2,-2.0,-.3,.36),(.9,1.5,0,.8))),(.80,.18,.31,.36,1.98,10,8,((.3,2.4,-.3,.44),(-.8,-1.4,0,.95))),(1.34,.24,.27,.30,1.12,18,14,((-.1,-1.8,-.3,.34),)))): pillar(g,*a,k+3,S)
    for k,a in enumerate(((-1.18,-.32,.20,.20,.42,-24,-20,((.2,2.0,-.6,.18),)),(-.66,-.40,.22,.22,.86,-14,-10,((-.3,-2.2,-.6,.22),)),(-.06,-.46,.21,.21,.60,6,-2,((.2,2.1,-.6,.20),)),(.50,-.42,.22,.22,.92,14,8,((-.2,-2.1,-.6,.22),)),(1.08,-.34,.21,.20,.52,26,20,((.1,1.8,-.6,.20),)))): pillar(g,*a,k+23,S,'glab')
    for k,a in enumerate(((-.40,.10,1.05,.24,.40,24,20),(.26,.14,.80,.22,.34,-30,-24),(-.94,.16,.55,.20,.28,20,-30),(.80,.16,.75,.20,.30,-20,18),(-.50,.0,.45,.22,.34,35,40),(.20,.05,.25,.20,.30,-15,-50),(-.30,.2,1.55,.16,.26,10,-35),(.86,.1,1.15,.14,.22,20,40),(-1.0,.1,.95,.16,.24,-25,30))): fault(g,*a,k)
    camera((0,-7.8,1.6),(.0,0,.60),(0,0,1),4.1)
