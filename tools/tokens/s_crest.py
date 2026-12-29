from model import *
def go(g):
    h=head(g,openj=.62,fireball=True,lean=.10); h.rotation_euler=(math.radians(-6),0,0)
    for s in (1,-1):
        wing(g,s,(.55,.75,-.1),(.95,.8,.85),[(.10,.9,2.12),(.86,.9,2.1),(1.6,.85,1.45),(1.72,.8,.5),(1.62,.8,-.45)],bone=.1,fr=(.07,.015),skinback=(.6,.75,-.7))
    flame(g,[(0,-.3,-.34),(0,-.6,-.40),(0,-.8,-.44)],[.2,.2,.12],seed=11,licks=7,ln=.22)
    light('AREA',(-3,-4,5),330,'#fff2dc',2.5); light('AREA',(4,-2,1.5),130,'#8fd0ff',2); light('AREA',(0,3,4),230,'#ffb060',2); light('POINT',(0,-1.1,-.45),5,'#ff9a30',.15)
    camera((0,-9,2.6),(0,0,.33),(0,0,1),4.42)
KEY=(-3,-5,6)
