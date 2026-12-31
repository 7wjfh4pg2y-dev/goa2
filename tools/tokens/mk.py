"""markers: round badges. poison (Tigerclaw) and bounty (Bain). faces -y, z up; everything inside a circle of 1.9"""
from nbust import *
from tur import gear,lathe,ball,along
from scrap import rivet
from model import cone
TAU=2*math.pi
def km(g):
    nm(g)
    for n,c in dict(venom='#40d020',venlit='#a0ff50',flask='#1a4a40',corkz='#a87040',ropez='#c89860',paper='#ead8a8',plank='#6a3428',bladez='#a0b0c8',wrapz='#d8ccb0',ruby='#d02030',sackz='#b08048',boltz='#2a50c0',stonez='#7a8a90',heartz='#e83028',feltz='#7a1428',hatz='#c02034',coatz='#8a1830',bandz='#2a2030',lensz='#f4fbff',oakz='#a85a2c',shadz='#2a1c34').items(): g[n]=mat(n,c)
    g['steelz']=mat('steelz','#8a94a8')
def cam(g,s=4.7): camera((0,-8,0),(0,0,0),(0,0,1),s)
def ropering(g,z,r,T,n=26,th=.075,y=0):
    for i in range(n): a=TAU*i/n; d=.30; tube('rp',[V((r*math.cos(a-d*.5),y+r*math.sin(a-d*.5),z-.045)),V((r*math.cos(a+d*.5),y+r*math.sin(a+d*.5),z+.045))],[th*.7,th,th*.7],g['ropez'],n=6,seg=8).matrix_world=T
def text(g,s,size,T,mt='inkz',dep=.012):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=text.f if hasattr(text,'f') else bpy.data.fonts.load('../../src/lib/fonts/modesto_poster.woff'); c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=dep; c.resolution_u=6
    o=link(bpy.data.objects.new('t',c)); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(g[mt]); o=link(bpy.data.objects.new('ik',me)); o.matrix_world=T@M.Rotation(math.radians(90),4,'X'); return o
def tag(g,p,a,w,h,mark,T=None,mt='paper'):
    F=(T or M.Identity(4))@M.Translation(V(p))@Rm(a,'Y')
    def f():
        plate(g,mt,[(-w,-h,0),(-w,h*.62,0),(-w*.5,h,0),(w*.5,h,0),(w,h*.62,0),(w,-h,0)],dep=.05,bev=.012); rivet(g,0,h*.70,-.03,.05,'goldz',10); mark()
    moved(F,f)
def claws(g,s,r=.055,mt='inkz',y=-.03):
    for i,x in enumerate((-.34,0,.34)): tube('ik',[V(((x+.16)*s,y,.55*s)),V(((x+.02)*s,y,.05*s)),V(((x-.14)*s,y,-.55*s))],[r*.2,r,r*.15],g[mt],n=18,seg=8)
def drop(g,x,z,r,y,T=None,mt='venom'): o=lathe('dr',[(-r*math.cos(t),r*math.sin(t)) for t in [math.pi*i/16 for i in range(11)]]+[(r*1.25,r*.42),(r*2.0,r*.12),(r*2.5,.004)],g[mt],20); o.matrix_world=(T or M.Identity(4))@M.Translation(V((x,y,z))); return o
def discz(g,c,r,d,mt,T=None,n=40): 
    o=lathe('ds',[(-d,r*.94),(-d*.6,r),(d*.6,r),(d,r*.94)],g[mt],n); o.matrix_world=(T or M.Identity(4))@M.Translation(V(c))@Rm(90,'X'); return o
def coin(g,c,r,yaw=0,pit=0,T=None):
    F=(T or M.Identity(4))@M.Translation(V(c))@Rm(yaw,'Z')@Rm(pit,'X')
    discz(g,(0,0,0),r,r*.13,'goldz',F); discz(g,(0,-r*.10,0),r*.76,r*.06,'goldd',F); gear('ge',F@M.Translation(V((0,-r*.17,0)))@Rm(90,'X'),r*.55,g['goldz'],9,0,r*.08)
def bolt(g,p,d,L,r=.055,head=False,fl=.24,mt='boltz'):
    p,d=V(p),V(d).normalized(); q=p+d*L; tube('bs',[p-d*.1,q],[r,r],g['bladez'],n=4,seg=12); s=V((d.z,0,-d.x)).normalized(); u=d.cross(s)
    for w,e in((s,1),(s,-1),(u,-1)): hullp(g,[tuple(q-d*k*L+w*e*(r+m)+x*V((.012,.012,0))) for k,m in((.44,0),(.34,fl),(.02,fl*1.05),(.08,0)) for x in(-1,1)],mt,'pl')
    for k in(.48,.02): tube('bs',[q-d*L*k-d*.03,q-d*L*k+d*.03],[r*1.6]*2,g['goldz'],n=3,seg=12)
# ---------- poison
def bottle(g,tagged=True):
    km(g); T=M.Translation(V((.10,0,-.10)))@Rm(16,'Y')@M.Scale(1.0,4)
    lathe('fl',[(-1.62,.02),(-1.60,.62),(-1.50,.86),(-1.20,1.00),(-.30,1.00),(.05,.96)],g['venom'],56,mtx=T,cap=False); lathe('fl',[(.05,.955),(.35,.86),(.60,.62),(.74,.45),(.80,.42),(1.12,.42)],g['flask'],56,mtx=T,cap=False)
    lathe('lip',[(1.10,.42),(1.12,.55),(1.27,.57),(1.31,.46)],g['flask'],48,mtx=T); lathe('ck',[(1.28,.37),(1.60,.42),(1.66,.38)],g['corkz'],40,mtx=T); tube('sf',[(.98*math.cos(a),.98*math.sin(a),.05) for a in [math.pi*(1+i/16) for i in range(17)]],[.035]*3,g['venlit'],n=40,seg=8).matrix_world=T
    for x,z,r in((-.72,-.30,.075),(.74,-.62,.09),(.66,-1.18,.06),(-.66,-1.24,.10),(-.82,-.80,.05),(.80,-.20,.05),(.36,-1.42,.05),(-.30,-1.45,.06)): ball('bb',(x,-math.sqrt(max(0,1.0-x*x))-.0,z),r,g['venlit']).matrix_world=T
    skull(g,T@M.Translation(V((.06,-.62,-.50)))@M.Scale(.98,4)); [ropering(g,z,.47,T,th=.075) for z in(.70,.83,.96)]
    if tagged: tube('st',[V((-.40,-.30,.80)),V((-.75,-.62,.58)),V((-1.02,-.80,.36))],[.035]*3,g['ropez'],n=20,seg=8).matrix_world=T
    if tagged: tag(g,(-1.16,-.95,-.22),13,.36,.60,lambda:claws(g,.62,.075),T)
    cam(g,4.55)
