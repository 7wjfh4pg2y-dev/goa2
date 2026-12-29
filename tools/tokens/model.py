import sys; from lib import *
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def mats():
    g={}; RING[0]=mat('ring','#5a3a22')
    g['skin']=mat('skin','#2f9be0',edge='#a6e4ff',cav='#0d2f6e',rough=.42,scale=13,col2='#1b63b8',axis=2,a0=-.6,a1=.5,kind='scales',coat=.12,sss=.08)
    g['jaw']=mat('jaw','#5fc0ee',edge='#d2f4ff',cav='#12407c',rough=.45,scale=13,kind='scales',sss=.08)
    g['spot']=mat('spot','#3b1a86',rough=.4)
    g['horn']=mat('horn','#d9bd86',edge='#fff3d0',cav='#6b4526',rough=.5,bump=.15,scale=9,var=.35)
    g['tooth']=mat('tooth','#fff8e2',cav='#c79a62',rough=.3,coat=.4)
    g['steel']=mat('steel','#8b97ad',edge='#f4f8ff',cav='#1c2436',rough=.3,metal=.55,bump=.08,scale=7)
    g['helm']=mat('helm','#3a2f78',cav='#07050f')
    g['bone']=mat('bone','#2b2a58'); g['pupil']=mat('pupil','#1a0510')
    g['leather']=mat('leather','#8a3f1f',edge='#e0905a',cav='#2c0f08',rough=.6,bump=.25,scale=22)
    g['brass']=mat('brass','#e8a83a',edge='#fff0b0',cav='#5c3208',rough=.28,metal=.7)
    g['lens']=mat('lens','#ffe23a',col2='#ff9a18',axis=2,a0=-.16,a1=.06,rough=.5,emit=.95)
    g['purple']=mat('purple','#7a35c8',edge='#d6a8ff',cav='#220a4a',rough=.3,coat=.5)
    g['wing']=mat('wing','#d8202a',edge='#ff8a68',cav='#5c0614',rough=.5,var=.4,bump=.12,scale=8)
    g['maw']=mat('maw','#7a0c12',rough=.4); g['tongue']=mat('tongue','#e2584e',rough=.3,coat=.5)
    g['fire']=fire(); g['glow']=fire('glow',1.2,'#fff0a0','#ff9a1a','#ff5a10')
    g['dark']=mat('dark','#141021',rough=.5)
    return g
def cone(name,p,d,l,r,mt,bend=(0,0,0),n=12,seg=12,ridge=None):
    p,d,b=V(p),V(d).normalized(),V(bend); return tube(name,[p-d*l*.12,p+d*l*.45+b*.25,p+d*l+b],[r,r*.92,r*.62,r*.28,.004],mt,n=n,seg=seg,ridge=ridge)
