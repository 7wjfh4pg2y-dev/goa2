from kin import *
KEY=(-4,-4.5,6.5)
def go(g):   # upright pot, straps and side vents, smoke rolling off it
    ground(g); O=shell(g,R=.92)+straps(g,3,.92)+collar(g,(0,0,.86),(0,0,1),.36)
    group(O,M.Translation((0,0,.02))@M.Rotation(math.radians(9),4,'Y')@M.Rotation(math.radians(6),4,'X'))
    puff(g,[(-.44,.45,1.72,.27),(-.06,.35,1.84,.36),(.40,.2,1.62,.33),(.17,.05,1.31,.24)],3)
    puff(g,[(-1.36,-.5,.02,.34),(1.38,-.5,.06,.34),(-1.10,-.85,-.36,.42),(1.14,-.8,-.34,.42),(-.56,-1.15,-.60,.38),(.66,-1.12,-.60,.38),(.06,-1.3,-.72,.36)],8)
    camera((0,-7.5,4.4),(0,0,.44),(0,0,1),4.5)