def dagger(g):
    km(g); T=Rm(-40,'Y')@M.Translation(V((-.06,0,.10)))@M.Diagonal((1.55,1.3,1.06,1))
    out=[(-.24,.42),(-.30,-.10),(-.27,-.62),(-.10,-1.14),(.20,-1.56),(.56,-1.86),(.44,-1.42),(.36,-.96),(.33,-.50),(.30,-.05),(.27,.42)]
    plate(g,'bladez',[(x,z,-.06) for x,z in out],dep=.12,bev=.045,T=T); plate(g,'steelz',[(-.05,.36,-.12),(-.08,-.40,-.12),(.06,-1.02,-.12),(.12,-1.02,-.12),(.08,-.40,-.12),(.08,.36,-.12)],dep=.05,bev=.012,T=T)
    E=chainE([(.50,-.02,-1.78),(.18,-.02,-1.34),(.04,-.02,-.86),(.03,-.02,-.42),(.02,-.02,-.20)],[.07,.20,.29,.30,.20],n=10,sq=(1,.45,1))+[((-.20,-.03,-.16),(.10,.10,.13)),((.20,-.03,-.10),(.10,.10,.16)),((.02,-.03,-.06),(.08,.10,.10))]
    B_(g,E,'venom',vox=.020,sm=3,T=T)
    for x,z,r in((-.05,-.55,.07),(.12,-.80,.05),(-.12,-.86,.045),(.18,-.42,.045),(.12,-1.18,.05)): ball('bb',(x,-.17,z),r,g['venlit'],).matrix_world=T
    B_(g,[((0,0,.50),(.62,.16,.13)),((.60,0,.62),(.15,.15,.17)),((-.60,0,.38),(.15,.15,.17)),((0,-.05,.50),(.22,.20,.20))],'goldz',vox=.020,T=T); ball('rb',(0,-.22,.50),(.13,.08,.13),g['ruby']).matrix_world=T
    tube('gp',[(0,0,.58),(0,0,1.40)],[.145,.17,.145],g['cloakz'],n=10,seg=18).matrix_world=T
    for i in range(6): z=.70+.125*i; tube('wr',[(.19*math.cos(a),.19*math.sin(a),z+.045*math.cos(a)) for a in [TAU*k/16 for k in range(17)]],[.060]*3,g['wrapz'],n=34,seg=8).matrix_world=T
    tube('pm',[(.20*math.cos(a),0,1.62+.20*math.sin(a)) for a in [TAU*k/20 for k in range(21)]],[.075]*3,g['goldz'],n=44,seg=12).matrix_world=T
    tube('tl',[V((.10,-.02,1.62)),V((.42,-.10,1.50)),V((.66,-.05,1.22)),V((.98,-.10,1.08))],[.07,.13,.12,.02],g['redz'],n=30,seg=10,flat=.4).matrix_world=T
    # what falls from the point, in the open
    P=T@V((.56,-.05,-1.86)); [drop(g,P.x+dx,P.z+dz,r,-.15) for dx,dz,r in((-.02,-.02,.12),(.16,-.42,.085))]
    cam(g,4.9)
def catskull(g):
    km(g); T=M.Translation(V((0,0,-.02)))@M.Scale(1.0,4); K=Ink(g,T); b_=lambda E,m='bonez',v=.022,s=3: K.add(B_(g,E,m,vox=v,sm=s,T=T))
    b_([((0,.15,.46),(.80,.74,.58)),((0,-.35,.36),(.46,.42,.42)),((0,-.72,-.22),(.40,.36,.27)),((0,-.66,.10),(.21,.36,.28))]+two([((.23,-.80,-.32),(.25,.28,.22)),((.42,-.52,.50),(.33,.22,.14),(0,24,0)),((.70,-.30,.30),(.13,.20,.28),(0,14,0))])
        +chainE([(.34,-.66,-.26),(.62,-.50,-.22),(.86,-.24,-.06),(.92,.05,.16)],[.20,.21,.20,.18])+chainE([(-.34,-.66,-.26),(-.62,-.50,-.22),(-.86,-.24,-.06),(-.92,.05,.16)],[.20,.21,.20,.18]))
    b_(chainE([(-.80,-.10,-.16),(-.74,-.22,-.56),(-.50,-.48,-.98),(-.18,-.72,-1.16),(.18,-.72,-1.16),(.50,-.48,-.98),(.74,-.22,-.56),(.80,-.10,-.16)],[.20,.24,.25,.22,.22,.25,.24,.20])+[((0,-.74,-1.16),(.26,.20,.20))])
    B_(g,[((0,-.20,-.60),(.56,.34,.42))],'socket',vox=.035,T=T)
    for s in(-1,1):
        K.add(B_(g,[((s*.38,-.62,.17),(.235,.16,.27),(0,s*-20,0))],'socket',vox=.016,sm=2,T=T)); B_(g,[((s*.36,-.76,.10),(.15,.05,.10),(0,s*-26,0))],'glowz',vox=.010,sm=1,T=T); B_(g,[((s*.36,-.81,.10),(.030,.03,.105),(0,s*-8,0))],'darkz',vox=.010,sm=1,T=T)
        cone('tk',V((s*.25,-1.00,-.42)),V((s*.02,-.05,-1)),.80,.115,g['toothz'],bend=(s*.03,.10,0),n=16,seg=12).matrix_world=T; cone('tk',V((s*.27,-.80,-1.00)),V((s*.06,-.10,1)),.42,.080,g['toothz'],bend=(s*.05,0,0),n=14,seg=12).matrix_world=T
        for x in(.05,.13): cone('tl',V((s*x,-1.06,-.46)),V((0,-.02,-1)),.13,.036,g['toothz'],n=8,seg=8).matrix_world=T
        hullp(g,[(s*.01,-1.05,-.02),(s*.11,-1.0,.02),(s*.02,-1.06,-.16),(s*.01,-.86,-.02),(s*.09,-.86,-.10)],'socket','pl').matrix_world=T
        for P_,r in(([(.10,.62),(.22,.86),(.40,.94)],.013),([(.62,-.06),(.80,.00),(.94,.10)],.012),([(.30,-.12),(.44,-.20),(.60,-.20)],.012),([(.10,-.20),(.18,-.28),(.34,-.30)],.010)): K.line([(s*x,z) for x,z in P_],r,(.1,1,.7,.08),20)
        # brass ears bolted on
        plate(g,'goldz',[(s*.22,.90,-.05),(s*.80,1.46,.0),(s*.92,.52,.0)],dep=.16,bev=.05,T=T); plate(g,'goldd',[(s*.42,.90,-.13),(s*.74,1.24,-.09),(s*.79,.68,-.09)],dep=.06,bev=.015,T=T)
    K.line([(0,.95),(.02,.75),(-.02,.60)],.011); lathe('nk',[(.92,.26),(1.12,.24),(1.14,.32),(1.24,.32)],g['flask'],40,mtx=T); lathe('ck',[(1.22,.22),(1.50,.26),(1.54,.22)],g['corkz'],32,mtx=T); ropering(g,1.03,.28,T,18,.055)
    for x,z,l in((.27,-1.12,.10),(-.23,-1.16,.075)): drop(g,x,z-.16,l,-1.0,T)
    B_(g,chainE([(-.55,-.52,-1.02),(-.2,-.86,-1.18),(.2,-.86,-1.20),(.52,-.54,-1.02)],[.05,.09,.08,.05])+[((-.40,-.72,-1.24),(.06,.06,.16)),((.05,-.88,-1.34),(.07,.06,.20)),((.40,-.72,-1.22),(.05,.05,.13))],'venom',vox=.016,sm=3,T=T); cam(g,4.6)
# ---------- bounty
def parch(g,w,h,T,mt='paper',seed=3,curl=.55,top=.05,nt=0):
    """a sheet with torn edges, bellied, its foot rolling up"""
    r=random.Random(seed); nu,nv=44,60; ex=[r.uniform(-.03,.03) for _ in range(200)]; ex=[e*(1.9 if i%7==3 else .5) for i,e in enumerate(ex)]; bm=bmesh.new(); G=[]
    def Y(u,v): return -.10*math.cos(u*1.4)-.05*math.sin(v*5+u*2)
    for j in range(nv+1):
        v=j/nv; row=[]
        for i in range(nu+1):
            u=-1+2*i/nu; x=u*(w+(ex[j]+ex[j+70]*.7 if abs(u)>.94 else 0)); z=h*(1-2*v)+(ex[i+140]*1.0 if j in(0,) else 0)
            if nt and abs(u)>.93 and j in nt: x-=math.copysign(.10,u)
            y=Y(u,v); q=v-(1-curl*.30)
            if q>0: a=q/(curl*.30)*4.4; z0=h*(1-2*(1-curl*.30)); R_=.17; z=z0-R_*math.sin(a); y=Y(u,1-curl*.30)-R_*(1-math.cos(a))
            row.append(bm.verts.new((x,y,z)))
        G.append(row)
    for a,b in zip(G,G[1:]): [bm.faces.new((a[i],a[i+1],b[i+1],b[i])) for i in range(nu)]
    bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.02); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('pp',bm,g[mt]); o.matrix_world=T; return o
