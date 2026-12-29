from kin import *
KEY=(-4,-4.5,6.5)
def go(g):   # rolled onto its side, pouring smoke along the ground
    ground(g); O=shell(g,R=.88)+straps(g,3,.88)+collar(g,(0,0,.82),(0,0,1),.40)
    group(O,M.Translation((-.42,.1,.12))@M.Rotation(math.radians(64),4,'Y')@M.Rotation(math.radians(-14),4,'X'))
    puff(g,[(-.28,.7,1.72,.24),(.12,.6,1.70,.34),(.62,.4,1.50,.40),(1.04,.15,1.14,.38),(.88,-.15,.72,.27)],4)
    puff(g,[(1.32,-.3,.48,.40),(1.22,-.7,.0,.44),(.80,-1.05,-.36,.42),(.28,-1.25,-.58,.34),(-.18,-1.35,-.72,.24)],7)
    camera((0,-7.5,4.4),(.06,0,.36),(0,0,1),4.4)
