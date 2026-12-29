from tur import *
KEY=(-3.5,-5,6.5)
def go(g):
    O=body(g,(0,.1,.1))+cannon(g,(0,.1,.02),(0,-1,-.10),L=1.75,r=.17,mz=.40,ml=.50,bands=1)
    for s in (-1,1): O+=shield(g,s,M.Translation((s*.62,-.10,.10))@M.Rotation(math.radians(s*14),4,'Z')@M.Rotation(math.radians(s*9),4,'Y'),h=2.0,w=1.15,curve=.34)
    S,tip=stack(g,(.50,.75,.50),1.0,(.16,0)); O+=S
    for z,r,mt in ((-1.36,.262,'furn'),): o=ball('core',(0,-1.36,-.125),(.235,.05,.235),g['fire']); O.append(o)
    # twin furnace ports burn above the barrel
    for s in (-1,1):
        T=M.Translation((s*.235,-.30,.60))@M.Rotation(math.radians(90),4,'X'); O.append(lathe('port',[(-.05,.175),(.05,.175),(.06,.13)],g['iron'],8,.5,T)); O.append(lathe('glow',[(.02,.128),(.075,.115)],g['furn'],8,.5,T)); o=rbox('b',(s*.235,-.40,.60),(.30,.03,.034),g['iron'],bev=.008,rot=(0,-s*17,0)); O.append(o)
        lid=rbox('lid2',(s*.235,-.38,.745),(.42,.10,.09),g['dsteel'],bev=.02,rot=(0,-s*17,0)); O.append(lid)
    O+=gear('g',M.Translation((-.62,.55,.78))@M.Rotation(math.pi/2,4,'X'),.36,g['brass'],14,5)
    neck(g,(0,.25,-1.35),h=.95,r=.36,slots=14); base(g,(0,.25,-1.45),r=1.35)
    c=camera((0,-5.2,-.15),(0,0,.12),(.10,0,1),4); c.data.type='PERSP'; c.data.angle=math.radians(41)