def head(g,openj=.42,horn=1.0,fireball=False,lean=0):
    """Pyro's head: faces -Y, up +Z; returns everything parented to one empty"""
    O=[]; add=O.append
    sk=[((0,.12,.22),(.70,.74,.58)),((0,-.50,.02),(.50,.62,.33)),((0,-.98,.02),(.42,.32,.30)),((.2,-1.12,.14),.16),((-.2,-1.12,.14),.16),((.50,-.12,-.10),(.32,.48,.32)),((-.50,-.12,-.10),(.32,.48,.32)),((.3,-.42,.30),(.24,.3,.2)),((-.3,-.42,.30),(.24,.3,.2)),((0,-.9,.24),(.2,.28,.12)),((.42,-.42,-.10),(.26,.44,.24)),((-.42,-.42,-.10),(.26,.44,.24)),((.34,-.72,-.10),(.16,.42,.13)),((-.34,-.72,-.10),(.16,.42,.13))]
    s=blob('skull',sk,g['skin'],vox=.028,smooth=16); B=bake(s); add(s)
    piv=V((0,.02,-.22)); R=M.Translation(piv)@M.Rotation(openj,4,'X')@M.Translation(-piv)
    jw=[((0,-.35,-.40),(.44,.55,.16)),((0,-.82,-.40),(.36,.30,.15)),((0,-.98,-.42),(.24,.18,.15)),((.36,-.05,-.32),(.2,.3,.2)),((-.36,-.05,-.32),(.2,.3,.2))]
    j=blob('jaw',jw,g['jaw'],vox=.028,smooth=14); j.matrix_world=R; bake(j); add(j)
    m=blob('maw',[((0,-.30,-.24),(.40,.55,.16)),((0,-.05,-.3),(.36,.3,.26))],g['glow' if fireball else 'maw'],vox=.05); add(m)
    t=blob('tongue',[((0,-.35,-.27),(.2,.45,.07)),((0,-.72,-.27),(.15,.2,.05))],g['tongue'],vox=.03); t.matrix_world=R; add(t)
    # teeth
    for sgn in (1,-1):
        for y,l,r,x in ((-1.15,.21,.075,.12),(-1.03,.30,.085,.29),(-.84,.15,.055,.37),(-.68,.20,.06,.41),(-.52,.14,.05,.43),(-.38,.12,.045,.44)):
            add(cone('tu',(sgn*x,y,-.17),(sgn*.05,-.08,-1),l,r,g['tooth'],bend=(0,.05,0)))
        for y,l,r,x in ((-1.03,.17,.06,.1),(-.93,.24,.07,.25),(-.74,.14,.05,.33),(-.57,.16,.05,.37),(-.40,.12,.045,.39)):
            o=cone('tl',(sgn*x,y,-.29),(0,-.05,1),l,r,g['tooth']); o.matrix_world=R; add(o)
    for sgn in (1,-1):
        n=obj('nos',(lambda bm:(ell(bm,(sgn*.17,-1.235,.16),(.055,.04,.035),(0,0,sgn*25)),bm)[1])(bmesh.new()),g['dark']); add(n)
    # spots
    random.seed(4)
    for k in range(26):
        x=random.uniform(-.36,.36); y=random.uniform(-1.22,-.62); h=B.ray_cast(V((x,y,1.5)),V((0,0,-1)))
        if h[0] and abs(x)>.1 and abs(abs(x)-.17)+abs(y+1.23)>.13:
            r=random.uniform(.034,.062); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1,matrix=M.Translation(h[0])@h[1].to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((r,r*1.15,.012,1))); add(obj('sp',bm,g['spot']))
    for sgn in (1,-1):
        for y,z,r in ((-.38,-.10,.062),(-.24,-.24,.05),(-.12,-.08,.055),(-.55,-.02,.045),(-.90,.06,.055),(-1.0,-.06,.045),(-.80,-.05,.04)):
            h=B.ray_cast(V((sgn*2,y,z)),V((-sgn,0,0)))
            if h[0]: bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=1,matrix=M.Translation(h[0])@h[1].to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((r,r,.012,1))); add(obj('sp',bm,g['spot']))
    for x,z,r in ((.33,.17,.05),(-.34,.10,.055),(.30,.03,.042),(-.27,.24,.042),(.05,.05,.036),(-.09,.0,.045),(.12,-.06,.04),(-.24,-.07,.04),(.40,-.03,.038)):
        h=B.ray_cast(V((x,-3,z)),V((0,1,0)))
        if h[0] and h[0].y<-.9: bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=14,v_segments=8,radius=1,matrix=M.Translation(h[0])@h[1].to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((r,r*1.1,.014,1))); add(obj('sp',bm,g['spot']))
    # nose horn
    add(tube('rhino',[(0,-.80,.16),(0,-.95,.46),(0,-1.06,.82),(0,-.98,1.20)],[.22,.19,.14,.07,.006],g['horn'],n=44,ridge=(5,.08)))
    # helmet: a dome cut on a slant, a rolled rim, a crown rib
    bm=bmesh.new(); ell(bm,(0,.16,.27),(.74,.80,.56),u=48,v=32)
    kill=[v for v in bm.verts if v.co.z<.20+.34*max(0,-(v.co.y+.12))+(-.22)*max(0,v.co.y)]; bmesh.ops.delete(bm,geom=kill,context='VERTS')
    h=obj('helm',bm,g['helm']); so=h.modifiers.new('s','SOLIDIFY'); so.thickness=.05; so.offset=1; add(h)
    rim=[]
    for k in range(41):
        a=2*math.pi*k/40; x,y=math.sin(a)*.79,.16-math.cos(a)*.83; z=.20+.34*max(0,-(y+.12))+(-.22)*max(0,y); q=max(0,1-((z-.27)/.7)**2)**.5; rim.append((x*q*1.0,.16+(y-.16)*q,z))
    add(tube('strap',rim,[.085,.085],g['leather'],n=120,seg=14,flat=1,cap=False))
    add(tube('rib',[(0,-.58,.54),(0,-.28,.77),(0,.16,.85),(0,.58,.74),(0,.88,.42)],[.05,.06,.06,.05],g['steel'],n=30))
    for sgn in (1,-1):   # studs on the strap, buckle
        for a in (62,118,140): 
            i=round(a/9); p=V(rim[i]) if sgn>0 else V(rim[40-i]); bm=bmesh.new(); ell(bm,p+V((p.x,p.y-.16,0)).normalized()*.085,.034,u=12,v=8); add(obj('st',bm,g['brass']))
        p=V(rim[10] if sgn>0 else rim[30]); add(rbox('bk',p+V((sgn*.075,0,0)),(.05,.2,.23),g['brass'],bev=.02)); add(rbox('bk2',p+V((sgn*.095,0,0)),(.05,.1,.12),g['leather'],bev=.015))
    # goggles: chunky steel housings, slab yellow lenses, set at an angry slant
    for sgn in (1,-1):
        T=M.Translation((sgn*.385,-.60,.36))@M.Rotation(math.radians(sgn*30),4,'Z')@M.Rotation(math.radians(-16),4,'X')@M.Rotation(math.radians(sgn*-19),4,'Y')@M.Scale(1.14,4)
        for nm,c,sz,mt,bv in (('g1',(0,.06,0),(.64,.28,.46),'steel',.07),('g2',(0,-.07,0),(.55,.10,.37),'dark',.05),('g3',(0,-.10,0),(.47,.08,.29),'lens',.05),('g4',(0,-.09,.205),(.66,.17,.10),'steel',.03)):
            o=rbox(nm,(0,0,0),sz,g[mt],bev=bv,seg=4); o.matrix_world=T@M.Translation(c); add(o)
        o=obj('pu',(lambda bm:(ell(bm,(-sgn*.05,-.135,-.01),(.052,.02,.145)),bm)[1])(bmesh.new()),g['pupil']); o.matrix_world=T; add(o)
        for dx in (-.235,.235):
            for dz in (-.15,): bm=bmesh.new(); ell(bm,(dx,-.075,dz),.026,u=10,v=8); o=obj('rv',bm,g['brass']); o.matrix_world=T; add(o)
    add(rbox('bridge',(0,-.70,.40),(.24,.12,.13),g['brass'],bev=.03,rot=(-16,0,0)))
    # the horns: one whole, one snapped off  (x<0 = whole)
    k=horn
    add(tube('hornL',[(-.46,.08,.62),(-.74+lean,.14,.98*k),(-.82+lean*1.5,.26,1.38*k),(-.60+lean,.42,1.80*k)],[.25,.235,.18,.10,.008],g['horn'],n=80,seg=24,ridge=(8,.06)))
    add(tube('hornR',[(.46,.08,.62),(.70-lean,.13,.92),(.82-lean*1.5,.18,1.18)],[.25,.24,.215],g['horn'],n=40,seg=24,ridge=(3.4,.06)))
    bm=bmesh.new(); ell(bm,(.823-lean*1.5,.182,1.185),(.195,.195,.045),(-8,24,0)); add(obj('brk',bm,g['leather']))
    for sgn in (1,-1): add(tube('col',[(sgn*.40,.07,.56),(sgn*.56,.10,.76)],[.31,.29],g['steel'],n=8,seg=24))
    # spikes: a ruff round the back of the jaw
    for sgn in (1,-1):
        for i,(y,z,a,l) in enumerate(((.20,.02,12,.42),(.12,-.16,-8,.50),(.05,-.33,-28,.46),(.0,-.48,-50,.38),(.32,-.08,0,.40),(.26,-.30,-24,.40))):
            a=math.radians(a); d=V((sgn*math.cos(a),.45,math.sin(a))); add(cone('spk',(sgn*(.66-.10*i%.2),y,z),d,l*1.25,.115,g['purple'],bend=(0,.08,.03)))
    e=bpy.data.objects.new('head',None); link(e); bpy.context.view_layer.update(); parent(O,e); return e
