from gr import *
KEY=(-4,-4.6,6)
def go(g):
    O=[ball('ball',(0,0,0),(1,1,1),g['ball'])]
    o=tube('band',[(1.0*math.cos(a),1.0*math.sin(a),0) for a in [2*math.pi*k/60 for k in range(61)]],[.05,.05],g['iron'],n=140,seg=10,flat=.7,cap=False); o.matrix_world=M.Rotation(math.radians(90),4,'Y')@M.Rotation(math.radians(0),4,'X'); 
    bpy.data.objects.remove(o)
    O+=collar(g,(.06,.10,.93),(.10,.02,1),.36); O+=fuse(g,[(.10,.10,1.36),(.16,.10,1.56),(.36,.0,1.62),(.50,-.1,1.52)],.08,5,.85)
    group(O,M.Rotation(math.radians(9),4,'Y')@M.Rotation(math.radians(8),4,'X'))
    camera((0,-9,.4),(.03,0,.24),(0,0,1),3.7)
