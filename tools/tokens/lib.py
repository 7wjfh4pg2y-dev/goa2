import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from mathutils.bvhtree import BVHTree
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def hexc(h,a=1):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)
def link(o): bpy.context.scene.collection.objects.link(o); return o
FLAT=True
def mat(name,col,edge=None,cav=None,rough=.45,metal=0,bump=0,scale=14,emit=0,kind='noise',coat=0,var=.0,col2=None,axis=2,a0=-1,a1=1,sss=0):
    """painted miniature: base colour (optionally a gradient along an axis), light edges, dark cavities"""
    if FLAT: rough,metal,bump,coat,sss,edge,emit=1,0,0,0,0,None,0
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N.get('Principled BSDF') or N.new('ShaderNodeBsdfPrincipled'); out=N.get('Material Output')
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.18
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.12,.05,.03)
    tc=N.new('ShaderNodeTexCoord')
    def mix(fac,a,bb,mode='MIX'):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
        for i,v in ((0,fac),(6,a),(7,bb)):
            if hasattr(v,'links'): L.new(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[2]
    def rng(v,a,bb,c=0,d=1):
        r=N.new('ShaderNodeMapRange'); L.new(v,r.inputs[0])
        for i,q in zip((1,2,3,4),(a,bb,c,d)): r.inputs[i].default_value=q
        return r.outputs[0]
    c=hexc(col)
    if col2:
        s=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],s.inputs[0]); c=mix(rng(s.outputs[axis],a0,a1),hexc(col2),hexc(col))
    if var:
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=5; n.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],n.inputs['Vector'])
        dk=tuple(x*.55 for x in hexc(col)[:3])+(1,); c=mix(rng(n.outputs[0],.42,.68,0,var),c,dk)
    if cav and not FLAT:
        ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.3; ao.samples=6; c=mix(rng(ao.outputs['AO'],.25,.9,1,0),c,hexc(cav))
    if edge:
        g=N.new('ShaderNodeNewGeometry'); c=mix(rng(g.outputs['Pointiness'],.503,.535,0,.8),c,hexc(edge))
    if kind=='scales':
        w=N.new('ShaderNodeTexVoronoi'); w.feature='DISTANCE_TO_EDGE'; w.inputs['Scale'].default_value=scale; w.inputs['Randomness'].default_value=.75; L.new(tc.outputs['Object'],w.inputs['Vector'])
        wv=N.new('ShaderNodeTexVoronoi'); wv.inputs['Scale'].default_value=scale; wv.inputs['Randomness'].default_value=.75; L.new(tc.outputs['Object'],wv.inputs['Vector'])
        c=mix(rng(wv.outputs[0],.1,.8,0,.55),c,tuple(x*.45 for x in hexc(col)[:3])+(1,)); c=mix(rng(w.outputs[0],.0,.11,.42,0),c,hexc(cav or '#000000'))
    if hasattr(c,'links'): L.new(c,b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=c
    if emit:
        b.inputs['Emission Strength'].default_value=emit
        if hasattr(c,'links'): L.new(c,b.inputs['Emission Color'])
        else: b.inputs['Emission Color'].default_value=c
    if bump:
        t=N.new('ShaderNodeTexVoronoi' if kind=='scales' else 'ShaderNodeTexNoise')
        if kind=='scales': t.inputs['Randomness'].default_value=.75
        t.inputs['Scale'].default_value=scale; L.new(tc.outputs['Object'],t.inputs['Vector'])
        bm=N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=bump; bm.inputs['Distance'].default_value=.02
        if kind=='scales': bm.invert=True
        L.new(t.outputs[0],bm.inputs['Height']); L.new(bm.outputs[0],b.inputs['Normal'])
    return m
def fire(name='fire',s=1.15,core='#fff0a0',mid='#ffb01e',rim='#e0300a'):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear()
    o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42; r=N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position=.12; r.color_ramp.elements[0].color=hexc(core); r.color_ramp.elements[1].position=.92; r.color_ramp.elements[1].color=hexc(rim)
    q=r.color_ramp.elements.new(.5); q.color=hexc(mid); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=4.5; t.inputs['Detail'].default_value=3; ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L.new(t.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=1.5; su=N.new('ShaderNodeMath'); su.operation='MULTIPLY_ADD'; L.new(lw.outputs['Facing'],su.inputs[0]); su.inputs[1].default_value=.8; su.inputs[2].default_value=-.62; L.new(su.outputs[0],ad.inputs[2]); L.new(ad.outputs[0],r.inputs[0]); L.new(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=s; L.new(e.outputs[0],o.inputs[0]); return m
def obj(name,bm,mt,smooth=True):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); link(o); 
    if mt: me.materials.append(mt)
    return o
def ell(bm,c,r,rot=(0,0,0),u=28,v=18):
    from mathutils import Euler
    r=(r,r,r) if not hasattr(r,'__len__') else r
    bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1,matrix=M.Translation(c)@Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()@M.Diagonal((*r,1)))
def blob(name,ells,mt,vox=.03,smooth=10,cut=None):
    """ellipsoids melted into one sculpted skin"""
    from mathutils import Euler
    ub=bmesh.new(); ell(ub,(0,0,0),1,u=24,v=14); ub.verts.index_update(); uv=[v.co.copy() for v in ub.verts]; uf=[[v.index for v in f.verts] for f in ub.faces]; ub.free(); VS=[]; FS=[]
    for e in ells:
        c,r=V(e[0]),e[1]; r=r if hasattr(r,'__len__') else (r,r,r); m=Euler([math.radians(q) for q in (e[2] if len(e)>2 else (0,0,0))]).to_matrix()@M.Diagonal(r); b=len(VS); VS+=[m@v+c for v in uv]; FS+=[[i+b for i in f] for f in uf]
    me=bpy.data.meshes.new(name); me.from_pydata(VS,[],FS); me.materials.append(mt); o=link(bpy.data.objects.new(name,me)); r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True
    if cut:
        b=o.modifiers.new('b','BOOLEAN'); b.operation='DIFFERENCE'; b.object=cut; b.solver='EXACT'; cut.hide_render=True
        r2=o.modifiers.new('r2','REMESH'); r2.mode='VOXEL'; r2.voxel_size=vox; r2.use_smooth_shade=True
    s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=smooth
    return o
def bake(o):
    """apply modifiers, return a BVH in world space for sticking things on"""
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); mats=list(o.data.materials); o.modifiers.clear(); o.data=me
    for p in me.polygons: p.use_smooth=True
    if not me.materials and mats: me.materials.append(mats[0])
    bm=bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); t=BVHTree.FromBMesh(bm); bm.free(); return t