def flame(g,pts,rad,seed=1,n=12,licks=8,ln=.5,curl=.3):
    """a core with tapering, curling licks peeling off it, melted together"""
    random.seed(seed); P=spline(pts,n); E=[(p,lerp1(rad,i/n)) for i,p in enumerate(P)]
    for k in range(licks):
        i=random.randint(n//4,n-1); d=(P[i+1]-P[i]).normalized(); r=lerp1(rad,i/n); s=V((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))); s=(s-d*s.dot(d)).normalized(); p=P[i]+s*r*.55; c=random.choice((-1,1))*curl; m=9
        for q in range(m): f=q/m; E.append((p+d*ln*f+s*ln*(.45*f+c*math.sin(f*3.2)*.35),max(.022,r*.62*(1-f)**.9)))
    return blob('flame',E,g['fire'],vox=.022,smooth=3)
def wing(g,sgn,root,elbow,tips,fr=(.06,.014),bone=.07,skinback=None,scal=.24,sag=.05,claw=True):
    f=lambda p:V((p[0]*sgn,p[1],p[2])); O=[]
    R,E=f(root),f(elbow); F=[]
    for t in tips:
        t=f(t) if not isinstance(t,tuple) or len(t)==3 else t; mid=E.lerp(t,.5)+(V((0,0,1)) if False else V((0,0,0))); F.append([E,mid,t])
    fs=F+([[E,E.lerp(R,.5),R]] if skinback is None else [[E,E.lerp(f(skinback),.5),f(skinback)]])
    O.append(sheet('skin',fs,g['wing'],scal=scal,sag=sag*sgn))
    for i,a in enumerate(F): O.append(tube('fin',a,[fr[0],fr[0]*.8,fr[1]],g['bone'],n=14,seg=10))
    O.append(tube('arm',[R,R.lerp(E,.5)+V((0,0,.02)),E],[bone,bone*1.25,bone*1.1],g['bone'],n=14,seg=14)); bm=bmesh.new(); ell(bm,E,bone*1.5); O.append(obj('jt',bm,g['brass']))
    return O
