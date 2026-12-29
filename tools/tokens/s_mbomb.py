from mine import *
KEY=(-4,-5,6)
def go(g):
    O=[]; bm=bmesh.new(); ell(bm,(0,0,0),1.0,u=64,v=40); O.append(obj('shell',bm,g['shell'])); T=along((0,0,0),(0,-1,0))
    O.append(lathe('rim',[(.50,.86),(.86,.86),(.95,.79),(.95,.70)],g['gold'],48,0,T)); O.append(lathe('red',[(.6,.71),(.99,.71),(1.03,.62)],g['lacq'],48,0,T)); O.append(lathe('bed',[(.6,.63),(1.035,.63)],g['iron'],48,0,T)); bm=bmesh.new(); ell(bm,(0,-1.09,0),(.15,.10,.15)); O.append(obj('core',bm,g['fire']))
    for k in range(6):   # six gold wedges, heat showing between them
        a0,a1=math.radians(60*k+2.6+30),math.radians(60*k+57.4+30); pts=[(.17,a1-.30),(.17,a0+.30)]+[(r,a) for r,a in [(.50,a0+.015)]+[(.565,a0+(a1-a0)*t) for t in (.10,.3,.5,.7,.9)]+[(.50,a1-.015)]]
        bm=bmesh.new(); vs=[bm.verts.new((r*math.cos(a),r*math.sin(a)*1.0,1.02)) for r,a in pts]; f=bm.faces.new(vs); ex=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,.12)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('wedge',bm,g['bronze'],False); b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=3; o.matrix_world=T; O.append(o)
    for k in range(10): a=2*math.pi*k/10+.2; bm=bmesh.new(); ell(bm,(.80*math.cos(a),.80*math.sin(a),.93),(.035,.035,.03),u=12,v=8); o=obj('st',bm,g['steel']); o.matrix_world=T; O.append(o)
    O+=collar(g,(.16,.04,.93),(.17,.02,1),.34)
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.rotation_euler=(math.radians(6),0,math.radians(-22))
    fuse(g,[(.24,.05,1.36),(.34,.0,1.56),(.62,-.15,1.60),(.86,-.4,1.36),(.92,-.6,1.08)],.085,8,1.5)
    camera((0,-9,1.4),(.08,0,.26),(-.06,0,1),4.3)
