"""Snorri's runes, a second way of seeing them: 5 the ancestors, 6 the giants' relics, 8 the wyrm (7, the agates, is painted in mkb.py)"""
from rn import *
def m2_(g):
    rmats(g)
    for n,c in dict(kinz='#5a78b4',brdz='#c8c4ec',wyrmz='#30b8a0',wyrmb='#f0c060',relic='#7a90a0').items(): g[n]=mat(n,c)
def lock(g,P,R,mt='brdz',T=None,flat=.75): o=tube('lk',P,R,g[mt],n=34,seg=14,flat=flat); T is None or setattr(o,'matrix_world',T); return o
def face(g,T,mouth=False,angry=1):
    K=Ink(g,T); b_=lambda E,m='kinz',v=.022,s=3: K.add(B_(g,E,m,vox=v,sm=s,T=T))
    b_([((0,.15,.35),(.74,.60,.56)),((0,-.30,.40),(.56,.26,.26)),((0,-.62,.06),(.135,.20,.30)),((0,-.76,-.17),(.19,.19,.135)),((0,-.20,-.50),(.52,.40,.40))]+two([((.30,-.50,.265),(.33,.19,.105),(0,-20*angry,0)),((.16,-.66,-.18),(.10,.13,.10)),((.43,-.42,-.12),(.25,.24,.19),(0,24,0)),((.70,.0,.10),(.12,.26,.30))]))
    for s in(-1,1):
        K.add(B_(g,[((s*.315,-.545,.085),(.205,.12,.120),(0,s*-14*angry,0))],'socket',vox=.014,sm=2,T=T)); B_(g,[((s*.305,-.64,.080),(.142,.03,.066),(0,s*-16*angry,0))],'glowz',vox=.009,sm=2,T=T)
        for P_,r in(([(.06,.42),(.09,.54),(.20,.58)],.016),([(.10,.30),(.13,.42)],.014),([(.44,.02),(.56,-.02),(.64,.06)],.012),([(.46,-.02),(.60,-.09)],.011),([(.24,-.12),(.32,-.24),(.44,-.30)],.015)): K.line([(s*x,z) for x,z in P_],r,(.1,1,.7,.08),18)
    if mouth: B_(g,[((0,-.62,-.56),(.19,.16,.17))],'socket',vox=.018,T=T)
def tash(g,T,spread=.62,drop=-.70,r=.15):
    for s in(-1,1): lock(g,[(s*.04,-.80,-.34),(s*.26,-.82,-.42),(s*spread*.8,-.70,-.52),(s*spread,-.60,drop)],[r*.8,r,r*.7,.02],T=T)