def poster(g):
    km(g); T=Rm(-6,'Y')@M.Translation(V((0,0,-.02))); parch(g,1.04,1.46,T,nt=(20,21,22,41)); text(g,'WANTED',.47,T@M.Translation(V((0,-.20,1.02))))
    tube('ik',[V((-.80,-.17,.76)),V((0,-.22,.76)),V((.80,-.17,.76))],[.012,.022,.012],g['inkz'],n=20,seg=6).matrix_world=T
    # whoever it is today: a hood, two eyes, no name
    F=T@M.Translation(V((0,-.19,-.03)))
    sm=lambda P,n=60:[(p.x,p.z) for p in spline([V((x,0,z)) for x,z in P+[P[0]]],n)][:-1]
    hd=sm([(-.86,-.74),(-.74,-.36),(-.40,-.16),(-.44,.16),(-.34,.48),(-.10,.70),(.06,.80),(.16,.66),(.36,.46),(.44,.16),(.40,-.16),(.74,-.36),(.86,-.74),(.40,-.76),(0,-.77),(-.40,-.76)]); plate(g,'cloakz',[(x,z,-.02) for x,z in hd],dep=.05,bev=.002,T=F)
    hl=sm([(-.26,-.16),(-.31,.12),(-.20,.36),(0,.47),(.20,.36),(.31,.12),(.26,-.16),(0,-.32)],40); plate(g,'inkz',[(x,z,-.05) for x,z in hl],dep=.03,bev=.002,T=F)
    for s in(-1,1): plate(g,'ruby',[(s*.05,.05,-.075),(s*.22,.15,-.075),(s*.20,.02,-.075),(s*.10,-.02,-.075)],dep=.02,bev=.002,T=F)
    coin(g,(-.66,-.52,-1.02),.30,18,-8,T); coin(g,(-.20,-.50,-1.16),.25,-10,-14,T)
    bolt(g,T@V((.12,-.22,.22)),(.84,-.80,.06),1.45,.075,fl=.27); hullp(g,[tuple(T@V((.12+q*math.cos(a),-.245,.22+q*math.sin(a)))) for a,q in((0,.15),(.9,.07),(1.7,.16),(2.6,.07),(3.4,.15),(4.3,.07),(5.0,.17),(5.7,.07))],'inkz','ik')
    for x,z in((-.84,1.30),(.86,1.28)): rivet(g,(T@V((x,0,z))).x,(T@V((x,0,z))).z,-.18,.085,'steelz',10)
    cam(g,4.9)
def sack(g):
    km(g); T=M.Translation(V((-.08,0,-.12)))@Rm(-5,'Y'); K=Ink(g,T); r=random.Random(4)
    K.add(B_(g,[((0,0,-.55),(1.16,.86,.90)),((-.55,-.10,-.90),(.70,.70,.55)),((.55,-.10,-.92),(.70,.70,.54)),((0,0,.05),(.88,.70,.66)),((0,0,.48),(.52,.46,.40))],'sackz',vox=.03,sm=4,T=T))
    E=[]
    for i in range(9): a=TAU*i/9+.2; E+=chainE([(.20*math.cos(a),.18*math.sin(a),.72),(.34*math.cos(a),.30*math.sin(a),1.02),(.62*math.cos(a),.44*math.sin(a),1.30+.08*math.sin(i*2.3))],[.17,.15,.10],n=8)
    K.add(B_(g,E,'sackz',vox=.022,sm=3,T=T)); [ropering(g,z,.42,T,24,.075) for z in(.66,.80)]; tube('st',[V((.30,-.36,.74)),V((.52,-.60,.40)),V((.40,-.78,.06)),V((.56,-.86,-.22))],[.05,.055,.05,.02],g['ropez'],n=30,seg=8).matrix_world=T
    for s in(-1,1):
        for P_ in([(.12,.52),(.20,.26),(.42,.02)],[(.28,.50),(.46,.30),(.70,.16)],[(.02,.50),(.04,.30),(.10,.14)]): K.line([(s*x,z) for x,z in P_],.020,(1,.8,.5,.1),20)
    # stamped with a target
    for q in(.62,.36): K.line([(q*math.cos(a),-.62+q*math.sin(a)) for a in [TAU*i/28 for i in range(29)]],.050 if q>.5 else .042,(1,1),90,mt='ruby')
    for P_ in([(0,.16),(0,-.34)],[(0,-.90),(0,-1.40)],[(-.86,-.62),(-.28,-.62)],[(.28,-.62),(.86,-.62)]): K.line([P_[0],((P_[0][0]+P_[1][0])/2,(P_[0][1]+P_[1][1])/2),P_[1]],.050,(1,1),30,mt='ruby')
    for c,q,y,p in(((-1.02,-.72,-1.18),.27,20,-20),((-.62,-.98,-1.42),.27,-15,-62),((1.06,-.70,-1.16),.27,-24,-16),((.68,-1.00,-1.40),.27,12,-58),((.05,-1.12,-1.50),.27,0,-66),((-1.22,-.60,-1.46),.24,0,-70),((1.28,-.58,-1.46),.24,0,-70)): coin(g,c,q,y,p,T)
    bolt(g,T@V((.02,-.86,-.60)),(.60,-.80,.66),1.35,.060,fl=.24); cam(g,4.75)
def marked(g):
    km(g); T=M.Translation(V((-.06,0,.02))); pt=lambda q,k,o=0:(q*math.sin(TAU*k/5+o),q*math.cos(TAU*k/5+o)); A=[]
    P=[pt(1.72,k) for k in range(5)]; plate(g,'stonez',[(x,z,0) for x,z in P],dep=.34,bev=.07,T=T); plate(g,'feltz',[(x*.80,z*.80,-.10) for x,z in P],dep=.10,bev=.02,T=T)
    for k in range(5): x,z=pt(1.06,k); hullp(g,[(x+.24*math.sin(t+TAU*k/5),-.12,z+.24*math.cos(t+TAU*k/5)) for t in(0,TAU/4,TAU/2,TAU*.75)]+[(x,-.26,z)],'ruby','pl').matrix_world=T
    # the heart, cut like a stone
    h=lambda t:(.052*16*math.sin(t)**3,.052*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))+.02); N=22; R=[h(TAU*i/N) for i in range(N)]; bm=bmesh.new(); rd=random.Random(2); L=[]
    for q,y in((1.0,-.10),(1.0,-.24),(.62,-.46),(.24,-.54)): L.append([bm.verts.new((x*q+(rd.uniform(-.03,.03) if q<1 else 0),y+(rd.uniform(-.04,.04) if q<1 else 0),z*q+(rd.uniform(-.03,.03) if q<1 else 0))) for x,z in R])
    for a,b in zip(L,L[1:]): [bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i])) for i in range(N)]
    bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('ice',bm,g['heartz'],False).matrix_world=T
    tube('cg',[V((x*1.16,-.20,z*1.16)) for x,z in [h(TAU*(i/40)+.12) for i in range(39)]],[.075,.09,.075],g['goldz'],n=90,seg=10).matrix_world=T
    bolt(g,T@V((.10,-.55,.16)),(.66,-.62,.72),1.62,.065,fl=.27); hullp(g,[tuple(T@V((.10+q*math.cos(a),-.545,.16+q*math.sin(a)))) for a,q in((0,.18),(.7,.07),(1.5,.20),(2.4,.08),(3.2,.22),(4.0,.07),(4.8,.19),(5.6,.08))],'inkz','ik')
    tube('st',[T@V((.30,-.85,.38)),T@V((-.20,-1.05,.30)),T@V((-.86,-1.0,-.50))],[.03]*3,g['ropez'],n=26,seg=8)
    tag(g,(-.92,-.98,-.92),12,.40,.56,lambda:text(g,'+1',.72,M.Translation(V((-.02,-.03,-.16)))),T); cam(g,5.0)

# ---------- bounty, second round: from Bain's own paintings
def gemheart(g,T,s=.052,mt='heartz',seed=2):
    h=lambda t:(s*16*math.sin(t)**3,s*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))+.02); N=22; R=[h(TAU*i/N) for i in range(N)]; bm=bmesh.new(); rd=random.Random(seed); L=[]; e=s/.052
    for q,y in((1.0,.10),(1.0,-.14),(.62,-.36),(.24,-.44)): L.append([bm.verts.new((x*q+(rd.uniform(-.03,.03)*e if q<1 else 0),(y+(rd.uniform(-.04,.04) if q<1 else 0))*e,z*q+(rd.uniform(-.03,.03)*e if q<1 else 0))) for x,z in R])
    for a,b in zip(L,L[1:]): [bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i])) for i in range(N)]
    bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('ice',bm,g[mt],False).matrix_world=T
