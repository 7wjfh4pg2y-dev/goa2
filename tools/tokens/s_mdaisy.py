from bd import *
KEY=(-4,-4.5,7)
def go(g):
    random.seed(6)
    blob('mound',[((0,.4,-1.30),(1.9,1.3,.62)),((-.9,-.3,-1.35),(.9,.8,.5)),((.95,-.2,-1.38),(.9,.8,.5))],g['sand'],vox=.05,smooth=5)
    for x,y,z,r in ((-.52,-.95,-1.02,.20),(-.20,-1.1,-1.16,.13),(.72,-.95,-1.06,.16),(1.12,-.6,-.98,.12)): ball('st',(x,y,z),(r*1.25,r,r*.85),g['steel'])
    tuft(g,(-.86,-.1,-.80),6,.86); tuft(g,(.90,.0,-.82),6,.80); tuft(g,(-.36,.5,-.76),5,.72,mt='grass2'); tuft(g,(.42,.5,-.78),5,.68,mt='grass2')
    S=[(.02,-.35,-.92),(.10,-.38,-.45),(.02,-.42,.0),(.0,-.48,.36)]; tube('stem',S,[.055,.05,.045,.045],g['leaf'],n=30,seg=12)
    for s,z,a in ((1,-.50,38),(-1,-.30,-34)): bm=bmesh.new(); ell(bm,(s*.26,-.42,z+.10),(.27,.045,.095),(0,-s*32,0)); obj('lf',bm,g['leaf'])
    F=M.Translation((0,-.55,.52))@M.Rotation(math.radians(-10),4,'X')@M.Rotation(math.radians(9),4,'Y')
    for ring,(n,r,ln,w) in enumerate(((11,.40,.27,.115),)):
        for k in range(n): a=2*math.pi*k/n+.14; bm=bmesh.new(); ell(bm,(0,0,0),(w,.045,ln)); o=obj('pet',bm,g['petal']); o.matrix_world=F@M.Rotation(a,4,'Y')@M.Translation((0,.03*(k%2),r))
    o=ball('yolk',(0,0,0),(.25,.15,.25),g['yolk']); o.matrix_world=F@M.Translation((0,-.05,0))
    # a contented little face
    for s in (1,-1): bm=bmesh.new(); ell(bm,(s*.085,-.20,.045),(.024,.02,.042)); o=obj('eye',bm,g['dark']); o.matrix_world=F
    o=tube('smile',[(-.095,-.19,-.035),(-.05,-.21,-.085),(0,-.215,-.10),(.05,-.21,-.085),(.095,-.19,-.035)],[.014,.016,.014],g['dark'],n=20,seg=8); o.matrix_world=F
    B=M.Translation((1.00,-.6,.80))@M.Rotation(math.radians(24),4,'Y')@M.Scale(.80,4)
    for s in (1,-1):
        for z,rx,rz,t in ((.09,.17,.145,-28),(-.09,.12,.10,30)): bm=bmesh.new(); ell(bm,(s*.15,0,z),(rx,.02,rz),(0,s*t,0)); o=obj('bw',bm,g['wing1']); o.matrix_world=B
    bm=bmesh.new(); ell(bm,(0,-.03,0),(.03,.03,.15)); o=obj('bb',bm,g['dark']); o.matrix_world=B
    camera((0,-8.5,2.4),(0,0,-.06),(0,0,1),4.0)
