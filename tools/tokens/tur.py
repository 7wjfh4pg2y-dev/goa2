from lib import *
def tmats():
    g={}; RING[0]=mat('ring','#2a1410')
    g['rust']=mat('rust','#c8642c',col2='#8c3a1a',axis=2,a0=-.9,a1=.9); g['plate']=mat('plate','#d9762f',col2='#9a3f1b',axis=2,a0=-.8,a1=.8); g['steel']=mat('steel','#93a0b4'); g['dsteel']=mat('dsteel','#4c566b'); g['bore']=mat('bore','#120a10')
    g['brass']=mat('brass','#e8a83a'); g['furn']=mat('furn','#ffd23a',col2='#ff8a14',axis=2,a0=-.3,a1=.1); g['iron']=mat('iron','#343c50'); g['hole']=mat('hole','#2a0f0c'); g['wood']=mat('wood','#8a4a26')
    g['fire']=fire(); g['smoke']=mat('smoke','#e9e2d6'); return g
def lathe(name,prof,mt,seg=8,rot=0,mtx=None,cap=True):
    """profile [(z,r)] spun round Z; seg=8 = the Turret's eight-sided castings"""
    bm=bmesh.new(); rg=[[bm.verts.new((r*math.cos(2*math.pi*(k+rot)/seg),r*math.sin(2*math.pi*(k+rot)/seg),z)) for k in range(seg)] for z,r in prof]
    for a,b in zip(rg,rg[1:]):
        for k in range(seg): bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
    if cap: bm.faces.new(rg[0][::-1]); bm.faces.new(rg[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj(name,bm,mt,smooth=seg>12)
    if mtx is not None: o.matrix_world=mtx
    return o
def ball(name,c,r,mt,rot=(0,0,0)): bm=bmesh.new(); ell(bm,c,r,rot,u=(20 if max(r if hasattr(r,'__len__') else (r,))<.8 else 72),v=(12 if max(r if hasattr(r,'__len__') else (r,))<.8 else 44)); return obj(name,bm,mt)
def along(p,d,up=(0,0,1)):
    d=V(d).normalized(); q=d.to_track_quat('Z','Y'); return M.Translation(p)@q.to_matrix().to_4x4()
def gear(name,mtx,r,mt,teeth=12,spokes=5,th=.06):
    O=[]; pts=[]
    for i in range(teeth*4): a=2*math.pi*i/(teeth*4); q=r*(1.0 if i%4 in(1,2) else .84); pts.append((q*math.cos(a),q*math.sin(a)))
    bm=bmesh.new(); inn=r*.64; n=len(pts); A=[];
    for z in (-th/2,th/2): A.append(([bm.verts.new((x,y,z)) for x,y in pts],[bm.verts.new((inn*math.cos(2*math.pi*i/n),inn*math.sin(2*math.pi*i/n),z)) for i in range(n)]))
    for i in range(n):
        j=(i+1)%n
        for z in (0,1): bm.faces.new((A[z][0][i],A[z][0][j],A[z][1][j],A[z][1][i]))
        for k in (0,1): bm.faces.new((A[0][k][i],A[0][k][j],A[1][k][j],A[1][k][i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj(name,bm,mt,False); o.matrix_world=mtx; O.append(o)
    for i in range(spokes): a=2*math.pi*i/spokes; o=rbox('spoke',(0,0,0),(r*.74,r*.12,th*.7),mt,bev=.004); o.matrix_world=mtx@M.Rotation(a,4,'Z')@M.Translation((r*.36,0,0)); O.append(o)
    o=lathe('hub',[(-th,r*.2),(th,r*.2)],mt,16); o.matrix_world=mtx; O.append(o); return O
def shield(g,sgn,mtx,h=1.0,w=.62,curve=.34):
    """one of the two ear-shaped plates: thick, curved, nibbled at the rim, bolted"""
    random.seed(11+sgn); O=[]; N=22; rim=[]
    # a kidney of cut iron: flat facets, a bite out of the inner edge where the barrel passes, torn chips
    out=[(.02,.50),(.24,.50),(.40,.43),(.50,.30),(.52,.10),(.48,-.08),(.51,-.16),(.46,-.30),(.34,-.43),(.18,-.50),(.0,-.48),(-.16,-.42),(-.26,-.33),(-.20,-.27),(-.27,-.20),(-.16,-.10),(-.13,.04),(-.20,.16),(-.36,.24),(-.40,.36),(-.30,.44),(-.14,.50)]
    for u,v in out: rim.append(((u+random.uniform(-.018,.018))*w,(v+random.uniform(-.015,.015))*h))
    bm=bmesh.new(); L=[]
    for s in (1,.7,.4): L.append([bm.verts.new((sgn*(u*s),curve*((u*s/w*2)**2*.5+(v*s/h*2)**2*.42),v*s)) for u,v in rim])
    c=bm.verts.new((0,0,0))
    for a,b in zip(L,L[1:]):
        for i in range(N): bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i]))
    for i in range(N): bm.faces.new((L[2][i],L[2][(i+1)%N],c))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('plate',bm,g['plate']); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.13; m.offset=0; b=o.modifiers.new('b','BEVEL'); b.width=.022; b.segments=2; b.limit_method='ANGLE'; o.matrix_world=mtx; O.append(o)
    for i in (1,3,5,8,10,12,17,20): u,v=rim[i]; u*=.82; v*=.84; y=curve*((u/w*2)**2*.5+(v/h*2)**2*.42); o=ball('bolt',(sgn*u,y-.055,v),(.035,.025,.035),g['brass']); o.matrix_world=mtx; O.append(o)
    for (u,v) in ((.12,.05),(.18,-.12),(.05,-.2)): y=curve*((u/w*2)**2*.5+(v/h*2)**2*.42); o=ball('hole',(sgn*u*w*1.6,y-.052,v*h),(.03,.012,.03),g['hole']); o.matrix_world=mtx; O.append(o)
    for (u,v,a,bb,rr) in ((.20,.24,.34,.22,8),(.16,-.26,.26,.30,-14)):   # riveted patches
        y=curve*((u/.5)**2*.5+(v/.5)**2*.42); o=rbox('patch',(0,0,0),(a*w,.05,bb*h*.7),g['steel' if v<0 else 'rust'],bev=.012); o.matrix_world=mtx@M.Translation((sgn*u*w,y-.075,v*h))@M.Rotation(math.radians(rr*sgn),4,'Y')@M.Rotation(sgn*curve*1.1*u*2,4,'Z'); O.append(o)
        for q in (-1,1):
            for t in (-1,1): k=ball('pb',(0,0,0),(.022,.02,.022),g['brass']); k.matrix_world=o.matrix_world@M.Translation((q*a*w*.38,-.03,t*bb*h*.26)); O.append(k)
    return O
def cannon(g,root,d,L=1.7,r=.13,mz=.25,ml=.46,flash=False,bands=2):
    """barrel from root along d, ending in the slotted eight-sided muzzle"""
    O=[]; T=along(root,d); add=O.append
    add(lathe('col0',[(0,r*2.0),(.18,r*2.0),(.24,r*1.6),(.34,r*1.55)],g['dsteel'],8,.5,T)); add(lathe('barrel',[(.2,r*1.15),(L-ml*.8,r)],g['steel'],28,0,T))
    for i in range(bands): z=.62+(L-ml-.75)*(i+.6)/bands; add(lathe('band',[(z,r*1.34),(z+.15,r*1.34)],g['rust'],8,.5,T))
    z0=L-ml; add(lathe('muz',[(z0-.08,mz*.62),(z0,mz*.98),(L-.10,mz),(L-.10,mz*1.13),(L,mz*1.13),(L,mz*.76),(L-.05,mz*.73)],g['rust'],8,.5,T,cap=False)); add(lathe('inn',[(L-.05,mz*.73),(L-.34,mz*.70)],g['bore'],8,.5,T,cap=False)); add(lathe('bore',[(L-.33,mz*.72),(L-.325,.01)],g['bore'],8,.5,T,cap=False))
    for k in range(8):
        a=2*math.pi*k/8
        for z in (z0+.10,z0+.22): o=rbox('slot',(0,0,0),(.03,mz*.34,.055),g['hole'],bev=.012); o.matrix_world=T@M.Rotation(a,4,'Z')@M.Translation((mz*.925,0,z)); add(o)
    return O
def stack(g,p,h=1.0,lean=(.15,0)):
    """the crooked chimney with its cone hat"""
    p=V(p); lx,ly=lean; O=[]; pts=[p,p+V((lx*.6,ly,h*.22)),p+V((lx*.1,ly,h*.38)),p+V((lx*.5,ly,h*.62)),p+V((lx*1.2,ly,h*.80)),p+V((lx*.7,ly,h*.98))]
    O.append(tube('pipe',pts,[.075,.075,.075,.06,.05,.05],g['rust'],n=40,seg=12,ridge=(12,.05))); a=pts[2]; b=pts[3]; T=along(a,b-a); l=(b-a).length
    O.append(lathe('can',[(-.04,.14),(-.04,.17),(.04,.17),(.04,.145),(l-.02,.145),(l-.02,.17),(l+.05,.17),(l+.05,.1)],g['plate'],12,0,T))
    for k in range(6):
        for z in (.12,l*.5,l-.12): o=ball('hole',(0,0,0),(.012,.026,.026),g['hole']); o.matrix_world=T@M.Rotation(k*math.pi/3,4,'Z')@M.Translation((.146,0,z)); O.append(o)
    q=pts[5]; O.append(lathe('hat',[(0,.20),(.03,.205),(.16,.05),(.19,.02)],g['rust'],10,0,along(q,pts[5]-pts[4]+V((0,0,.2))))); return O,q
def body(g,c=(0,0,0),s=1.0):
    c=V(c); O=[]; add=O.append
    add(rbox('house',c+V((0,.32,.02)),(.62,.78,.62),g['dsteel'],bev=.09)); add(rbox('lid',c+V((0,.36,.36)),(.70,.86,.12),g['iron'],bev=.03,rot=(-4,0,0)))
    for x in (-.18,0,.18): add(rbox('rib',c+V((x,.40,.44)),(.07,.62,.06),g['steel'],bev=.015,rot=(-4,0,0)))
    return O
def neck(g,c,h=.62,r=.24,slots=10):
    c=V(c); O=[lathe('nk',[(0,r*1.45),(.08,r*1.45),(.12,r*1.05),(h-.10,r),(h-.06,r*1.3),(h,r*1.3)],g['dsteel'],16,0,M.Translation(c))]
    for k in range(slots): a=2*math.pi*k/slots; o=rbox('fin',(0,0,0),(.06,.05,h-.24),g['steel'],bev=.012); o.matrix_world=M.Translation(c+V((0,0,h/2)))@M.Rotation(a,4,'Z')@M.Translation((r*1.08,0,0)); O.append(o)
    return O
def base(g,c,r=1.0,n=12):
    c=V(c); O=[lathe('bs',[(-.18,r*1.02),(-.02,r*1.02),(.02,r*.97),(.04,r*.7),(.07,r*.42),(.10,r*.4)],g['rust'],n,.5,M.Translation(c)),lathe('bs2',[(.0,r*.72),(.055,r*.70)],g['iron'],n*2,0,M.Translation(c))]
    for k in range(n): a=2*math.pi*(k)/n; O.append(lathe('nut',[(0,.075),(.07,.07)],g['brass'],6,0,M.Translation(c+V((math.cos(a)*r*.84,math.sin(a)*r*.84,.02)))))
    return O
def furnace(g,c,r=.26,h=.5):
    c=V(c); O=[lathe('fb',[(-h/2,r*.8),(-h*.2,r),(h*.2,r),(h/2,r*.82)],g['wood'],14,0,M.Translation(c))]
    for z in (-h*.38,h*.38): O.append(lathe('hoop',[(z-.03,r*.99),(z+.03,r*.99)],g['iron'],14,0,M.Translation(c)))
    return O