def feather(g,p,a,L,w,T):
    F=T@M.Translation(V(p))@Rm(a,'Y'); P=[(0,0)]+[(w*math.sin(math.pi*min(1,t*1.05))**.7*(1-.35*t)*(1 if i%2 else .80),L*t) for i,t in enumerate((.12,.26,.40,.54,.68,.82))]+[(0,L)]; Q=[(-x,z) for x,z in P[1:-1]][::-1]
    plate(g,'boltz',[(x,z,0) for x,z in P+Q],dep=.03,bev=.01,T=F); tube('qu',[(0,-.03,-.1),(0,-.035,L*.9)],[.018,.006],g['bladez'],n=6,seg=6).matrix_world=F
def tophat(g,T,gog=True):
    """Bain's: tall, a little squashed, the brim curling up at the sides"""
    N=64; bm=bmesh.new(); L=[]
    def ring(r,z,cu=0): return [bm.verts.new((r*1.0*math.cos(t),r*.86*math.sin(t),z+cu*abs(math.cos(t))**3)) for t in [TAU*i/N for i in range(N)]]
    for r,z,cu in((.60,-.02,0),(1.05,-.07,.10),(1.30,-.03,.34),(1.33,.03,.37),(1.28,.05,.36),(1.03,.03,.10),(.70,.05,0),(.67,.12,0),(.68,.42,0),(.74,.78,0),(.84,1.06,0),(.84,1.14,0),(.76,1.17,0),(.40,1.13,0),(.05,1.12,0)): L.append(ring(r,z,cu))
    for a,b in zip(L,L[1:]): [bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i])) for i in range(N)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('hat',bm,g['hatz']).matrix_world=T
    lathe('bd',[(.09,.69),(.10,.72),(.34,.725),(.35,.69)],g['bandz'],48,mtx=T@M.Diagonal((1,.87,1,1)))
    for a_,x in((-24,-.52),(-6,-.48),(-40,-.55)): feather(g,(x,-.46,.24),a_,.78 if a_!=-6 else .92,.13,T)
    if gog: gear('ge',T@M.Translation(V((-.40,-.60,.22)))@Rm(90,'X')@Rm(12,'Y'),.20,g['goldz'],9,0,.07); ball('rb',(-.40,-.64,.22),(.09,.05,.09),g['ruby']).matrix_world=T
    if gog:
        for x in(.10,.44): lathe('gg',[(-.05,.17),(.07,.17),(.10,.14)],g['goldz'],28,mtx=T@M.Translation(V((x,-.63+.18*x*x,.23)))@Rm(90,'X')); discz(g,(x,-.76+.18*x*x,.23),.115,.02,'lensz',T)
def skullhat(g):
    km(g); T=M.Translation(V((.02,0,-.52)))@Rm(-5,'Y'); skull(g,T@M.Scale(1.16,4),jaw=.03); tophat(g,T@M.Translation(V((.03,-.05,.52)))@Rm(8,'Y')@Rm(13,'X')@M.Scale(.90,4))
    c=(.265,-.70,.055); tube('mo',[(c[0]+.235*math.cos(a),c[1],c[2]+.235*math.sin(a)) for a in [TAU*i/24 for i in range(25)]],[.040]*3,g['goldz'],n=50,seg=10).matrix_world=T; discz(g,(c[0],c[1]+.02,c[2]),.215,.02,'lensz',T)
    tube('ch',[V((.50,-.70,.0)),V((.74,-.60,-.30)),V((.70,-.50,-.66)),V((.86,-.40,-.92))],[.026]*3,g['goldz'],n=30,seg=8).matrix_world=T
    coin(g,(-.03,-.80,-.70),.29,-10,4,T); cam(g,4.75)
def aimed(g):
    """the last thing you see: the loaded bow from the front, and him behind it"""
    km(g); T=M.Translation(V((0,0,-.18)))
    # him: hat, a face kept in the dark, the glass catching the light
    tophat(g,T@M.Translation(V((0,.55,.86)))@Rm(-4,'Y')@Rm(9,'X')@M.Scale(.80,4))
    B_(g,[((0,.62,.62),(.44,.40,.52)),((0,.40,.34),(.20,.20,.18))],'shadz',vox=.03,T=T); B_(g,[((-.42,.70,.40),(.20,.24,.52)),((.42,.70,.40),(.20,.24,.52))],'bandz',vox=.03,T=T)
    tube('mo',[(.18+.15*math.cos(a),.17,.62+.15*math.sin(a)) for a in [TAU*i/24 for i in range(25)]],[.028]*3,g['goldz'],n=40,seg=8).matrix_world=T; discz(g,(.18,.18,.62),.14,.02,'lensz',T); B_(g,[((-.17,.19,.62),(.095,.03,.030),(0,14,0))],'lensz',vox=.010,sm=1,T=T)
    for s in(-1,1): plate(g,'coatz',[(s*.16,-.10,.30),(s*.44,.72,.42),(s*.92,.52,.46),(s*.62,.10,.34),(s*.60,-.70,.30)],dep=.20,bev=.04,T=T)
    B_(g,[((-.80,.62,-.22),(.74,.36,.40)),((.80,.62,-.22),(.74,.36,.40))]+[((x,.75,z),(.62,.34,.75)) for z in(-.8,-1.5,-2.2) for x in(-.75,0,.75)],'coatz',vox=.04,T=T); [tube('ik',[V((q*.10,.30,-.45)),V((q*.18,.34,-1.2)),V((q*.42,.36,-2.4))],[.03,.05,.05],g['inkz'],n=30,seg=6).matrix_world.__setitem__(slice(None),T) if False else setattr(tube('ik',[V((q*.10,.34,-.45)),V((q*.18,.36,-1.2)),V((q*.42,.36,-2.4))],[.03,.05,.05],g['inkz'],n=30,seg=6),'matrix_world',T) for q in(-1,1)]; [setattr(lathe('bt',[(-.05,.09),(.03,.09),(.06,.06)],g['goldz'],18),'matrix_world',T@M.Translation(V((q*(.36+.12*k),.34,-1.02-.34*k)))@Rm(90,'X')) for q in(-1,1) for k in range(3)]; B_(g,[((0,.36,.06),(.26,.20,.24))],'boltz',vox=.025,T=T)
    # the bow
    A=[(-1.72,.10,.34),(-1.30,-.16,.02),(-.70,-.42,-.20),(0,-.52,-.28),(.70,-.42,-.20),(1.30,-.16,.02),(1.72,.10,.34)]; tube('lm',A,[.07,.15,.20,.22,.20,.15,.07],g['oakz'],n=70,seg=16).matrix_world=T; S=spline([V(p) for p in A],70)
    for i in(8,15,22,29,41,48,55,62): d=(S[i+1]-S[i-1]).normalized(); r=lerp1([.07,.15,.20,.22,.20,.15,.07],i/70)+.035; tube('wr',[S[i]-d*.045,S[i]+d*.045],[r,r],g['goldz' if i in(15,55) else 'steelz'],n=3,seg=18).matrix_world=T
    for s in(-1,1): cone('tip',V((s*1.70,.10,.32)),V((s*.45,0,1)),.34,.085,g['steelz'],n=8,seg=10).matrix_world=T; tube('sg',[V((s*1.74,.12,.42)),V((s*.9,.42,.12)),V((0,.70,.0))],[.022]*3,g['wrapz'],n=20,seg=6).matrix_world=T
    for x in(-1.0,-.60,-.24,.24,.60,1.0): cone('sp',V((x,-.50+.18*x*x,-.42+.16*x*x)),V((x*.25,-.10,-1)),.42,.085,g['steelz'],n=8,seg=10).matrix_world=T
    lathe('st',[(-.10,.42),(.0,.46),(.10,.42)],g['goldz'],8,.5,T@M.Translation(V((0,-.70,-.26)))@Rm(90,'X')); lathe('st',[(-.04,.33),(.06,.33)],g['oakz'],8,.5,T@M.Translation(V((0,-.82,-.26)))@Rm(90,'X'))
    for k in range(4): a=TAU*(k+.5)/4; rivet(g,.385*math.cos(a),-.26+.385*math.sin(a)-.18,-.82,.045,'steelz',8)
    c=V((0,-1.55,-.26))
    for k in range(4):
        a=TAU*k/4; p=V((.52*math.sin(a),-.92,-.26+.52*math.cos(a))); q=[V((.13*math.sin(a+e*TAU/8),-1.06,-.26+.13*math.cos(a+e*TAU/8))) for e in(-1,1)]; hullp(g,[tuple(c),tuple(p),tuple(q[0]),tuple(q[1])],'bladez','pl').matrix_world=T
    cam(g,4.6)
