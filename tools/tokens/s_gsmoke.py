from gr import *
KEY=(-4,-5,6)
def go(g):
    puffs(g,[(.40,.1,1.32,.22),(.62,.25,1.56,.28),(.22,.4,1.74,.32),(-.22,.5,1.58,.24),(-1.18,.6,-.42,.42),(1.20,.6,-.46,.42)])
    O=[ball('ball',(0,0,0),(.86,.86,.86),g['ball'])]
    for ax,ang in (('Y',0),('X',90),('Y',90)):
        o=tube('band',[(.87*math.cos(a),.87*math.sin(a),0) for a in [2*math.pi*k/60 for k in range(61)]],[.075,.075],g['brass'],n=140,seg=10,flat=.5,cap=False); o.matrix_world=M.Rotation(math.radians(ang),4,ax); O.append(o)
    for ax,ang in (('Y',45),('Y',-45)):
        o=tube('band',[(.865*math.cos(a),.865*math.sin(a),0) for a in [2*math.pi*k/60 for k in range(61)]],[.05,.05],g['brass'],n=140,seg=10,flat=.5,cap=False); o.matrix_world=M.Rotation(math.radians(ang),4,ax); O.append(o)
    O+=collar(g,(0,0,.84),(0,0,1),.27)
    group(O,M.Translation((.02,0,.10))@M.Rotation(math.radians(14),4,'Y')@M.Rotation(math.radians(-24),4,'Z')@M.Rotation(math.radians(10),4,'X'))
    puffs(g,[(-.88,-.9,-.72,.46),(.86,-.9,-.78,.48),(0,-1.1,-1.05,.50),(-.42,-1.2,-1.30,.40),(.55,-1.2,-1.32,.42),(-1.32,-.7,-1.10,.42),(1.34,-.7,-1.14,.42)])
    for c,r,a,t in (((-.90,-1.5,-.70),.20,200,-330),((.90,-1.5,-.76),.21,-20,330),((.02,-1.8,-1.02),.21,170,-330)): swirl(g,c,r,a,t)
    camera((0,-9,.9),(.02,0,.30),(0,0,1),4.75)
