from tur import *
KEY=(-4.5,-4,7)
def go(g):
    R=M.Rotation(math.radians(8),4,'Z'); P0=M.Translation((0,0,.28))@R@M.Rotation(math.radians(-20),4,'X')
    O=body(g,s=1)+cannon(g,(0,-.02,.05),(0,-1,0),L=1.75,r=.13,mz=.27,ml=.5)
    O+=shield(g,-1,M.Translation((-.42,-.30,.0))@M.Rotation(math.radians(-46),4,'Z'),h=1.3,w=.85,curve=.30)+shield(g,1,M.Translation((.42,-.30,.0))@M.Rotation(math.radians(50),4,'Z'),h=1.3,w=.85,curve=.30)
    O+=gear('g1',M.Translation((-.36,.60,.16))@M.Rotation(math.pi/2,4,'Y'),.24,g['brass'],14,5)+gear('g2',M.Translation((-.36,.46,-.2))@M.Rotation(math.pi/2,4,'Y'),.19,g['steel'],12,4)
    O+=furnace(g,(-.1,.95,-.05),.27,.5); O.append(rbox('grate',(-.34,.93,-.03),(.1,.26,.24),g['furn'],bev=.03))
    S,_=stack(g,(-.05,.86,.12),.98,(0,-.14)); O+=S
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.matrix_world=P0
    neck(g,(0,.15,-.98),h=.95,r=.30); base(g,(0,.15,-1.08),r=1.32)
    for a in (150,205,262,320): 
        a=math.radians(a); x,y=math.cos(a)*1.38,.15+math.sin(a)*1.38; o=rbox('foot',(x,y,-1.24),(.40,.34,.34),g['steel'],bev=.05); o.rotation_euler=(0,0,a)
    camera((-6.5,-6,3.4),(0,-.16,.12),(0,0,1),4.8)