def twohearts(g):
    """the hand he deals: two lives on one card, pinned to the table"""
    km(g); T=Rm(-13,'Y')@M.Translation(V((-.04,0,-.10))); w,h=.98,1.40
    rr=lambda w,h,r:[(sx*(w-r)+r*math.cos(a),sz*(h-r)+r*math.sin(a)) for sx,sz,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in [math.radians(a0+18*i) for i in range(6)]]
    plate(g,'hatz',[(x+.20,z-.10,.10) for x,z in rr(w,h,.16)],dep=.05,bev=.01,T=T@Rm(15,'Y')); plate(g,'paper',[(x,z,-.02) for x,z in rr(w,h,.16)],dep=.06,bev=.012,T=T)
    P=rr(w-.12,h-.12,.10); tube('ik',[(x,-.05,z) for x,z in P+[P[0]]],[.013]*3,g['ruby'],n=140,seg=6).matrix_world=T
    gemheart(g,T@M.Translation(V((0,-.06,.62))),.034); gemheart(g,T@M.Translation(V((0,-.06,-.66)))@Rm(180,'Y'),.034,seed=5)
    for s in(1,-1): text(g,'2',.42,T@M.Translation(V((-s*.68,-.05,s*1.06)))@Rm(0 if s>0 else 180,'Y'),'ruby')
    # his knife, driven in between them
    K_=T@M.Translation(V((.02,-.12,-.02))); d=V((.62,-.95,.60)).normalized(); Q=K_@M.Translation(V((0,0,0)))@V((0,0,0)).to_track_quat('Z','Y').to_matrix().to_4x4() if False else K_@d.to_track_quat('Z','X').to_matrix().to_4x4()
    hullp(g,[(-.16,-.03,-.06),(.16,-.03,-.06),(-.17,-.03,.80),(.17,-.03,.80),(0,.05,0),(0,.05,.80)],'bladez','pl').matrix_world=Q
    B_(g,[((0,0,.86),(.40,.11,.085)),((.38,0,.90),(.09,.10,.10)),((-.38,0,.82),(.09,.10,.10))],'goldz',vox=.018,T=Q); tube('gp',[(0,0,.90),(0,0,1.25),(0,0,1.66)],[.115,.14,.115],g['oakz'],n=14,seg=16).matrix_world=Q
    for z in(1.02,1.16,1.30,1.44): lathe('wr',[(z-.03,.13),(z,.165),(z+.03,.13)],g['bandz'],20,mtx=Q)
    ball('pm',(0,0,1.74),.165,g['goldz']).matrix_world=Q
    hullp(g,[tuple(T@V((.02+q*math.cos(a),-.05,-.02+q*math.sin(a)))) for a,q in((0,.24),(.8,.08),(1.6,.18),(2.4,.08),(3.2,.26),(4.0,.08),(4.8,.18),(5.6,.08))],'inkz','ik')
    coin(g,(-1.02,-.30,-1.02),.33,16,-10); coin(g,(-.60,-.42,-1.34),.29,-10,-14); coin(g,(1.30,-.10,-.62),.25,-14,-10); cam(g,4.75)
def trap(g):
    """iron jaws, just shut on it"""
    km(g); T=M.Translation(V((0,0,.02)))@Rm(-7,'Y')
    for s in(1,-1):
        A=[(1.42*math.cos(a),-.06*math.sin(a),s*(.10+1.24*math.sin(a))) for a in [math.pi*i/24 for i in range(25)]]; J=T@Rm(s*-10,'X'); tube('jw',A,[.13,.16,.13],g['steelz'],n=80,seg=14).matrix_world=J
        for i in range(9):
            a=math.pi*(i+1)/10; p=V((1.36*math.cos(a),-.08,s*(.10+1.16*math.sin(a)))); d=V((-math.cos(a)*.9,-.10,-s*math.sin(a))); L_=.40 if i%2 else .54; cone('to',p,d,L_,.125,g['bladez'],n=10,seg=8).matrix_world=J
        lathe('hg',[(-.14,.26),(-.08,.30),(.08,.30),(.14,.26)],g['goldz'],10,mtx=T@M.Translation(V((s*1.44,-.10,0)))@Rm(90,'X')); rivet(g,(T@V((s*1.44,0,0))).x,(T@V((s*1.44,0,0))).z,-.30,.13,'steelz',10)
    gemheart(g,T@M.Translation(V((0,.0,.03))),.046); tube('cg',[V((x*1.13,-.10,z*1.13)) for x,z in [((.046*16*math.sin(t)**3),.046*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))+.05) for t in [TAU*i/40 for i in range(41)]]],[.050]*3,g['goldz'],n=90,seg=10).matrix_world=T
    for k in range(5):   # the chain it is staked by
        p=T@V((.95+.17*k,-.30,-1.10-.155*k)); a=[TAU*i/18 for i in range(19)]; f=M.Translation(p)@Rm(-42,'Y')@(Rm(70,'Z') if k%2 else M.Identity(4)); tube('ch',[(.075*math.cos(q),0,.135*math.sin(q)) for q in a],[.036]*3,g['steelz'],n=36,seg=8).matrix_world=f
    coin(g,(-.92,-.55,-1.16),.30,18,-12,T); cam(g,4.8)
# ---------- final round
def prof(P,n=90):   # a smooth outline through (z,r)
    return [(p.z,max(.002,p.x)) for p in spline([V((r,0,z)) for z,r in P],n)]
def deathhead(g,T):
    """a plain old skull, nothing extra on it: cranium, brow, cheekbone, a full set of teeth"""
    K=Ink(g,T); b_=lambda E,m='bonez',v=.016,s=4: K.add(B_(g,E,m,vox=v,sm=s,T=T))
    b_([((0,.12,.36),(.56,.56,.52)),((0,-.22,.36),(.44,.32,.36)),((0,-.38,-.16),(.24,.20,.24)),((0,-.46,.02),(.085,.14,.18)),((0,-.40,-.33),(.255,.18,.12))]+two([((.20,-.46,.165),(.225,.14,.085),(0,-22,0)),((.29,-.34,-.13),(.125,.16,.095),(0,30,0)),((.37,-.12,.03),(.09,.24,.17)),((.40,-.02,.18),(.13,.28,.24))]))
    b_([((0,-.38,-.74),(.20,.15,.13)),((0,-.42,-.60),(.225,.14,.075))]+two([((.19,-.33,-.68),(.12,.15,.12)),((.265,-.22,-.50),(.080,.14,.24),(0,10,0))]))
    B_(g,[((0,-.24,-.46),(.29,.20,.16))],'socket',vox=.025,T=T)
    for s in(-1,1):
        K.add(B_(g,[((s*.205,-.45,.000),(.165,.11,.120),(0,s*-20,0))],'socket',vox=.012,sm=3,T=T)); B_(g,[((s*.195,-.545,.000),(.100,.03,.040),(0,s*-24,0))],'glowz',vox=.008,sm=2,T=T)
        hullp(g,[(s*.010,-.62,-.08),(s*.075,-.585,-.205),(s*.012,-.60,-.225),(s*.010,-.48,-.10),(s*.065,-.48,-.20)],'socket','pl').matrix_world=T
    for i in range(6):   # teeth: a few good ones, shorter to the sides
        x=(-.5+(i+.5)/6)*.50; y=-.575+1.7*x*x; w=.0385-.12*x*x
        for z,h in((-.405,.098),(-.545,.080)): hullp(g,[(x+sx*w*q,y+dy,z+sz*h*.5*(1-1.2*abs(x))) for sx in(-1,1) for sz in(-1,1) for q,dy in((1,0),(.7,-.035))]+[(x,y+.05,z)],'toothz','pl').matrix_world=T
    for s in(-1,1):
        for P_,r in(([(.05,.20),(.075,.29),(.05,.38)],.011),([(.10,.27),(.20,.35),(.34,.37)],.011),([(.42,.28),(.37,.18),(.41,.10)],.010),([(.23,-.20),(.21,-.30),(.235,-.36)],.011),([(.30,-.22),(.27,-.32)],.009),([(.10,-.68),(.06,-.76),(.07,-.83)],.009),([(.27,-.56),(.23,-.68),(.15,-.78)],.009)): K.line([(s*x,z) for x,z in P_],r,(.1,1,.7,.08),18)
    K.line([(.16,.84),(.10,.72),(.17,.64),(.11,.54),(.15,.47)],.015,(.8,1,.7,.1),24); K.line([(.17,.64),(.28,.62),(.33,.54)],.009,(1,.7,.4,.1),14); K.line([(.11,.54),(.02,.50)],.008,(1,.6,.1),8)