def rays(g): pass
def ancestor(g,n):
    m2_(g); T=M.Translation(V((0,0,-.12)))
    if n=='axe':   # the war-father: the axe is his helm, its haft his nose-guard; the beard comes to two edges
        face(g,T); tash(g,T,.60,-.66)
        for s in(-1,1):
            for x0,xm,x1,z1,r in((.50,.62,.34,-1.62,.20),(.32,.42,.36,-1.72,.20),(.13,.20,.33,-1.66,.18)): lock(g,[(s*x0,-.44,-.42),(s*xm,-.58,-.90),(s*(xm+x1)*.5,-.56,-1.30),(s*x1,-.44,z1)],[r,r*1.1,r*.72,.02],T=T)
            plate(g,'goldz',[(s*.20,-1.34,-.74),(s*.56,-1.30,-.74),(s*.54,-1.16,-.76),(s*.22,-1.20,-.76)],dep=.35,bev=.03,T=T)
            plate(g,'steelz',[(s*.10,.50,-.62),(s*.52,.66,-.50),(s*1.14,.34,-.30),(s*1.48,.72,-.24),(s*1.52,1.10,-.24),(s*1.30,1.62,-.30),(s*.56,1.10,-.50),(s*.10,1.22,-.62)],dep=.20,bev=.07,T=T); plate(g,'goldz',[(s*.24,.72,-.68),(s*.62,.78,-.58),(s*.88,.94,-.50),(s*.62,1.02,-.58),(s*.24,1.06,-.68)],dep=.08,bev=.03,T=T)
        plate(g,'goldz',[(-.15,.10,-.86),(.15,.10,-.86),(.19,.60,-.78),(.19,1.36,-.74),(0,1.70,-.72),(-.19,1.36,-.74),(-.19,.60,-.78)],dep=.22,bev=.06,T=T); discz(g,(0,-.90,.86),.11,.06,'ruby',T,20)
        lathe('cap',prof([(.30,.80),(.50,.78),(.74,.62),(.90,.36),(.96,.02)],20),g['ironr'],36,mtx=T@M.Translation(V((0,.06,.0))))
    if n=='bird':   # the far-seer: an eagle's head drawn down over the brow, wings at the temples, a beard of feathers
        face(g,T); tash(g,T,.52,-.60,.12)
        cone('bk',V((0,-.62,.52)),V((0,-1,-.30)),.78,.25,g['goldz'],bend=(0,.10,-.42),n=18,seg=16).matrix_world=T
        B_(g,[((0,-.02,.66),(.66,.60,.36)),((0,-.40,.60),(.36,.36,.24))]+two([((.24,-.52,.70),(.22,.16,.08),(0,-24,0))]),'steelz',vox=.022,T=T)
        for s in(-1,1):
            ball('ey',(s*.24,-.68,.63),(.075,.04,.06),g['glowz']).matrix_world=T
            for i in range(6):
                a=math.radians(74-i*19); w=V((s*.60,-.10-.02*i,.62-.10*i)); d=V((s*math.cos(a),-.05,math.sin(a))); L_=1.16-.13*i; u=V((-d.z*s,0,d.x*s))*.15; hullp(g,[tuple(w-u*.7+V((0,k,0))) for k in(0,.08)]+[tuple(w+u*.7+V((0,k,0))) for k in(0,.08)]+[tuple(w+d*L_*.72+u*q+V((0,-.04,0))) for q in(-1,1)]+[tuple(w+d*L_)],'goldz' if i==0 else 'steelz' if i%2 else 'ironr','pl').matrix_world=T
        for row,(z,k) in enumerate(((-1.10,3),(-.82,4),(-.56,5))):
            for i in range(k): x=(i-(k-1)/2)*.27; hullp(g,[(x-.15,-.42-.10*row,z+.34),(x+.15,-.42-.10*row,z+.34),(x-.15,-.50-.10*row,z-.10),(x+.15,-.50-.10*row,z-.10),(x,-.50-.10*row,z-.36),(x,-.30,z+.2)],'brdz','pl').matrix_world=T
    if n=='anvil':   # the smith-father: the anvil has become his crown; a beard forged square and banded
        face(g,T,angry=.5); tash(g,T,.66,-.58,.16)
        plate(g,'steelz',[(-1.62,1.42,-.40),(-1.36,1.12,-.40),(-.94,.88,-.50),(-.60,.78,-.62),(.72,.78,-.62),(.96,.94,-.56),(1.36,1.06,-.56),(1.36,1.50,-.56),(.76,1.56,-.62),(-.70,1.56,-.62),(-.80,1.46,-.56)],dep=.80,bev=.09,T=T)
        plate(g,'ironr',[(-.66,.42,-.60),(.66,.42,-.60),(.56,.82,-.60),(-.56,.82,-.60)],dep=.7,bev=.06,T=T); plate(g,'goldz',[(-.80,.36,-.68),(.80,.36,-.68),(.76,.54,-.68),(-.76,.54,-.68)],dep=.7,bev=.05,T=T); plate(g,'goldz',[(-.32,1.00,-.70),(.40,1.00,-.70),(.40,1.36,-.70),(-.32,1.36,-.70)],dep=.10,bev=.03,T=T)
        for i in range(5): x=(i-2)*.25; plate(g,'brdz',[(x-.12,-1.50,-.52),(x+.12,-1.50,-.52),(x+.12,-.48,-.60),(x-.12,-.48,-.60)],dep=.3,bev=.06,T=T)
        for z in(-.90,-1.30): plate(g,'goldz',[(-.68,z-.07,-.66),(.68,z-.07,-.66),(.68,z+.07,-.66),(-.68,z+.07,-.66)],dep=.4,bev=.035,T=T)
        pass
    if n=='horn':   # the caller: great curling horns, cheeks full, the note already in his mouth
        face(g,T,mouth=True,angry=-.2); B_(g,two([((.44,-.50,-.22),(.27,.24,.25))]),'kinz',vox=.022,T=T); tash(g,T,.70,-.40,.13)
        for s in(-1,1):
            P=[(s*.52,-.10,.62),(s*1.00,-.12,1.02),(s*1.50,-.16,.90),(s*1.62,-.24,.34),(s*1.36,-.34,-.08),(s*1.06,-.42,.10),(s*1.12,-.46,.36)]; tube('hn',P,[.30,.30,.27,.22,.16,.10,.02],g['bonez'],n=90,seg=26,ridge=(13,.10)).matrix_world=T; S=spline([V(p) for p in P],90); d=(S[8]-S[6]).normalized(); tube('bd',[S[7]-d*.10,S[7]+d*.10],[.35,.35],g['goldz'],n=3,seg=28).matrix_world=T
            for k,(cx,cz,R0,r0) in enumerate(((.60,-1.02,.30,.17),(.25,-1.36,.24,.15))):   # the beard rolls outward into scrolls, like his horns
                sp=[(s*(cx+R0*(1-.105*i)*math.cos(math.radians(150+48*i))),-.52-.03*i,cz+R0*(1-.105*i)*math.sin(math.radians(150+48*i))) for i in range(9)]; lock(g,[(s*(.20+.28*(1-k)),-.44,-.52)]+sp,[r0]+[r0*(1-.09*i) for i in range(9)],T=T,flat=.9)
        plate(g,'goldz',[(-.70,.46,-.56),(.70,.46,-.56),(.62,.74,-.50),(0,.92,-.52),(-.62,.74,-.50)],dep=.6,bev=.06,T=T); discz(g,(0,-.62,.68),.10,.06,'ruby',T,20); lathe('cap',prof([(.50,.74),(.72,.62),(.88,.36),(.94,.02)],16),g['ironr'],36,mtx=T@M.Translation(V((0,.06,.0))))
    cam(g,4.75)
