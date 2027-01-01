"""Snorri's four runes, as sets: rn(g,set,glyph)"""
from mk import *
import json
GL=json.load(open('./glyph.json')); NAMES=('axe','bird','anvil','horn')
def _sym():   # the axe is even on both sides
    q=GL['axe'][0][0]; L=[p for p in q if p[0]<=.02]; i=max(range(len(L)),key=lambda k:L[k][1]); L=L[i:]+L[:i]
    if L[1][0]>L[-1][0]: L=[L[0]]+L[1:][::-1]
    GL['axe']=[[L+[[-x,y] for x,y in L[::-1]]]]
_sym(); SZ=dict(axe=.96,bird=1.0,anvil=1.06,horn=1.0); DY=dict(axe=0,bird=0,anvil=-.02,horn=.0)
def rmats(g):
    km(g)
    for n,c in dict(runea='#56647c',runeb='#3c3658',goldg='#f0b040',ironr='#7c8698',plk='#6a4430',spirit='#60d0ff').items(): g[n]=mat(n,c)
def glyph(g,n,s,mt,T,y=0,dep=.05,bev=.03,off=0.,name='gy'):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=dep; c.bevel_depth=bev; c.bevel_resolution=1; c.offset=off/s
    for l in GL[n]:
        for q in l:
            sp=c.splines.new('POLY'); sp.points.add(len(q)-1); sp.use_cyclic_u=True
            for p,(x,z) in zip(sp.points,q): p.co=(x*s*SZ[n],z*s*SZ[n]+DY[n]*s,0,1)
    c.offset=off; o=link(bpy.data.objects.new(name,c)); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(g[mt]); o=link(bpy.data.objects.new(name,me)); o.matrix_world=T@M.Translation(V((0,y,0)))@M.Rotation(math.radians(90),4,'X'); return o
def slabr(g,R,mt,seed,y0=-.10,n=9,pts=None,dep=.75):   # a chipped stone: a small flat top, broad struck facets round it, a broken rim
    r=random.Random(seed)
    if pts is None: pts=[(R*r.uniform(.95,1.03)*math.cos(a),R*r.uniform(.95,1.03)*math.sin(a)) for a in [TAU*(i+r.uniform(-.2,.2))/n for i in range(n)]]
    n=len(pts); bm=bmesh.new(); j=lambda k:r.uniform(-k,k); f=[bm.verts.new((x*(.50+j(.07)),y0-.22+j(.02),z*(.50+j(.07)))) for x,z in pts]; m=[bm.verts.new((x*(.90+j(.02)),y0+j(.03),z*(.90+j(.02)))) for x,z in pts]; e=[bm.verts.new((x,y0+.24+j(.05),z)) for x,z in pts]; b=[bm.verts.new((x*.9,y0+dep,z*.9)) for x,z in pts]; c=bm.verts.new((j(.15),y0-.25,j(.15)))
    for i in range(n): k=(i+1)%n; bm.faces.new((f[i],f[k],c)); [bm.faces.new((p[i],p[k],q[k],q[i])) if (i+w)%3 else (bm.faces.new((p[i],p[k],q[k])),bm.faces.new((p[i],q[k],q[i]))) for w,(p,q) in enumerate(((f,m),(m,e),(e,b)))]
    bm.faces.new(b); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return obj('rk',bm,g[mt],False)
def crackl(g,seed,R,y,n=5,avoid=None):
    r=random.Random(seed)
    for k in range(n):
        a=TAU*(k+r.uniform(.1,.9))/n; p=V((R*.86*math.cos(a),y,R*.86*math.sin(a))); P=[p]; d=a+math.pi+r.uniform(-.5,.5)
        for i in range(r.randint(2,3)): d+=r.uniform(-.7,.7); p=p+V((math.cos(d),0,math.sin(d)))*r.uniform(.10,.17); P.append(p)
        tube('ik',P,[.030,.016,.003],g['inkz'],n=14,seg=6)
def stones(g,n):
    rmats(g); T=M.Identity(4); slabr(g,1.72,'runea',5); i=NAMES.index(n); crackl(g,20+i,1.66,-.14,6)
    glyph(g,n,1.06,'socket',T,-.385,.004,.0,.085); glyph(g,n,1.06,'glowz',T,-.397,.004,.003); cam(g,4.6)
