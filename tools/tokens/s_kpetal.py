from kin import *
KEY=(-4,-4.5,6.5)
def go(g):   # the bomb out of Min's own logo: petal cap on the side, red key collar, rope
    ground(g); O=[ball('ball',(0,0,0),(1,1,1),g['ball'])]; T=along((0,0,0),(0,-1,0))
    O.append(lathe('rim',[(.50,.86),(.72,.86),(.82,.77),(.82,.70)],g['brass'],48,0,T)); O.append(lathe('red',[(.6,.71),(.85,.71),(.89,.62)],g['lacq'],48,0,T)); O.append(lathe('bed',[(.6,.63),(.90,.63)],g['shadow'],48,0,T))
    for k in range(6):
        a0,a1=math.radians(60*k+3+30),math.radians(60*k+57+30); pts=[(.15,a1-.36),(.15,a0+.36)]+[(.50,a0+.015)]+[(.575,a0+(a1-a0)*t) for t in (.08,.3,.5,.7,.92)]+[(.50,a1-.015)]
        bm=bmesh.new(); vs=[bm.verts.new((r*math.cos(a),r*math.sin(a),.90)) for r,a in pts]; f=bm.faces.new(vs); ex=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,.11)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('wedge',bm,g['gold'],False); b=o.modifiers.new('b','BEVEL'); b.width=.035; b.segments=3; o.matrix_world=T; O.append(o)
    O.append(ball('core',(0,-.96,0),(.13,.08,.13),g['fire']))
    for k in range(10): a=2*math.pi*k/10+.2; o=ball('st',(.785*math.cos(a),.785*math.sin(a),.80),(.040,.040,.035),g['steel']); o.matrix_world=T; O.append(o)
    O+=collar(g,(.05,.16,.91),(.05,.12,1),.36)+fuse(g,[(.07,.21,1.32),(.12,.2,1.50),(.36,.1,1.60),(.58,.0,1.42)],.075,5,.9)
    group(O,M.Translation((0,0,.10))@M.Rotation(math.radians(8),4,'Y')@M.Rotation(math.radians(-22),4,'X')@M.Rotation(math.radians(-22),4,'Z')); chunks(g,6,14,lambda i:((-1 if i%2 else 1)*random.uniform(1.15,1.75),random.uniform(-.3,.6),random.uniform(-.2,1.3)),g['dirt'],(.05,.15))
    camera((0,-7.5,4.4),(0,0,.36),(0,0,1),4.2)
