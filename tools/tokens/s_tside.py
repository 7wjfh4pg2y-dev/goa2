from tur import *
KEY=(-4.5,-3.5,6.5)
def go(g):
    P0=M.Translation((0,0,0))@M.Rotation(math.radians(-16),4,'X')
    O=body(g)+cannon(g,(0,-.02,.05),(0,-1,0),L=2.0,r=.145,mz=.29,ml=.55)
    O+=shield(g,-1,M.Translation((-.42,-.34,.04))@M.Rotation(math.radians(-50),4,'Z'),h=1.42,w=.86,curve=.30)+shield(g,1,M.Translation((.42,-.34,.10))@M.Rotation(math.radians(50),4,'Z'),h=1.45,w=.95,curve=.30)
    O+=gear('g1',M.Translation((-.38,.52,.20))@M.Rotation(math.pi/2,4,'Y'),.25,g['brass'],14,5)+gear('g2',M.Translation((-.38,.36,-.22))@M.Rotation(math.pi/2,4,'Y')@M.Rotation(.2,4,'Z'),.21,g['steel'],12,4)
    S,tip=stack(g,(-.05,.92,.10),1.25,(0,.10)); O+=S
    O+=furnace(g,(-.12,.95,-.18),.27,.52); O.append(rbox('grate',(-.36,.93,-.16),(.1,.26,.26),g['furn'],bev=.03))
    for z in (-.08,0,.08): O.append(rbox('bar',(-.42,.93,-.16+z),(.03,.30,.028),g['iron'],bev=.008))
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.matrix_world=P0
    neck(g,(0,.28,-1.15),h=.85,r=.30); base(g,(0,.28,-1.30),r=1.15)
    d=(P0.to_3x3()@V((0,-1,0))); m=P0@V((0,-2.02,.05)); s=d.cross(V((1,0,0))).normalized()
    flame(g,[m-d*.1,m+d*.22,m+d*.50,m+d*.72],[.13,.24,.20,.04],seed=4,licks=16,ln=.42,curl=.35)
    camera((-8.4,-5.6,.2),(0,-.74,.02),(0,.10,1),4.65)
