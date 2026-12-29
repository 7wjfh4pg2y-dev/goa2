from bd import *
def gm_():
    g=bm_(); g['glass']=mat('glass','#2f8a96',col2='#123a52',axis=2,a0=-1,a1=1); g['rimg']=mat('rimg','#7fd8de'); g['bone2']=mat('bone2','#f0dcb0'); g['au']=mat('au','#ffcf3a',col2='#e08a14',axis=2,a0=-1,a1=1); g['aud']=mat('aud','#c9780f'); g['pearl']=mat('pearl','#fff0f4'); g['gem']=mat('gem','#ff3b5c')
    for i,(c,e) in enumerate((('#d7e0fb','#9fb0ea'),('#c2cffa','#8798e0'),('#f0f4ff','#bccaf6'))): g[f's{i}']=mat(f's{i}',c,col2=e,axis=2,a0=-1.0,a1=.9)
    g['ball']=mat('ball','#4a5270'); g['hat']=mat('hat','#5a4436',col2='#33241f',axis=2,a0=-.3,a1=.6); g['hair']=mat('hair','#d61f2b'); g['fog']=mat('fog','#fbfcf4'); g['fog2']=mat('fog2','#9fc0c8'); g['shadow']=mat('shadow','#150f1c'); g['eye']=mat('eye','#fff27a'); return g
def skullhead(g,mt='bone2',jaw=.36,ember=True):
    O=[]; sk=[((0,.05,.36),(.66,.70,.58)),((0,-.30,.36),(.52,.40,.40)),((0,-.36,-.24),(.34,.28,.20)),((0,-.30,-.02),(.46,.34,.26))]
    for s in (1,-1): sk+=[((s*.44,-.38,-.10),(.17,.24,.13),(0,s*-20,0)),((s*.52,.0,.10),(.14,.34,.24))]
    O.append(blob('skull',sk,g[mt],vox=.028,smooth=6)); O.append(blob('in',[((0,-.12,.05),(.46,.30,.32)),((0,-.24,-.50),(.30,.24,.34))],g['dark'],vox=.05))
    for s in (1,-1):
        bm=bmesh.new(); ell(bm,(s*.275,-.60,.05),(.215,.18,.175),(0,-s*14,0)); O.append(obj('sock',bm,g['dark']))
        if ember: bm=bmesh.new(); ell(bm,(s*.26,-.80,.035),(.085,.04,.085)); O.append(obj('ember',bm,g['fire']))
        O.append(blob('brow',[((s*.31,-.66,.235),(.29,.13,.08),(0,-s*24,0)),((s*.10,-.71,.13),(.13,.11,.08),(0,-s*24,0))],g[mt],vox=.028,smooth=3)); bm=bmesh.new(); ell(bm,(s*.055,-.62,-.20),(.05,.13,.10),(0,s*20,0)); O.append(obj('nose',bm,g['dark']))
    R=M.Translation((0,.05,-.25))@M.Rotation(jaw,4,'X')@M.Translation((0,-.05,.25)); j=blob('jaw',[((0,-.36,-.60),(.27,.22,.12)),((0,-.46,-.64),(.20,.14,.11)),((.25,-.10,-.50),(.09,.26,.13)),((-.25,-.10,-.50),(.09,.26,.13))],g[mt],vox=.028,smooth=6); j.matrix_world=R; O.append(j)
    for i in range(6):
        a=(i-2.5)*.27; x=math.sin(a)*.33; y=-.30-math.cos(a)*.30; bm=bmesh.new(); ell(bm,(x,y,-.41),(.050,.05,.105)); O.append(obj('tu',bm,g['tooth'])); bm=bmesh.new(); ell(bm,(x*.90,y+.02,-.50),(.046,.05,.085)); o=obj('tl',bm,g['tooth']); o.matrix_world=R; O.append(o)
    return O
def group(O,mtx): e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.matrix_world=mtx; return e
def fring(g,r=1.10,n=26,y=.35,seed=3,ln=(.22,.52)):
    random.seed(seed); E=[]
    for k in range(n*2): a=math.pi*k/n; E.append(((math.cos(a)*r,y,math.sin(a)*r),.17))
    for k in range(n):
        a=2*math.pi*k/n+random.uniform(-.06,.06); L=random.uniform(*ln)*(1.25 if math.sin(a)>0 else .95); tw=.42
        for q in range(9): f=q/9; b=a+tw*f*f*.6; R=r+.05+L*f; E.append(((math.cos(b)*R,y,math.sin(b)*R),max(.03,.135*(1-f)**.8)))
    return blob('flame',E,g['fire'],vox=.026,smooth=3)
def puffs(g,L,flat=.8,mt=None):
    """billows: a fat middle with round bulges budding off its upper side"""
    for i,(x,y,z,r) in enumerate(L):
        E=[((x,y,z),(r*.92,r*flat,r*.88))]; random.seed(i*7+1); n=6
        for k in range(n): a=math.radians(-20+220*k/(n-1)+random.uniform(-8,8)); q=r*random.uniform(.40,.52); E.append(((x+math.cos(a)*r*.68,y-.04,z+math.sin(a)*r*.62),(q,q*.9,q)))
        blob('smk',E,g[mt or f's{i%3}'],vox=max(.028,r*.05),smooth=9)
def swirl(g,c,r,a0,tw,mt='shadow',w=.022): x,y,z=c; return tube('sw',[(x+r*(1-.82*k/22)*math.cos(math.radians(a0+tw*k/22)),y,z+r*(1-.82*k/22)*math.sin(math.radians(a0+tw*k/22))) for k in range(23)],[w*.5,w,w,w*.5],g[mt],n=70,seg=6)