def slashtag(g,p,a,T):   # the label: three rips clean through it
    F=T@M.Translation(V(p))@Rm(a,'Y'); w,h=.40,.64
    plate(g,'paper',[(-w,-h,0),(-w*1.02,h*.55,0),(-w*.42,h,0),(w*.42,h,0),(w,h*.55,0),(w*.98,-h*.97,0),(.12,-h*1.03,0)],dep=.05,bev=.010,T=F)
    lathe('ey',[(-.03,.075),(.02,.075),(.03,.055)],g['goldz'],20,mtx=F@M.Translation(V((0,-.03,h*.74)))@Rm(90,'X')); discz(g,(0,-.055,h*.74),.034,.01,'inkz',F)
    for k,x in enumerate((-.20,.02,.24)):
        c=spline([V((x+.13,0,.30-.03*k)),V((x+.03,0,.02)),V((x-.15,0,-.42+.04*k))],14); L=[];R=[]; r=random.Random(k+3)
        for i,q in enumerate(c): t=i/14; wd=.052*math.sin(math.pi*min(1,.06+t*.94))**.8*(1.15-.4*t)+(r.uniform(-.008,.008) if 0<i<14 else 0); L.append((q.x-wd,q.z,-.045)); R.append((q.x+wd,q.z,-.045))
        plate(g,'inkz',L+R[::-1],dep=.03,bev=.002,T=F,name='ik')
def bottle2(g):
    km(g); T=M.Translation(V((.13,0,-.06)))@Rm(15,'Y')
    P=[(-1.60,.02),(-1.595,.45),(-1.57,.72),(-1.46,.93),(-1.22,1.02),(-.75,1.035),(-.32,1.02),(.04,.93),(.34,.74),(.56,.53),(.72,.44),(.92,.41),(1.14,.41)]
    Q=prof(P,110); bm=bmesh.new(); N=96; rg=[[bm.verts.new((r*math.cos(TAU*k/N),r*math.sin(TAU*k/N),z)) for k in range(N)] for z,r in Q]
    for a,b in zip(rg,rg[1:]): [bm.faces.new((a[k],a[(k+1)%N],b[(k+1)%N],b[k])) for k in range(N)]
    bm.transform(T); lev=.10   # the poison lies level however the bottle leans
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,lev),plane_no=(0,0,1)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    lo=[f for f in bm.faces if f.calc_center_median().z<lev]; m2=bm.copy(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z>lev],context='FACES'); bmesh.ops.delete(m2,geom=[f for f in m2.faces if f.calc_center_median().z<lev],context='FACES'); obj('liq',bm,g['venom']); obj('gls',m2,g['flask'])
    Ti=T.inverted(); fr=[]   # its edge against the glass
    for i in range(61):
        x=-1.05+2.4*i/60; h=None
        for z,r in Q: pass
        for j in range(400):
            y=-1.2+j*.003; q=Ti@V((x,y,lev)); rr=min(Q,key=lambda t:abs(t[0]-q.z))[1]
            if math.hypot(q.x,q.y)<=rr: h=V((x,y,lev)); break
        if h is not None: fr.append(h)
    tube('sf',fr[1:-1:4]+[fr[-2]],[.02,.040,.040,.02],g['venlit'],n=60,seg=8)
    # thick glass: the wall down both sides and the heavy foot
    B_(g,[((.0,-.02,-1.60),(.80,.80,.075))],'flask',vox=.03,sm=4,T=T)
    lathe('lip',prof([(1.10,.41),(1.13,.52),(1.20,.575),(1.28,.55),(1.32,.46)],20),g['flask'],64,mtx=T); lathe('ck',prof([(1.28,.36),(1.40,.375),(1.58,.42),(1.66,.41),(1.69,.33),(1.69,.02)],30),g['corkz'],56,mtx=T)
    for P_,r in(([(-.93,-.42,-.86),(-.955,-.36,-.45),(-.90,-.36,-.10)],.050),([(-.72,-.40,.22),(-.58,-.34,.42)],.050),([(-.90,-.50,-1.12),(-.86,-.52,-1.22)],.042)): o=tube('gl',P_,[r*.3,r,r,r*.3],g['lensz'],n=24,seg=10); o.matrix_world=T
    r_=random.Random(12)
    for x,z,r in((-.66,-1.10,.105),(-.44,-1.36,.060),(-.80,-.74,.045),(-.58,-.62,.060),(.66,-1.24,.080),(.80,-.80,.095),(.70,-.42,.050),(.86,-.52,.038),(.46,-1.46,.045),(-.22,-1.47,.035),(-.70,-.30,.040),(.62,-.10,.045)):
        y=-math.sqrt(max(.02,1.04-x*x)); ball('bb',(x,y,z),(r,r*.6,r),g['venlit']).matrix_world=T
    deathhead(g,T@M.Translation(V((.09,-.62,-.66)))@M.Scale(1.05,4))
    [ropering(g,z,.46,T,20,th=.082) for z in(.70,.84,.98)]
    tube('st',[V((-.40,-.32,.80)),V((-.72,-.66,.62)),V((-.98,-.92,.44))],[.036]*3,g['ropez'],n=24,seg=8).matrix_world=T; tube('st',[V((.36,-.34,.70)),V((.50,-.60,.48)),V((.44,-.72,.24)),V((.56,-.78,.06))],[.034,.036,.034,.05],g['ropez'],n=24,seg=8).matrix_world=T
    slashtag(g,(-1.13,-1.0,-.22),14,T)
    # one run of it down from the cork
    B_(g,chainE([(.10,-.46,1.33),(.14,-.60,1.22),(.16,-.60,1.08),(.17,-.50,.96)],[.09,.075,.055,.075])+[((.02,-.44,1.33),(.20,.07,.055))],'venom',vox=.012,sm=3,T=T); cam(g,4.6)
def pip(g,T,s,d=.16,mt='heartz'):   # a clean, full heart, domed like enamel
    h=lambda t:(s*16*math.sin(t)**3,s*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))+2.2*s); N=72; R=[h(TAU*i/N) for i in range(N)]; bm=bmesh.new(); L=[[bm.verts.new((x*q,y,z*q)) for x,z in R] for q,y in [(1,.03)]+[(math.cos(a),-d*math.sin(a)**.9) for a in [math.pi/2*i/12 for i in range(12)]]]
    for a,b in zip(L,L[1:]): [bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i])) for i in range(N)]
    bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('ht',bm,g[mt]).matrix_world=T