def pent(g,mt,R,y,dep,bev,sq=1.): return plate(g,mt,[(R*math.sin(TAU*k/5+math.pi)*1.04,R*math.cos(TAU*k/5+math.pi)*sq,y) for k in range(5)],dep=dep,bev=bev)
def goldstones(g,n):
    rmats(g); T=M.Translation(V((0,0,.12))); 
    P5=[]; [P5.extend([(1.86*math.sin(a+e)*1.02,1.86*math.cos(a+e)) for e in(-.10,.10)]) for a in [TAU*k/5+math.pi for k in range(5)]]; slabr(g,1.8,'runeb',9,pts=P5).matrix_world=T; i=NAMES.index(n); crackl(g,40+i,1.50,-.16,5)
    glyph(g,n,.86,'socket',T@M.Translation(V((0,0,.06))),-.385,.004,.0,.075); glyph(g,n,.86,'glowz',T@M.Translation(V((0,0,.06))),-.397,.004,.003); cam(g,5.0)
def shields(g,n):
    rmats(g); r=random.Random(3); x=-1.5
    for k,w in enumerate((.62,.50,.66,.54,.68)): plate(g,'plk',[(x+.012,-1.5,0),(x+w-.012,-1.5,0),(x+w-.012,1.5,0),(x+.012,1.5,0)],dep=.12,bev=.03); x+=w
    N=72; bm=bmesh.new(); L=[]
    for q,y in((1.34,.05),(1.34,-.16),(1.42,-.26),(1.66,-.26),(1.76,-.14),(1.76,.2)): L.append([bm.verts.new((q*math.cos(TAU*i/N),y,q*math.sin(TAU*i/N))) for i in range(N)])
    for a,b in zip(L,L[1:]): [bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i])) for i in range(N)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('rim',bm,g['ironr'])
    for k in range(4):
        a=TAU*k/4; F=M.Rotation(-a,4,'Y')@M.Translation(V((0,0,1.54))); plate(g,'goldz',[(-.17,-.20,-.32),(.17,-.20,-.32),(.23,.02,-.32),(.13,.22,-.32),(-.13,.22,-.32),(-.23,.02,-.32)],dep=.16,bev=.045).matrix_world=F; discz(g,(0,-.36,0),.075,.05,'steelz',F,16)
    for k in range(4): a=TAU*(k+.5)/4; discz(g,(1.54*math.cos(a),-.27,1.54*math.sin(a)),.07,.05,'steelz',None,14)
    glyph(g,n,.98,'inkz',M.Identity(4),-.03,.01,0,.075,'ik'); glyph(g,n,.98,'steelz',M.Identity(4),-.14,.06,.05); glyph(g,n,.98,'bladez',M.Identity(4),-.25,.03,.012,-.075); cam(g,4.6)
