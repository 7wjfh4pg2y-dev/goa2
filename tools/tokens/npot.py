from gr import *
def pot(g,mtx):
    O=[ball('ball',(0,0,0),(1,1,1),g['ball'])]
    for ax,ang in (('Y',90),('Y',30),('Y',-30),('X',90)):
        o=tube('band',[(1.0*math.cos(a),1.0*math.sin(a),0) for a in [2*math.pi*k/60 for k in range(61)]],[.075,.075],g['brass'],n=140,seg=10,flat=.45,cap=False); o.matrix_world=M.Rotation(math.radians(ang),4,ax) if ax=='Y' else M.Identity(4); O.append(o)
    O+=collar(g,(0,0,.94),(0,0,1),.38); group(O,mtx)
