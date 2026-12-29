from model import *
KEY=(-4.5,-4.5,6.5)
def dome(name,c,r,cutf,mt,th=.05):
    bm=bmesh.new(); ell(bm,c,r,u=56,v=36); bmesh.ops.delete(bm,geom=[v for v in bm.verts if cutf(v.co)],context='VERTS'); h=obj(name,bm,mt); s=h.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=1; return h
def spot(B,o,d,r,mt):
    h=B.ray_cast(V(o),V(d))
    if h[0]: bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=8,radius=1,matrix=M.Translation(h[0])@h[1].to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((r,r*1.25,.012,1))); return obj('sp',bm,mt)
def go(g):
    O=[]; add=O.append
    sk=[((0,.22,.26),(.46,.58,.40)),((0,-.35,.16),(.38,.60,.27)),((0,-.85,.12),(.30,.55,.20)),((0,-1.28,.13),(.255,.32,.185)),((0,-1.5,.10),(.2,.16,.15)),((0,-.75,.26),(.13,.75,.10),(-7,0,0))]
    for s in (1,-1): sk+=[((s*.27,-.28,.38),(.13,.46,.10),(14,0,0)),((s*.15,-1.40,.26),(.095,.17,.075),(20,0,0)),((s*.34,.06,-.02),(.18,.42,.26)),((s*.27,-.62,.0),(.10,.62,.08)),((s*.38,.36,-.12),(.13,.24,.17))]
    s=blob('skull',sk,g['skin'],vox=.024,smooth=6); B=bake(s); add(s)
    op=.66; piv=V((0,.20,-.14)); R=M.Translation(piv)@M.Rotation(op,4,'X')@M.Translation(-piv)
    j=blob('jaw',[((0,-.30,-.27),(.30,.62,.12)),((0,-.85,-.27),(.225,.50,.10)),((0,-1.24,-.26),(.18,.22,.115)),((.29,.12,-.18),(.13,.32,.17)),((-.29,.12,-.18),(.13,.32,.17))],g['jaw'],vox=.024,smooth=6); j.matrix_world=R; bake(j); add(j)
    add(blob('maw',[((0,-.35,-.14),(.26,.62,.13)),((0,.05,-.2),(.27,.3,.24))],g['maw'],vox=.045))
    t=tube('tongue',[(0,.0,-.2),(0,-.45,-.15),(0,-.85,-.10),(0,-1.1,-.02)],[.15,.14,.10,.02],g['tongue'],n=24,flat=.45); t.matrix_world=R; add(t)
    for q in (1,-1):
        for y,l,r,x in ((-1.52,.20,.055,.10),(-1.40,.52,.10,.19),(-1.20,.22,.06,.23),(-1.02,.34,.075,.25),(-.84,.20,.06,.265),(-.66,.28,.068,.28),(-.48,.17,.055,.295),(-.32,.20,.055,.305),(-.17,.12,.045,.31)): add(cone('tu',(q*x,y,.02),(q*.04,.16,-1),l,r,g['tooth'],bend=(0,.10*l/.3,0)))
        for y,l,r,x in ((-1.36,.17,.05,.08),(-1.24,.46,.09,.15),(-1.03,.20,.055,.19),(-.84,.30,.066,.21),(-.64,.18,.055,.225),(-.46,.24,.058,.24),(-.28,.14,.05,.25)): o=cone('tl',(q*x,y,-.20),(q*.03,.14,1),l,r,g['tooth'],bend=(0,.09*l/.3,0)); o.matrix_world=R; add(o)
        for y,l in ((-1.22,.34),(-1.0,.24),(-.76,.18)): o=cone('chin',(q*.09,y,-.35),(0,.75,-1),l,.07,g['purple'],bend=(0,.05,0)); o.matrix_world=R; add(o)
    for x,y,z,r in ((-3,-1.30,.13,.045),(-3,-1.17,.21,.052),(-3,-1.10,.08,.036),(-3,-.97,.18,.044),(-3,-.86,.09,.034),(-3,-.76,.19,.036),(-3,-1.02,.29,.03),(-3,.08,-.10,.05),(-3,.2,-.02,.038),(-3,-.06,.0,.036)):
        o=spot(B,(x,y,z),(1,0,0),r,g['spot']); 
        if o: add(o)
    n=obj('nos',(lambda bm:(ell(bm,(-.215,-1.48,.265),(.035,.075,.03),(35,0,0)),bm)[1])(bmesh.new()),g['dark']); add(n)
    # a nose horn like a blade
    add(tube('rhino',[(0,-.98,.24),(0,-1.14,.55),(0,-1.18,.92),(0,-1.0,1.32)],[.19,.165,.10,.008],g['horn'],n=60,ridge=(6,.05)))
    # helmet: low, swept back to a point
    add(dome('helm',(0,.30,.32),(.56,.78,.50),lambda c:c.z<.30-.26*max(0,c.y-.1)+.30*max(0,-(c.y+.05)),g['helm']))
    for i,(y,z,l) in enumerate(((-.12,.70,.26),(.12,.78,.34),(.38,.80,.40),(.64,.72,.38),(.86,.56,.32))): add(cone('fin',(0,y,z),(0,.95,.62),l,.13,g['steel'],bend=(0,.05,-.02)))
    rim=[(-.44,-.20,.16),(-.55,.02,.17),(-.58,.35,.18),(-.46,.80,.12),(-.2,1.04,.05)]; add(tube('strap',rim,[.07,.075,.07,.06],g['leather'],n=50,seg=14))
    P=spline(rim,20)
    for i in (5,14): bm=bmesh.new(); ell(bm,P[i]+V((-.07,0,0)),.032,u=12,v=8); add(obj('st',bm,g['brass']))
    add(rbox('bk',P[10]+V((-.055,0,0)),(.05,.17,.21),g['brass'],bev=.02,rot=(8,0,0))); add(rbox('bk2',P[10]+V((-.075,0,0)),(.05,.08,.11),g['leather'],bev=.012,rot=(8,0,0)))
    # visor: long, narrow, raked down to the snout
    for q in (-1,1):
        T=M.Translation((q*.37,-.40,.35))@M.Rotation(math.radians(q*68),4,'Z')@M.Rotation(math.radians(q*-22),4,'Y')
        for nm,c,sz,mt,bv in (('g1',(0,.05,0),(.78,.22,.36),'steel',.05),('g2',(0,-.055,-.015),(.68,.08,.27),'dark',.03),('g3',(0,-.08,-.02),(.61,.07,.20),'lens',.03),('g4',(q*.03,-.10,.155),(.88,.17,.09),'steel',.025)): o=rbox(nm,(0,0,0),sz,g[mt],bev=bv,seg=4); o.matrix_world=T@M.Translation(c); add(o)
        o=obj('pu',(lambda bm:(ell(bm,(-q*.08,-.115,-.02),(.036,.015,.105)),bm)[1])(bmesh.new()),g['pupil']); o.matrix_world=T; add(o)
    # horns raked back; the far one is the snapped one
    add(tube('hornL',[(-.36,.22,.62),(-.62,.42,.92),(-.74,.86,1.16),(-.66,1.38,1.20),(-.5,1.86,1.46)],[.20,.185,.145,.085,.006],g['horn'],n=100,seg=24,ridge=(11,.06)))
    add(tube('hornR',[(.36,.18,.62),(.60,.24,.94),(.70,.36,1.24)],[.20,.19,.17],g['horn'],n=40,seg=24,ridge=(4,.06))); bm=bmesh.new(); ell(bm,(.703,.364,1.25),(.155,.155,.035),(-20,14,0)); add(obj('brk',bm,g['leather']))
    add(tube('col',[(-.32,.18,.54),(-.48,.28,.74)],[.25,.235],g['steel'],n=8,seg=24)); add(tube('col',[(.32,.16,.54),(.47,.20,.74)],[.25,.235],g['steel'],n=8,seg=24))
    # mane: long blades raked back in three rows
    random.seed(9)
    for q in (-1,1):
        for row,(y0,L,r) in enumerate(((.30,.62,.085),(.52,.86,.10),(.78,1.0,.11))):
            for i in range(5):
                a=math.radians(20-26*i-6*row); add(cone('spk',(q*(.40-.05*row),y0,.02+.02*row+math.sin(a)*.30),(q*.42*math.cos(a),1.0,math.sin(a)*.95),L*(1-.10*abs(i-1.6))*random.uniform(.88,1.12),r,g['purple'],bend=(0,.08,.12),n=16))
    e=bpy.data.objects.new('hd',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.rotation_euler=(math.radians(-17),0,0)
    blob('neck',[((0,.62,-.12),(.32,.46,.36)),((0,.86,-.52),(.33,.44,.42)),((0,.98,-.95),(.37,.46,.46)),((0,1.12,-1.5),(.42,.5,.6)),((0,1.3,-2.1),(.5,.6,.6))],g['skin'],vox=.03)
    for i in range(8): f=i/7; blob('belly',[((0,.42+.46*f,-.36-f*1.5),(.25+.08*f,.17,.115),(18-30*f,0,0))],g['horn'],vox=.02,smooth=2)
    wing(g,1,(.5,1.2,-.9),(1.0,1.25,.35),[(1.0,.55,2.2),(1.0,1.55,2.0),(1.0,2.2,1.3),(1.0,2.3,.3)],bone=.08,fr=(.055,.012),skinback=(.6,1.6,-1.3),sag=.03)
    # fire: a jet that rips forward, then boils upward
    flame(g,[(0,-.55,-.18),(0,-1.0,-.30),(0,-1.42,-.38),(0,-1.78,-.26),(0,-1.92,.02)],[.06,.10,.16,.17,.06],seed=21,licks=20,ln=.55,curl=.75)
    c=camera((-9,-3.3,-.3),(0,-.30,.30),(0,.12,1),4.5)
