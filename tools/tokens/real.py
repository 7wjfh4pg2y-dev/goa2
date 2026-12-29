"""a true render of the ice: light bent, swallowed and scattered. b-<scene>.png, same camera as the ink"""
import sys,os,importlib; from wolfice import *; from rocks import rm_
n=sys.argv[1]; px=int(sys.argv[2]); sm=int(sys.argv[3]); os.environ['REAL']='1'; reset(); g=rm_(); m=importlib.import_module('s_'+n); m.go(g)
P=getattr(m,'LOOK',{})
def nodes(name):
    a=bpy.data.materials.new(name); a.use_nodes=True; t=a.node_tree; t.nodes.clear(); return a,t,(lambda k,**kw:(lambda q:([setattr(q,x,y) for x,y in kw.items()],q)[1])(t.nodes.new(k))),(lambda a_,b_:t.links.new(a_,b_))
def ice_mat():
    a,t,N,L=nodes('ice'); out=N('ShaderNodeOutputMaterial'); co=N('ShaderNodeTexCoord')
    n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=2.3; n1.inputs['Detail'].default_value=6; L(co.outputs['Object'],n1.inputs['Vector'])
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=9; n2.inputs['Detail'].default_value=8; L(co.outputs['Object'],n2.inputs['Vector'])
    vo=N('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=P.get('crackle',1.1); mx=N('ShaderNodeMix',data_type='VECTOR'); mx.inputs[0].default_value=.16; L(co.outputs['Object'],mx.inputs[4]); L(n2.outputs['Color'],mx.inputs[5]); L(mx.outputs[1],vo.inputs['Vector'])
    bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.30; bu.inputs['Distance'].default_value=.10; L(n1.outputs[0],bu.inputs['Height']); b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.16; b2.inputs['Distance'].default_value=.03; L(n2.outputs[0],b2.inputs['Height']); L(bu.outputs[0],b2.inputs['Normal'])
    gl=N('ShaderNodeBsdfPrincipled'); gl.inputs['Base Color'].default_value=(.86,.98,1,1); gl.inputs['Transmission Weight'].default_value=1; gl.inputs['IOR'].default_value=1.31; rr=N('ShaderNodeMapRange'); L(n1.outputs[0],rr.inputs[0]); rr.inputs[1].default_value=.42; rr.inputs[2].default_value=.70; rr.inputs[3].default_value=.015; rr.inputs[4].default_value=.22; L(rr.outputs[0],gl.inputs['Roughness']); L(b2.outputs[0],gl.inputs['Normal'])
    fr=N('ShaderNodeBsdfPrincipled'); fr.inputs['Base Color'].default_value=(.90,.97,1,1); fr.inputs['Roughness'].default_value=.55; fr.inputs['Subsurface Weight'].default_value=.0
    # frost: gathers low down and in patches; crackle: white hair lines
    sp=N('ShaderNodeSeparateXYZ'); ge=N('ShaderNodeNewGeometry'); L(ge.outputs['Position'],sp.inputs[0]); lo=N('ShaderNodeMapRange'); L(sp.outputs[2],lo.inputs[0]); lo.inputs[1].default_value=-.05; lo.inputs[2].default_value=-.75; lo.inputs[3].default_value=0; lo.inputs[4].default_value=.55
    pa=N('ShaderNodeMapRange'); L(n2.outputs[0],pa.inputs[0]); pa.inputs[1].default_value=.60; pa.inputs[2].default_value=.80; pa.inputs[4].default_value=P.get('frost',.16)
    ck=N('ShaderNodeMapRange'); L(vo.outputs[0],ck.inputs[0]); ck.inputs[1].default_value=.006; ck.inputs[2].default_value=.0; ck.inputs[4].default_value=P.get('ck',.35)
    ad=N('ShaderNodeMath',operation='ADD'); L(lo.outputs[0],ad.inputs[0]); L(pa.outputs[0],ad.inputs[1]); a2=N('ShaderNodeMath',operation='MAXIMUM'); L(ad.outputs[0],a2.inputs[0]); L(ck.outputs[0],a2.inputs[1]); a3=N('ShaderNodeMath',operation='MINIMUM'); L(a2.outputs[0],a3.inputs[0]); a3.inputs[1].default_value=.88
    bv=N('ShaderNodeBevel',samples=6); bv.inputs[0].default_value=P.get('edge',.075); dt=N('ShaderNodeVectorMath',operation='DOT_PRODUCT'); L(bv.outputs[0],dt.inputs[0]); L(ge.outputs['True Normal'],dt.inputs[1]); em=N('ShaderNodeMapRange'); L(dt.outputs['Value'],em.inputs[0]); em.inputs[1].default_value=.985; em.inputs[2].default_value=.80; em.inputs[4].default_value=.80; e2=N('ShaderNodeMath',operation='MULTIPLY'); er=N('ShaderNodeMapRange'); L(n2.outputs[0],er.inputs[0]); er.inputs[1].default_value=.30; er.inputs[2].default_value=.62; L(em.outputs[0],e2.inputs[0]); L(er.outputs[0],e2.inputs[1]); a4=N('ShaderNodeMath',operation='MAXIMUM'); L(a2.outputs[0],a4.inputs[0]); L(e2.outputs[0],a4.inputs[1]); L(a4.outputs[0],a3.inputs[0])
    ms=N('ShaderNodeMixShader'); L(a3.outputs[0],ms.inputs[0]); L(gl.outputs[0],ms.inputs[1]); L(fr.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs['Surface'])
    ab=N('ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value=(*hexc(P.get('tint','#4fd0dc'))[:3],1); ab.inputs['Density'].default_value=P.get('dens',1.7); L(ab.outputs[0],out.inputs['Volume']); return a
def crack_mat():
    a,t,N,L=nodes('crk'); out=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent'); d=N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.92,.98,1,1); q=N('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=7; q.inputs['Detail'].default_value=6; r=N('ShaderNodeMapRange'); L(q.outputs[0],r.inputs[0]); r.inputs[1].default_value=.46; r.inputs[2].default_value=.68; r.inputs[4].default_value=.65; ms=N('ShaderNodeMixShader'); L(r.outputs[0],ms.inputs[0]); L(tr.outputs[0],ms.inputs[1]); L(d.outputs[0],ms.inputs[2]); L(ms.outputs[0],out.inputs['Surface']); return a
def glow_mat(c,e): a,t,N,L=nodes('glw'); out=N('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); em.inputs[0].default_value=hexc(c); em.inputs[1].default_value=e; L(em.outputs[0],out.inputs[0]); return a
I,CK=ice_mat(),crack_mat(); GW=glow_mat(*P.get('glow',('#9ff6ff',9)))
for o in list(bpy.data.objects):
    if o.type!='MESH' or not o.data.materials: continue
    k=o.data.materials[0].name
    if k in('glac','glab','icea','iceb'):
        o.data.materials[0]=I
        if len(o.data.polygons)<400: b=o.modifiers.new('b','BEVEL'); b.width=.022; b.segments=3; b.limit_method='ANGLE'
    elif k=='bolt': o.data.materials[0]=CK; o.hide_render=False
    elif k=='lume': o.data.materials[0]=GW
for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
light('AREA',(-3.6,2.6,4.2),P.get('back',900),'#dff6ff',2.6,(0,0,.5)); light('AREA',(4.2,1.6,2.6),P.get('rim',420),'#7fd8ff',1.6,(0,0,.4)); light('AREA',(-3.2,-5,4.6),P.get('key',330),'#fff4e4',1.4,(0,0,.5))
# the light behind the wall: seen only through it
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=P.get('csize',3.6)); me=bpy.data.meshes.new('card'); bm.to_mesh(me); cd=link(bpy.data.objects.new('card',me)); cd.location=P.get('cpos',(0,2.6,.3)); cd.rotation_euler=(V(P['cto'])-V(cd.location)).to_track_quat('Z','Y').to_euler() if 'cto' in P else (math.radians(90),0,0); cd.visible_camera=False; cd.visible_shadow=False
a,t_,N,L=nodes('card'); out=N('ShaderNodeOutputMaterial'); em=N('ShaderNodeEmission'); em.inputs[1].default_value=P.get('card',1.25); co=N('ShaderNodeTexCoord'); vl=N('ShaderNodeVectorMath',operation='LENGTH'); L(co.outputs['Object'],vl.inputs[0]); rp=N('ShaderNodeValToRGB'); mr=N('ShaderNodeMapRange'); L(vl.outputs['Value'],mr.inputs[0]); mr.inputs[2].default_value=P.get('spread',2.5); L(mr.outputs[0],rp.inputs[0]); L(rp.outputs[0],em.inputs[0]); L(em.outputs[0],out.inputs[0]); q=rp.color_ramp; q.elements[0].color=hexc(P.get('c0','#f4ffff')); q.elements[1].color=hexc('#04142e'); q.elements[1].position=1
for p_,c_ in ((.22,P.get('c1','#8ff0ee')),(.45,P.get('c2','#2b9fc4')),(.70,'#0c3c6c')): e=q.elements.new(p_); e.color=hexc(c_)
me.materials.append(a)
s=bpy.context.scene; w=bpy.data.worlds.new('w'); w.use_nodes=True; t=w.node_tree; bg=t.nodes.get('Background') or t.nodes.new('ShaderNodeBackground'); tc=t.nodes.new('ShaderNodeTexCoord'); sx=t.nodes.new('ShaderNodeSeparateXYZ'); cr=t.nodes.new('ShaderNodeValToRGB'); mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; t.links.new(tc.outputs['Generated'],sx.inputs[0]); t.links.new(sx.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],bg.inputs[0])
R=cr.color_ramp; R.elements[0].position=.0; R.elements[0].color=hexc('#030a1c'); R.elements[1].position=1; R.elements[1].color=hexc('#d6f4ff')
for p,c in ((.44,'#062040'),(.52,'#1d7fa6'),(.60,'#a8ecf6'),(.70,'#1a6c96'),(.84,'#0a2a50')): e=R.elements.new(p); e.color=hexc(c)
bg.inputs[1].default_value=P.get('world',.95); s.world=w
s.render.engine='CYCLES'; s.cycles.samples=sm; s.cycles.use_denoising=True; s.cycles.max_bounces=9; s.cycles.transmission_bounces=9; s.cycles.diffuse_bounces=1; s.cycles.glossy_bounces=3; s.cycles.transparent_max_bounces=6; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.06; s.cycles.caustics_refractive=True; s.cycles.sample_clamp_indirect=6; s.render.resolution_x=s.render.resolution_y=px; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.filepath=f'./b-{n}.png'; bpy.ops.render.render(write_still=True)