def twohearts2(g):
    km(g); T=Rm(-11,'Y')@M.Translation(V((.02,0,.0))); w,h=1.02,1.42
    rr=lambda w,h,r:[(sx*(w-r)+r*math.cos(a),sz*(h-r)+r*math.sin(a)) for sx,sz,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for a in [math.radians(a0+18*i) for i in range(6)]]
    # the card under it, face down: his own red back
    U=T@M.Translation(V((.16,.10,-.02)))@Rm(21,'Y'); plate(g,'paper',[(x,z,0) for x,z in rr(w,h,.15)],dep=.05,bev=.012,T=U); plate(g,'boltz',[(x,z,-.03) for x,z in rr(w-.12,h-.12,.08)],dep=.04,bev=.004,T=U)
    for k in range(-9,10):
        for s in(-1,1):
            pts=[]; 
            for i in range(41):
                z=-1.24+2.48*i/40; x=s*(z)*.62+k*.30
                if abs(x)<w-.18: pts.append(V((x,-.045,z)))
            if len(pts)>3: tube('ik',[pts[0],pts[-1]],[.012,.012],g['paper'],n=4,seg=6).matrix_world=U
    plate(g,'paper',[(x,z,-.02) for x,z in rr(w,h,.15)],dep=.06,bev=.014,T=T)
    P=rr(w-.11,h-.11,.09); tube('ik',[(x,-.040,z) for x,z in P+[P[0]]],[.010]*3,g['inkz'],n=160,seg=6).matrix_world=T
    pip(g,T@M.Translation(V((.03,-.03,.60))),.033); pip(g,T@M.Translation(V((-.03,-.03,-.66)))@Rm(180,'Y'),.033)
    for s in(1,-1):
        F=T@(Rm(0,'Y') if s>0 else Rm(180,'Y')); text(g,'2',.46,F@M.Translation(V((-.735,-.045,1.07))),'heartz',.010)
    # the knife, driven through between them
    e=V((.0,-.05,-.04)); d=V((.72,-.52,.44)).normalized(); q=T@M.Translation(e); X=d; Yb=V((0,-1,0)); Yb=(Yb-X*Yb.dot(X)).normalized(); Zb=X.cross(Yb).normalized(); R_=M((( Zb.x,Yb.x,X.x,0),(Zb.y,Yb.y,X.y,0),(Zb.z,Yb.z,X.z,0),(0,0,0,1))); Q=q@R_
    # blade: spine, a broad flat, the ground edge
    hullp(g,[(-.17,-.03,-.10),(-.17,-.03,1.02),(.02,.045,-.10),(.02,.045,1.02),(.17,.0,-.10),(.17,.0,1.02),(0,-.04,-.10),(0,-.04,1.02)],'bladez','pl').matrix_world=Q
    B_(g,chainE([(-.36,0,1.13),(-.20,0,1.05),(0,0,1.05),(.20,0,1.05),(.36,0,.97)],[.075,.078,.085,.078,.075])+[((-.42,0,1.17),(.10,.10,.10)),((.42,0,.93),(.10,.10,.10))],'goldz',vox=.015,T=Q); tube('gp',[(0,0,1.10),(0,0,1.45),(0,0,1.86)],[.105,.150,.115],g['oakz'],n=18,seg=20).matrix_world=Q
    for z in(1.24,1.38,1.52,1.66): lathe('wr',[(z-.035,.125),(z-.015,.165),(z+.015,.165),(z+.035,.125)],g['bandz'],24,mtx=Q)
    lathe('pm',prof([(1.80,.12),(1.85,.19),(1.93,.215),(2.02,.17),(2.05,.02)],16),g['goldz'],28,mtx=Q)
    # the slit it made
    a0=math.degrees(math.atan2(Zb.z,Zb.x)); J=q@M.Rotation(-math.radians(a0),4,'Y'); hullp(g,[(-.40,-.02,.006),(-.16,-.02,.055),(.14,-.02,.05),(.40,-.02,-.006),(.14,-.02,-.06),(-.16,-.02,-.05)],'inkz','ik').matrix_world=J
    for c,rd,y,p in(((-1.16,-.34,-.92),.34,14,-10),((-.80,-.46,-1.30),.31,-8,-14),((1.34,-.10,-1.06),.25,-14,-10)): coin(g,c,rd,y,p)
    cam(g,4.75)
def catskull2(g,T):
    """a big cat's skull seen from the front: low wide brow, great round sockets, cheekbones flung out, short muzzle, the fangs"""
    K=Ink(g,T); b_=lambda E,m='bonez',v=.015,s=4: K.add(B_(g,E,m,vox=v,sm=s,T=T))
    arch=lambda s:chainE([(s*.24,-.44,-.12),(s*.42,-.39,-.10),(s*.555,-.27,.00),(s*.585,-.12,.14),(s*.52,.02,.28)],[.125,.130,.115,.100,.11],n=10)
    b_([((0,.10,.36),(.56,.50,.38)),((0,-.20,.32),(.38,.30,.28)),((0,-.42,.12),(.125,.17,.24)),((0,-.50,-.16),(.20,.20,.15)),((0,-.46,-.27),(.29,.19,.10))]+two([((.155,-.56,-.23),(.150,.15,.125)),((.30,-.42,.235),(.19,.13,.075),(0,-20,0)),((.44,-.26,.13),(.075,.13,.15),(0,16,0))])+arch(1)+arch(-1)
       +chainE([(.28,-.10,.54),(.40,-.20,.70),(.50,-.24,.92)],[.21,.15,.022],n=10)+chainE([(-.28,-.10,.54),(-.40,-.20,.70),(-.50,-.24,.92)],[.21,.15,.022],n=10))
    b_(chainE([(-.44,-.14,-.14),(-.40,-.22,-.36),(-.29,-.37,-.58),(-.12,-.50,-.69),(.12,-.50,-.69),(.29,-.37,-.58),(.40,-.22,-.36),(.44,-.14,-.14)],[.11,.13,.125,.11,.11,.125,.13,.11],n=10)+[((0,-.52,-.72),(.17,.13,.115)),((0,-.50,-.60),(.21,.10,.05))])
    B_(g,[((0,-.24,-.44),(.40,.20,.24))],'socket',vox=.025,T=T)
    for s in(-1,1):
        K.add(B_(g,[((s*.275,-.42,.045),(.168,.15,.150),(0,s*-26,0))],'socket',vox=.011,sm=3,T=T)); B_(g,[((s*.270,-.565,.040),(.118,.03,.078),(0,s*-26,0))],'glowz',vox=.008,sm=2,T=T); B_(g,[((s*.262,-.60,.042),(.019,.02,.085),(0,s*-6,0))],'inkz',vox=.006,sm=1,T=T)
        hullp(g,[(s*.006,-.70,-.045),(s*.085,-.665,-.020),(s*.075,-.67,-.075),(s*.006,-.70,-.135),(s*.03,-.55,-.06)],'socket','pl').matrix_world=T
        cone('tk',V((s*.205,-.615,-.27)),V((s*.02,-.06,-1)),.43,.066,g['toothz'],bend=(s*-.025,.05,0),n=14,seg=14).matrix_world=T; cone('tk',V((s*.125,-.585,-.64)),V((s*.06,-.10,1)),.25,.045,g['toothz'],bend=(s*.02,.0,0),n=12,seg=12).matrix_world=T
        for x in(.030,.092): cone('tl',V((s*x,-.655,-.325)),V((0,-.02,-1)),.085,.026,g['toothz'],n=6,seg=8).matrix_world=T
        for x,z,l in((.300,-.31,.13),(.375,-.27,.10)): cone('tl',V((s*x,-.47+.0*x,z)),V((0,-.05,-1)),l,.042,g['toothz'],n=6,seg=8).matrix_world=T
        for P_,r in(([(.05,.18),(.08,.30),(.06,.42)],.011),([(.11,.28),(.24,.36),(.40,.33)],.012),([(.16,.40),(.26,.47),(.36,.46)],.009),([(.36,.62),(.43,.74),(.48,.86)],.010),([(.42,.60),(.48,.72)],.008),([(.40,-.14),(.52,-.09),(.60,.02)],.010),([(.46,-.18),(.57,-.11)],.008),([(.01,-.15),(.04,-.21),(.12,-.245)],.010),([(.10,-.05),(.13,-.14)],.009),([(.40,-.46),(.34,-.58),(.22,-.68)],.009),([(.05,-.70),(.03,-.78)],.009)): K.line([(s*x,z) for x,z in P_],r,(.1,1,.7,.08),18)
        for x,z in((.12,-.20),(.17,-.235),(.215,-.20)): K.line([(s*x-.006,z),(s*x,z-.004),(s*x+.006,z)],.011,(1,1),6)
    K.line([(-.10,.72),(-.04,.62),(-.11,.54),(-.05,.46),(-.08,.38)],.013,(.8,1,.7,.1),24); K.line([(-.11,.54),(-.21,.52),(-.26,.44)],.009,(1,.7,.4,.1),14)
