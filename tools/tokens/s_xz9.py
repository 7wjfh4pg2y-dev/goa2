"""totem 1, plank for plank, but cut from the rune wall's ice"""
import os; from carved import *; import s_xt1; from s_xz1 import pillar
KEY=(-4.4,-4.6,5.0); LOOK=dict(edge=.06,ck=.6,frost=.12,crackle=.8,glow=('#ff2a18',2.6),dens=1.7,card=1.05)
def go(g):
    ex=set(bpy.data.objects); plate.__defaults__=(.16,.009,None,'pl'); s_xt1.go(g); MP=dict(cyanw='glac',tealw='glab',redw='glab',goldw='glac',obs='glab')
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o not in ex and o.name.startswith('pl')]:
        m=o.data.materials[0].name
        if m=='lume':
            if os.environ.get('REAL')!='1': bpy.data.objects.remove(o)
        else: o.data.materials[0]=g[MP.get(m,m)]
    # ice that ran and froze: hanging from arms and feather ends
    random.seed(4)
    for s in(-1,1):
        for x,z,L in ((.62,.30,.26),(.87,.28,.36),(1.12,.36,.28),(1.34,.56,.24)): spike(g,[(s*x,.02,z+.05),(s*x+.005,.0,z-L*.5),(s*x,.0,z-L)],[.062,.040,.004],int(x*100),'glac',5,.0)
    for i,a in enumerate(((-.86,-.50,.17,.16,-.30,-20,-16,((.2,1.8,-.6,.16),)),(.86,-.52,.18,.16,-.22,14,14,((-.2,-1.8,-.6,.14),)))): pillar(g,*a,i+23,[],'glab')