def spline(pts,n):
    P=[V(p) for p in pts]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out=[]
    k=len(P)-3
    for i in range(n+1):
        t=i/n*k; j=min(int(t),k-1); f=t-j; a,b,c,d=P[j:j+4]
        out.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    return out
def lerp1(a,t):
    k=len(a)-1; x=min(max(t,0),1)*k; j=min(int(x),k-1); return a[j]+(a[j+1]-a[j])*(x-j)
def tube(name,pts,rad,mt,n=40,seg=20,ridge=None,flat=1,cap=True,nrm=None):
    """a tapering tube along a curve; ridge=(count, depth) cuts rings into it"""
    P=spline(pts,n); bm=bmesh.new(); rings=[]; T=(P[1]-P[0]).normalized(); ref=V(nrm) if nrm else (V((0,0,1)) if abs(T.z)<.9 else V((1,0,0))); N_=(ref-T*ref.dot(T)).normalized()
    for i,p in enumerate(P):
        t=(P[min(i+1,n)]-P[max(i-1,0)]).normalized(); N_=(N_-t*N_.dot(t)).normalized(); B=t.cross(N_); r=lerp1(rad,i/n)
        if ridge: f=(i/n*ridge[0])%1; r*=1-ridge[1]*(1-min(1,f*3.2)) if f<.31 else 1-ridge[1]*.35*(f-.31)
        rings.append([bm.verts.new(p+(N_*math.cos(a)*flat+B*math.sin(a))*max(r,.0015)) for a in (2*math.pi*k/seg for k in range(seg))])
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        dk=ridge and i>2 and int(i/n*ridge[0])!=int((i-1)/n*ridge[0])
        for k in range(seg):
            q=bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
            if dk: q.material_index=1
    if cap: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj(name,bm,mt)
    if ridge: o.data.materials.append(RING[0])
    return o