def bottle3(g):
    global deathhead
    o=deathhead; deathhead=lambda g_,T_:catskull2(g_,T_@M.Translation(V((.03,-.06,-.03)))@M.Scale(1.04,4)); bottle2(g); deathhead=o
def catskull3(g,T,jaw=True):
    """a tiger's skull from the front, bone only: ridge along the crown, spurs behind the eyes, a hollow nose, arches standing off the
    head with the dark behind them, six small teeth between the fangs, the lower fangs in front of the upper"""
    K=Ink(g,T); b_=lambda E,m='bonez',v=.014,s=4: K.add(B_(g,E,m,vox=v,sm=s,T=T))
    # what shows dark: behind the arches, down the nose, inside the mouth
    B_(g,[((0,-.10,.13),(.60,.14,.24)),((0,-.20,-.36),(.33,.22,.20))]+([((0,-.26,-.58),(.34,.16,.28))] if jaw else []),'socket',vox=.025,T=T)
    ar=lambda s:[((V((s*x,y,z))),(rx,ry,rz)) for x,y,z,rx,ry,rz in [tuple(lerp1([q[k] for q in ((.27,-.40,-.13,.10,.11,.10),(.42,-.36,-.12,.085,.09,.115),(.56,-.25,-.05,.070,.08,.125),(.645,-.12,.08,.055,.08,.115),(.60,-.08,.235,.065,.08,.090),(.36,-.08,.35,.10,.10,.085))],i/40) for k in range(6)) for i in range(41)]]
    b_([((0,.04,.44),(.40,.40,.29)),((0,-.18,.36),(.33,.27,.21)),((0,-.38,.19),(.155,.16,.19)),((0,-.50,.02),(.105,.14,.16)),((0,.02,.62),(.055,.34,.125)),((0,-.46,-.27),(.185,.18,.085))]
       +two([((.135,-.48,-.19),(.085,.16,.14),(0,8,0)),((.185,-.55,-.25),(.082,.11,.125)),((.25,-.40,-.20),(.12,.15,.11)),((.20,-.38,.245),(.19,.14,.080),(0,-13,0)),((.345,-.30,.265),(.105,.11,.065),(0,8,0)),((.445,-.25,.235),(.050,.06,.050),(0,35,0))])+ar(1)+ar(-1))
    for s in(-1,1):
        K.add(B_(g,[((s*.265,-.36,.055),(.158,.16,.142),(0,s*-16,0))],'socket',vox=.011,sm=3,T=T)); B_(g,[((s*.262,-.515,.050),(.098,.025,.075),(0,s*-16,0))],'glowz',vox=.007,sm=2,T=T); B_(g,[((s*.258,-.545,.050),(.016,.02,.080),(0,s*-4,0))],'inkz',vox=.005,sm=1,T=T)
        # the open nose, two halves either side of a thin wall of bone
        hullp(g,[(s*.010,-.645,.045),(s*.055,-.640,.060),(s*.108,-.62,-.015),(s*.085,-.625,-.095),(s*.030,-.645,-.135),(s*.010,-.645,-.125),(s*.05,-.45,-.03)],'socket','pl').matrix_world=T
        # fangs and what stands beside them
        cone('tk',V((s*.185,-.600,-.295)),V((s*.05,-.05,-1)),.47,.070,g['toothz'],bend=(s*-.045,.06,0),n=16,seg=16).matrix_world=T
        for x,y,z,l,w in((.275,-.47,-.285,.13,.052),(.335,-.40,-.265,.15,.060)): cone('tl',V((s*x,y,z)),V((s*.05,-.05,-1)),l,w,g['toothz'],n=6,seg=10).matrix_world=T
        for P_,r in(([(.055,.62),(.11,.56),(.20,.48),(.27,.39)],.011),([(.035,.30),(.055,.20),(.040,.10)],.010),([(.10,.34),(.20,.36),(.30,.31)],.011),([(.42,-.05),(.52,-.02),(.60,.08)],.009),([(.40,-.17),(.50,-.14),(.585,-.05)],.010),([(.16,-.13),(.185,-.20),(.18,-.28)],.010),([(.04,.52),(.06,.44)],.009),([(.23,.62),(.28,.52)],.009),([(.30,-.13),(.34,-.18),(.32,-.23)],.009)): K.line([(s*x,z) for x,z in P_],r,(.1,1,.7,.08),18)
        K.add(B_(g,[((s*.275,-.52,-.125),(.026,.05,.032),(0,s*20,0))],'socket',vox=.008,sm=2,T=T))   # the small hole under each eye
    row=lambda w,z0,z1,n,y:(hullp(g,[(x,y+(.02 if abs(x)>w*.6 else 0)+dy,z) for x in(-w,-w*.5,w*.5,w) for z,dy in((z0,0),(z1,.012))]+[(-w,y+.1,z0),(w,y+.1,z0)],'toothz','pl'),setattr(bpy.data.objects[-1],'name','row')) if False else setattr(hullp(g,[(x,y+(.02 if abs(x)>w*.6 else 0)+dy,z) for x in(-w,-w*.5,w*.5,w) for z,dy in((z0,0),(z1,.012))]+[(-w,y+.1,z0),(w,y+.1,z0)],'toothz','pl'),'matrix_world',T)
    cut=lambda w,z0,z1,n,y:[setattr(tube('ik',[(-w+2*w*k/n,y-.006,z0),(-w+2*w*k/n,y+.002,z1)],[.0065,.0065],g['inkz'],n=3,seg=6),'matrix_world',T) for k in range(1,n)]
    row(.115,-.31,-.415,6,-.640); cut(.115,-.31,-.415,6,-.640)
    K.line([(.0,.60),(-.015,.56),(.02,.50),(-.01,.45),(.01,.36)],.009,(.8,1,.7,.1),24); K.line([(-.13,.58),(-.09,.50),(-.15,.44),(-.11,.37)],.012,(.8,1,.7,.1),20); K.line([(-.15,.44),(-.21,.41)],.008,(1,.6,.1),8)
    if jaw:
        j=lambda s:chainE([(s*.43,.02,-.20),(s*.405,-.10,-.42),(s*.31,-.28,-.70),(s*.17,-.46,-.86),(0,-.52,-.88)],[.075,.105,.110,.115,.115],n=10,sq=(.85,1,1.1))
        b_(j(1)+j(-1)+[((0,-.55,-.86),(.15,.11,.125)),((0,-.53,-.76),(.165,.10,.05))])
        for s in(-1,1):
            cone('tk',V((s*.135,-.60,-.80)),V((s*.10,-.12,1)),.34,.056,g['toothz'],bend=(s*.015,.05,0),n=14,seg=14).matrix_world=T
            for x,y,z,l in((.255,-.42,-.72,.12),(.315,-.34,-.64,.14)): cone('tl',V((s*x,y,z)),V((s*.04,-.05,1)),l,.050,g['toothz'],n=6,seg=10).matrix_world=T
            for P_,r in(([(.36,-.52),(.29,-.68),(.19,-.80)],.010),([(.10,-.88),(.14,-.94)],.009)): K.line([(s*x,z) for x,z in P_],r,(.1,1,.7,.08),18)
        row(.082,-.79,-.685,4,-.630); cut(.082,-.79,-.685,4,-.630)
        K.line([(0,-.78),(.008,-.88),(0,-.98)],.010,(.5,1,.3),14)
def bottle4(g,jaw=True):
    global deathhead
    o=deathhead; k,dz=(1.02,.17) if jaw else (1.14,.13)
    deathhead=lambda g_,T_:catskull3(g_,T_@M.Translation(V((.04 if jaw else .07,-.26 if jaw else -.20,dz)))@M.Scale(k,4),jaw); bottle2(g); deathhead=o