def relic(g,n):
    m2_(g); BARE[0]=True; spirits(g,n); mp=dict(oakz='relic',steelz='relic',ironr='relic',bonez='relic',wrapz='relic')
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.data.materials and o.data.materials[0].name.split('.')[0] in mp: o.data.materials[0]=g['relic']
        if o.type=='CAMERA': bpy.data.objects.remove(o) if False else None
def wyrm(g,n):
    m2_(g)
    W=dict(axe=[(-.10,0,-1.66),(.16,-.1,-1.20),(-.14,.1,-.75),(.14,-.1,-.30),(-.10,.10,.12),(-.70,.0,.06),(-1.40,.0,-.22),(-1.58,-.05,.62),(-1.30,.0,1.36),(-.62,.12,.82),(0,.14,.56),(.70,-.12,.20),(1.40,.0,-.22),(1.58,.05,.62),(1.30,0,1.36),(.60,-.14,.88),(.06,-.16,.96),(0,-.18,1.42)],
        bird=[(-.62,0,-1.62),(-.10,-.1,-1.30),(.40,.0,-1.56),(.16,.1,-.86),(-.22,-.05,-.34),(-.62,.12,.0),(-1.05,.0,-.42),(-1.22,0,.10),(-1.58,0,.06),(-1.52,0,.60),(-1.74,0,1.20),(-1.10,.05,1.10),(-.40,.14,.44),(.22,-.10,-.10),(.72,.1,-.02),(1.05,0,-.42),(1.22,0,.10),(1.58,0,.06),(1.52,0,.60),(1.74,0,1.20),(1.02,-.06,1.02),(.26,-.18,.50),(-.06,-.20,1.02),(.34,-.22,1.36)],
        anvil=[(-.30,.1,-.30),(-.44,0,.22),(.52,-.1,.20),(.40,0,-.56),(.98,0,-.92),(.80,0,-1.30),(-.80,.0,-1.30),(-.98,0,-.92),(-.34,.1,-.62),(-.30,-.12,.02),(-1.00,0,.36),(-1.66,0,.92),(-.90,.0,1.12),(.40,0,1.14),(1.46,0,1.10),(1.44,0,.56),(.80,.0,.52)],
        horn=[(-1.56,0,1.10),(-1.46,0,.40),(-1.12,0,-.40),(-.36,0,-.96),(.56,-.04,-.86),(1.18,-.08,-.18),(1.30,-.10,.72),(.62,-.16,1.12),(.10,-.1,.66),(.44,.10,.24),(1.06,.12,.42),(1.62,.10,.98)])[n]
    k=len(W); base=dict(axe=.155,bird=.140,anvil=.165,horn=.20)[n]; R=[.03]+[base*(.55+.45*min(1,i/3)) for i in range(1,k-1)]+[base*.95]
    if n=='horn': R=[.05,.10,.16,.22,.27,.30,.28,.24,.21,.19,.18,.18]
    tube('wy',W,R,g['wyrmz'],n=260,seg=22,ridge=(k*5,.13)); S=spline([V(p) for p in W],260)
    for i in range(10,256,5):   # crest along the back
        t=(S[i+1]-S[i-1]).normalized(); u=V((-t.z,0,t.x)); r=lerp1(R,i/260); cone('cr',S[i]+u*r*.8,u+t*-.5,r*1.0,r*.42,g['wyrmb'],n=5,seg=8)
    h=S[260]; t=(S[260]-S[256]).normalized(); H=M.Translation(h)@V(t).to_track_quat('Z','Y').to_matrix().to_4x4(); b=base*1.5
    a=math.atan2(t.x,t.z); H=M.Translation(h+V((0,-.06,0)))@M.Rotation(a,4,'Y')
    B_(g,[((0,0,.05),(b*.95,b*.8,b*.9)),((0,-.02,b*1.5),(b*.62,b*.55,b*1.0))]+two([((b*.55,-b*.55,b*.45),(b*.42,b*.25,b*.30))]),'wyrmz',vox=.016,T=H)
    for s in(-1,1): ball('ey',(s*b*.50,-b*.78,b*.62),(b*.26,b*.12,b*.17),g['glowz']).matrix_world=H; cone('hn',V((s*b*.6,0,-.02)),V((s*.8,0,-1)),b*1.7,b*.34,g['wyrmb'],n=10,seg=10).matrix_world=H; ball('no',(s*b*.24,-b*.50,b*2.2),(b*.10,b*.08,b*.10),g['inkz']).matrix_world=H
    cam(g,4.75)
def bare(g,n): rmats(g); BARE[0]=True; spirits(g,n)
def rn2(k,i): return lambda g:{5:ancestor,6:relic,8:wyrm,9:bare}[k](g,NAMES[i-1])