RING=[None]
def rbox(name,c,size,mt,rot=(0,0,0),bev=.02,seg=3):
    from mathutils import Euler
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1,matrix=M.Diagonal((*size,1))); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.6)
    o=obj(name,bm,mt); o.matrix_world=M.Translation(c)@Euler([math.radians(a) for a in rot]).to_matrix().to_4x4(); return o
def sheet(name,fingers,mt,nu=22,nv=12,scal=.24,sag=.06,thick=.012):
    """skin stretched between finger bones, scalloped at the free edge"""
    bm=bmesh.new(); F=[spline(f,nu) for f in fingers]
    for a,b in zip(F,F[1:]):
        nr=(a[-1]-a[0]).cross(b[-1]-b[0]); nr=nr.normalized() if nr.length>1e-6 else V((0,0,1)); g=[]
        for i in range(nv+1):
            v=i/nv; w=1-scal*math.sin(math.pi*v)**.8; row=[]
            for j in range(nu+1):
                u=j/nu*w; pa=a[0].lerp(a[0],0); x=u*nu; k=min(int(x),nu-1); f=x-k
                p=a[k].lerp(a[k+1],f).lerp(b[k].lerp(b[k+1],f),v); row.append(bm.verts.new(p+nr*sag*math.sin(math.pi*v)*math.sin(math.pi*min(1,u*.9+.08))))
            g.append(row)
        for r,s in zip(g,g[1:]):
            for j in range(nu):
                try: bm.faces.new((r[j],r[j+1],s[j+1],s[j]))
                except ValueError: pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    o=obj(name,bm,mt); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick; return o
def parent(objs,e):
    for o in objs: o.parent=e
def light(kind,loc,e,col='#ffffff',size=2,to=(0,0,0)):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=hexc(col)[:3]
    if kind=='AREA': l.size=size
    elif kind!='SUN': l.shadow_soft_size=size
    o=link(bpy.data.objects.new('l',l)); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,to,up,scale):
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=scale; o=link(bpy.data.objects.new('c',c)); loc,to,up=V(loc),V(to),V(up); z=(loc-to).normalized(); x=up.cross(z).normalized(); y=z.cross(x)
    o.matrix_world=M.Translation(loc)@M((x,y,z)).transposed().to_4x4(); bpy.context.scene.camera=o; return o
def render(path,px=560,samples=40):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.render.resolution_x=s.render.resolution_y=px; s.render.film_transparent=True
    s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('w'); w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=hexc('#6f86b0'); bg.inputs[1].default_value=.38; s.world=w
    s.render.filepath=path; bpy.ops.render.render(write_still=True)

SOFT={'spot':'skin','pupil':'lens'}   # drawn on, not outlined
def passes(path,key,px=1000,samples=16):
    """albedo, key light with its cast shadow, normal, depth, object id"""
    for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
    l=light('SUN',key,3.14159); l.data.angle=.02
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=False; s.cycles.max_bounces=0; s.render.resolution_x=s.render.resolution_y=px; s.render.film_transparent=True
    k=1; first=None; names={}
    for o in bpy.data.objects:
        if o.type!='MESH' or o.hide_render: continue
        m=o.data.materials[0].name; k+=1; o.pass_index=k; names[k]=m
    vl=s.view_layers[0]
    for a in ('z','normal','object_index','diffuse_color','diffuse_direct'): setattr(vl,'use_pass_'+a,True)
    f=s.render.image_settings; f.media_type='MULTI_LAYER_IMAGE'; f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='32'
    s.render.filepath=path; bpy.ops.render.render(write_still=True)
    import json; c=s.camera.matrix_world.to_3x3(); json.dump({'names':names,'cam':[list(r) for r in c]},open(path+'.json','w'))