BARE=[False]
def spirits(g,n):
    'goldz' in g or rmats(g); mt='spirit'
    if n=='axe':
        T=Rm(-28,'Y'); tube('h',[V((0,0,-1.62)),V((.02,0,-.4)),V((0,0,1.30))],[.105,.085,.10] if not BARE[0] else [.17,.15,.16],g['oakz'],n=30,seg=14).matrix_world=T
        for z in(-1.50,-1.28,-1.06,-.84): lathe('wr',[(z-.06,.12),(z,.145),(z+.06,.12)],g['wrapz'],16,mtx=T)
        for s in(-1,1):
            plate(g,'steelz',[(s*.10,.34,-.10),(s*.44,.44,-.07),(s*1.00,.12,.0),(s*1.20,.56,.0),(s*1.20,.94,.0),(s*.96,1.34,.0),(s*.44,1.00,-.07),(s*.10,1.08,-.10)],dep=.14,bev=.05,T=T); plate(g,'goldz',[(s*.24,.52,-.17),(s*.56,.52,-.14),(s*.74,.72,-.10),(s*.56,.92,-.14),(s*.24,.92,-.17)],dep=.06,bev=.02,T=T)
        plate(g,'ironr',[(-.18,.24,-.20),(.18,.24,-.20),(.20,1.16,-.20),(0,1.44,-.20),(-.20,1.16,-.20)],dep=.36,bev=.05,T=T); T2=T; discz(g,(0,-.24,.72),.09,.05,'ruby',T,16); cone('sp',V((0,0,-1.60)),V((0,0,-1)),.26,.11,g['steelz'],n=8,seg=12).matrix_world=T
    if n=='anvil':
        plate(g,'steelz',[(-1.52,.62,-.02),(-1.30,.36,-.02),(-.92,.10,-.12),(-.62,.0,-.30),(.70,.0,-.30),(.96,.16,-.24),(1.40,.34,-.24),(1.40,.72,-.24),(.80,.78,-.30),(-.62,.78,-.30),(-.70,.70,-.26)],dep=.70,bev=.07)
        plate(g,'ironr',[(-.50,.02,-.22),(.56,.02,-.22),(.36,-.34,-.22),(.40,-.62,-.22),(-.36,-.62,-.22),(-.32,-.34,-.22)],dep=.5,bev=.05); plate(g,'steelz',[(-.86,-1.02,-.34),(.90,-1.02,-.34),(.84,-.66,-.34),(.46,-.54,-.34),(-.42,-.54,-.34),(-.80,-.66,-.34)],dep=.75,bev=.07)
        plate(g,'goldz',[(-.44,.18,-.36),(.52,.18,-.36),(.52,.58,-.36),(-.44,.58,-.36)],dep=.08,bev=.02)
        for x,z,r in () if BARE[0] else ((-.2,1.1,.05),(.35,1.25,.07),(.62,1.05,.04),(-.55,1.28,.045),(.05,1.45,.04)): ball('sk',(x,-.2,z),r,g['goldz'])
    if n=='horn':
        P=[(1.10,-.10,.86),(1.02,-.12,.20),(.58,-.14,-.46),(-.10,-.10,-.72),(-.76,-.04,-.52),(-1.18,.0,.04),(-1.34,.0,.52)]; R=[.56,.47,.385,.30,.215,.135,.085]; o=tube('hn',P,R,g['bonez'],n=80,seg=32); S=spline([V(p) for p in P],80)
        for i,w,q in((3,.10,1.10),(24,.06,1.10),(44,.055,1.12),(66,.05,1.25)): d=(S[i+1]-S[i-1]).normalized(); r=lerp1(R,i/80)*q; tube('bd',[S[i]-d*w,S[i]-d*w*.5,S[i]+d*w*.5,S[i]+d*w],[r*.96,r,r,r*.96],g['goldz'],n=8,seg=36)
        d=(S[0]-S[1]).normalized(); tube('ho',[S[0]-d*.02,S[0]+d*.05],[.47,.47],g['socket'],n=3,seg=32); d=(S[80]-S[79]).normalized(); tube('mp',[S[80],S[80]+d*.12,S[80]+d*.2],[.09,.10,.15],g['goldz'],n=8,seg=20)
        if not BARE[0]: tube('st',[V((.98,-.62,.10)),V((.40,-.55,-1.30)),V((-.60,-.4,-1.20)),V((-.96,-.22,-.30))],[.05]*4,g['redz'],n=50,seg=10)
    if n=='bird':
        B_(g,[((0,-.16,.10),(.30,.30,.52)),((0,-.24,.34),(.32,.30,.32)),((.02,-.30,.76),(.21,.24,.23)),((0,-.24,.58),(.22,.22,.20)),((0,-.1,-.30),(.20,.18,.30))],'steelz',vox=.022,sm=4); cone('bk',V((.14,-.46,.74)),V((1,-.35,-.25)),.34,.115,g['goldz'],bend=(0,0,-.10),n=12,seg=12); ball('ey',(.13,-.50,.82),(.045,.03,.045),g['glowz'])
        for s in(-1,1):
            for i in range(7):   # great feathers, fanned from the wrist
                a=math.radians(8+i*17); w=V((s*.86,-.04+.01*i,.92-.02*i)); d=V((s*math.cos(a-.35),0,-math.sin(a-.35)+.25)).normalized(); L_=.98-.05*abs(i-1); u=V((-d.z,0,d.x))*.115; hullp(g,[tuple(w-u+V((0,k,0))) for k in(0,.05)]+[tuple(w+u+V((0,k,0))) for k in(0,.05)]+[tuple(w+d*L_*.75+u*q+V((0,-.02,0))) for q in(-1,1)]+[tuple(w+d*L_)],'ironr','pl')
            for i in range(5): t=i/4; w=V((s*(.22+.66*t),-.20,.46+.44*t)); d=V((s*(.10+.3*t),-.0,-1)).normalized(); u=V((.13,0,0)); hullp(g,[tuple(w-u),tuple(w+u),tuple(w+d*.42-u*.9),tuple(w+d*.42+u*.9),tuple(w+d*.56),tuple(w+V((0,.08,0)))],'steelz','pl')
            tube('ar',[V((s*.12,-.24,.42)),V((s*.50,-.28,.72)),V((s*.92,-.16,.98))],[.17,.15,.11],g['steelz'],n=20,seg=14)
            cone('tn',V((s*.12,-.35,-.42)),V((s*.2,-.3,-1)),.26,.07,g['goldz'],n=8,seg=8)
        for k in range(-2,3): a=k*.24; d=V((math.sin(a),0,-math.cos(a))); w=V((0,-.02,-.44)); u=V((d.z,0,-d.x))*.10; hullp(g,[tuple(w-u),tuple(w+u),tuple(w+d*.62-u*1.2),tuple(w+d*.62+u*1.2),tuple(w+d*.78),tuple(w+V((0,.05,0)))],'ironr','pl')
    cam(g,5.15)
def rn(k,i): return lambda g:(stones,goldstones,shields,spirits)[k-1](g,NAMES[i-1])
