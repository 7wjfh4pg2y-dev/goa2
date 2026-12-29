from nat import *
KEY=(-4.2,-4.2,6)
def go(g):
    ground(g)
    S=jag(g,(.02,.12,-.8),(.08,-.05,1),2.78,.56,4,'slate')+jag(g,(-.78,.05,-.8),(-.50,-.05,1),1.95,.42,11,'slate')+jag(g,(.86,.05,-.85),(.58,-.08,1),1.85,.38,16,'slate')+[shard(g,(-.34,-.60,-.85),(-.22,-.42,1),1.05,.24,21,'slateb',5,.55,.4,.2),shard(g,(.48,-.62,-.85),(.30,-.50,1),.90,.22,22,'slateb',5,.55,.4,.2),shard(g,(-1.25,-.35,-.85),(-1.1,-.4,1),.85,.20,24,'slateb',5,.55,.4,.2),shard(g,(1.30,-.35,-.85),(1.1,-.4,1),.85,.20,25,'slateb',5,.55,.4,.2)]
    for i,q in enumerate(([(-.06,-.42),(.10,-.12),(-.04,.16),(.16,.46),(.04,.80),(.20,1.08),(.12,1.36)],[(.16,.46),(.32,.58),(.34,.80)],[(-.04,.16),(-.22,.30),(-.22,.52)],[(-.92,-.38),(-1.06,-.06),(-.98,.18),(-1.24,.46)],[(-.98,.18),(-.82,.30)],[(1.0,-.38),(1.14,-.06),(1.06,.16),(1.32,.42)],[(1.06,.16),(.92,.30)])): vein(g,S,q,.052,mt='lume')
    G=[o for o in bpy.data.objects if o.name.startswith('dirt') or o.name.startswith('blob')]
    # rubble shouldered aside, moss on the ledges
    random.seed(4)
    for k in range(17): t=math.radians(-200+k*220/16); r=random.uniform(.95,1.30); shard(g,(math.cos(t)*r,math.sin(t)*r*.8-.1,-.62),(math.cos(t)*.8+random.uniform(-.3,.3),-.3,.7),random.uniform(.24,.46),random.uniform(.11,.20),40+k,'slate' if k%2 else 'slateb',5,.8,.4,.2)
    mossy(g,-.36,-.42,.78,.24,3,.34); mossy(g,.42,-.42,1.20,.24,6,.38); mossy(g,-1.40,-.25,.42,.22,5,.30); mossy(g,1.42,-.25,.55,.20,8,.28)
    for k in range(16): shard(g,((-1 if k%2 else 1)*random.uniform(.9,1.75),random.uniform(-.6,.5),random.uniform(.1,2.1)),(random.uniform(-1,1),random.uniform(-.5,.5),random.uniform(-1,1)),random.uniform(.16,.38),random.uniform(.06,.13),80+k,'slate' if k%3 else 'slateb',5,.85,.45,.22)
    camera((0,-7.8,2.6),(.04,0,.52),(0,0,1),4.05)
