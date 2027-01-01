"""Snorri's agates as real split stones. geo.py <1-4> <px> <samples> = a true render; go(g,k) = the same model for the pen pipeline.
Polished bands step down like terraces into a hollow in the shape of the rune, and crystal grows out of it."""
import sys,numpy as np,cv2; from mk import *
PP='./'; U=1.83
HUE={1:('#1c0308','#5c0a18','#b81428','#f0503c','#ffc8a0','#fff4e4','#ff5a48'),2:('#030a28','#0a2668','#1758c0','#3aa4f4','#b8e8ff','#f6feff','#38b8ff'),3:('#02180f','#06402e','#0f8054','#3cc878','#c4f6a8','#faffe8','#48f0a0'),4:('#200a02','#642404','#c4600a','#ffa41c','#ffe48c','#fffdec','#ffb428')}
SEQ=[1,2,1,3,2,1,5,3,2,1,4,2,1,0,1,0]   # which colour each ring takes, from the hollow outwards
EDG=np.array([0,.055,.115,.20,.255,.345,.41,.445,.52,.60,.665,.70,.78,.855,.90,.955,1.01])
def noise(n,s,seed): r=np.random.RandomState(seed); k=max(1,int(s/3)); a=cv2.GaussianBlur(r.randn(n//k+2,n//k+2).astype(np.float32),(0,0),s/k); a=cv2.resize(a,(n,n),interpolation=cv2.INTER_CUBIC); return (a-a.mean())/a.std()
def shape(k,N):   # the silhouette, in a square of side 2U, y down: drawn plainly, so it still reads once crystal has grown in it
    m=np.zeros((N,N),np.uint8); p=lambda P:np.round((np.array(P)+1)*N/2*16).astype(np.int32); fill=lambda P:cv2.fillPoly(m,[p(P)],255,cv2.LINE_AA,4)
    if k==1:
        a=np.radians(-28); c,s_=np.cos(a),np.sin(a); T=lambda P:[(x*c-y*s_,x*s_+y*c-.03) for x,y in P]; fill(T([(-.075,-.62),(.0,-.72),(.075,-.62),(.085,.70),(-.085,.70)]))
        for q in(-1,1): fill(T([(q*.05,-.20),(q*.24,-.17),(q*.44,.02),(q*.58,.06),(q*.655,-.12),(q*.67,-.34),(q*.655,-.54),(q*.56,-.74),(q*.42,-.66),(q*.24,-.50),(q*.05,-.47)]))
    if k==2:
        h=[(.0,-.24),(.10,-.22),(.24,-.32),(.42,-.50),(.76,-.60),(.66,-.45),(.815,-.38),(.68,-.27),(.775,-.14),(.60,-.09),(.645,.06),(.45,.05),(.42,.18),(.26,.14),(.15,.20),(.13,.34),(.31,.62),(.17,.585),(.10,.70),(.0,.63)]; fill(h+[(-x,y) for x,y in h[::-1]])
        cv2.circle(m,tuple(int(v) for v in p([(.0,-.36)])[0]),int(.135*N/2*16),255,-1,cv2.LINE_AA,4); fill([(-.12,-.36),(.12,-.36),(.17,-.16),(-.17,-.16)]); fill([(.05,-.485),(.18,-.46),(.315,-.35),(.285,-.27),(.20,-.315),(.06,-.27)])
    if k==3: fill([(-.80,-.30),(-.70,-.14),(-.50,.0),(-.24,.07),(-.15,.10),(-.13,.25),(-.22,.33),(-.42,.36),(-.46,.58),(-.18,.58),(-.10,.53),(.16,.53),(.24,.58),(.52,.58),(.48,.36),(.28,.33),(.19,.25),(.21,.10),(.36,.04),(.50,-.06),(.70,-.10),(.70,-.38),(-.34,-.40),(-.38,-.33)])
    if k==4:
        C=spline([V((x,0,y)) for x,y in((-.68,-.44),(-.60,-.10),(-.38,.24),(.02,.38),(.38,.20),(.55,-.14),(.58,-.42))],80); Rr=[.034,.050,.080,.122,.168,.215,.330]; L=[];R_=[]
        for i,q in enumerate(C): t=(C[min(i+1,80)]-C[max(i-1,0)]).normalized(); w=lerp1(Rr,i/80); L.append((q.x-t.z*w,q.z+t.x*w)); R_.append((q.x+t.z*w,q.z-t.x*w))
        fill(L+R_[::-1]); fill([(-.785,-.52),(-.575,-.555),(-.56,-.45),(-.77,-.415)]); fill([(.215,-.53),(.955,-.515),(.935,-.405),(.235,-.42)])
        m[:]=cv2.warpAffine(m,cv2.getRotationMatrix2D((N/2,N/2),24,.92),(N,N))
    z={1:.80,2:.88,3:.84,4:.84}[k]; m=cv2.warpAffine(m,np.float32([[z,0,N/2*(1-z)+{1:.01,4:-.02}.get(k,0)*N],[0,z,N/2*(1-z)+{1:.015,2:-.005,3:-.02,4:-.01}[k]*N]]),(N,N),flags=cv2.INTER_AREA)
    return (cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),N*.0028)>.5).astype(np.uint8)
def field(k,N):
    q=shape(k,N); c=(np.arange(N)+.5)/N*2-1; x,y=np.meshgrid(c,c); R=np.hypot(x,y); h=N/2; d=cv2.distanceTransform(1-q,cv2.DIST_L2,5)/h; di=cv2.distanceTransform(q,cv2.DIST_L2,5)/h; sc=N/1000
    rim=.885+.022*noise(N,32*sc,k+5); t=np.clip(d/(np.maximum(rim-R,0)+d+1e-3),0,1); w=.10*noise(N,85*sc,k+11)+.035*noise(N,26*sc,k+12); u=np.clip(t+w*np.clip(d/.12,0,1)*.30*(1-t*.6),0,1)
    bi=np.clip(np.searchsorted(EDG,u.ravel(),side='right').reshape(u.shape)-1,0,len(SEQ)-1); bi=np.where(q>0,-1,bi); bi=np.where(R>rim,99,bi); return dict(q=q,lip=(d>0)&(d<.030),x=x,y=y,R=R,d=d,di=di,u=u,bi=bi,rim=rim,N=N)
def chunk(N,n=150):   # broken rock: flat facets, each tipped its own way
    r=np.random.RandomState(2); a=r.uniform(0,6.283,n); R=r.uniform(.84,1.12,n); P=np.stack([R*np.cos(a),R*np.sin(a)],1); c=(np.arange(N)+.5)/N*2-1; x,y=np.meshgrid(c,c); D=np.full((N,N),9.,np.float32); o=np.zeros((N,N),np.float32)
    for (px,py) in P: e=np.hypot(x-px,y-py); v=r.uniform(-.05,.10)+(x-px)*r.uniform(-1.1,1.1)+(y-py)*r.uniform(-1.1,1.1); k=e<D; o=np.where(k,v,o); D=np.where(k,e,D)
    return cv2.GaussianBlur(o.astype(np.float32),(0,0),N*.0022)+.008*noise(N,N*.006,5)
def height(F,k):   # towards the eye is negative
    N=F['N']; sc=N/1000; b=F['bi']; n=len(SEQ); lev=np.where(b==99,-.30,np.where(b<0,.62,.34-.60*(np.clip(b,0,n)+1)/n)); lev=np.where(F['lip'],-.12,lev); H=cv2.GaussianBlur(lev.astype(np.float32),(0,0),2.4*sc); H=np.where(b==99,H-chunk(N)+1.1*np.clip(F['R']-.93,0,1)**1.0,H); H=H+np.where((b>=0)&(b<99),.006*noise(N,60*sc,8),0); return H
def mesh_part(name,F,H,sel,mt,col=None):
    N=F['N']; ii,jj=np.nonzero(sel[:-1,:-1]); V0=ii*N+jj; Q=np.stack([V0,V0+N,V0+N+1,V0+1],1); use,inv=np.unique(Q,return_inverse=True); Q=inv.reshape(Q.shape); X=F['x'].ravel()[use]*U; Z=-F['y'].ravel()[use]*U; Y=H.ravel()[use]; co=np.stack([X,Y,Z],1).astype(np.float32)
    me=bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index',Q.ravel().astype(np.int32)); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start',np.arange(0,Q.size,4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(Q),bool)); me.update(calc_edges=True)
    if col is not None: a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c=np.concatenate([col.reshape(-1,3)[use],np.ones((len(use),1))],1).astype(np.float32); a.data.foreach_set('color',c.ravel())
    me.materials.append(mt); return link(bpy.data.objects.new(name,me))
def crystals(F,k,mt,seed=4,cols=None):
    """a carpet of small points right up to the wall, then the big ones shouldering up through it"""
    r=np.random.RandomState(seed+k); di=F['di']; N=F['N']; ys,xs=np.nonzero(di>.012); O=[]; P=[]; BX={}
    def near(px,py,rad,f):
        a,b=int(px*12),int(py*12); return any((px-x)**2+(py-y)**2<((rad+c)*f)**2 for i in range(a-2,a+3) for j in range(b-2,b+3) for x,y,c in BX.get((i,j),()))
    for lay,(f,cnt) in enumerate(((.62,9000),(.60,30000))):
        o=r.permutation(len(xs))[:cnt]; o=o[np.argsort(-di[ys[o],xs[o]]*(.5+r.rand(len(o))))] if lay==0 else o
        for i in o:
            y,x=ys[i],xs[i]; D=di[y,x]; rad=float(np.clip(.52*D,.0,.088)*r.uniform(.8,1.1)) if lay==0 else float(r.uniform(.017,.034)); px,py=F['x'][y,x],F['y'][y,x]
            if (lay==0 and rad<.030) or D<rad*(1.05 if lay==0 else .80) or near(px,py,rad,f): continue
            BX.setdefault((int(px*12),int(py*12)),[]).append((px,py,rad)); P.append((px,py,rad,lay))
    for px,py,rad,lay in P:
        R_=rad*U*(1.16 if lay==0 else 1.28); L=(R_*r.uniform(2.0,3.2)+.36) if lay==0 else R_*r.uniform(1.5,3.0)+.10; t=.17 if lay==0 else .26; lean=V((r.uniform(-t,t),-1,r.uniform(-t,t))).normalized(); base=V((px*U,.62,-py*U)); top=base+lean*L; a0=r.uniform(0,6.28); ax=lean.orthogonal().normalized(); bx=lean.cross(ax); bm=bmesh.new(); off=V((r.uniform(-.35,.35),0,r.uniform(-.35,.35)))*R_; cl=bm.loops.layers.float_color.new('Col') if cols is not None else None
        rg=[[bm.verts.new(base+lean*l+(ax*math.cos(a0+TAU*i/6)+bx*math.sin(a0+TAU*i/6))*R_*s*(1+.16*math.sin(i*2.1+a0))) for i in range(6)] for l,s in((0,.92),(L-R_*r.uniform(.8,1.3),1.))]; tip=bm.verts.new(top+off); hh={v:0. for v in rg[0]}; hh.update({v:.45 for v in rg[1]}); hh[tip]=1.
        for i in range(6): j=(i+1)%6; bm.faces.new((rg[0][i],rg[0][j],rg[1][j],rg[1][i])); bm.faces.new((rg[1][i],rg[1][j],tip))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if cl is not None:
            tone=r.uniform(-.12,.12)+(.30 if lay else .10)
            for f_ in bm.faces:
                q=r.uniform(-.16,.16)
                for l_ in f_.loops: h=np.clip(hh[l_.vert]+tone+q,0,1); c=cols[0]*(1-min(1,h*2))+cols[1]*min(1,h*2) if h<.5 else cols[1]*(2-2*h)+cols[2]*(2*h-1); l_[cl]=(*c,1)
        O.append(obj('ice',bm,mt,False))
    return O
def pmat(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    for q,v in k.items():
        if q!='attr': b.inputs[q.replace('_',' ')].default_value=v
    if k.get('attr'): a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs[0],b.inputs['Base Color'])
    return m
def real(k,px,sm):
    reset(); F=field(k,820); H=height(F,k); C=[np.array(hexc(c)[:3]) for c in HUE[k]]; b=F['bi']; n=len(SEQ); col=np.stack([C[i] for i in SEQ]+[C[3]]+[C[0]])[np.where(b==99,n+1,np.where(b<0,n,b))]
    fine=np.abs((F['u']*58+.25*noise(820,9,3))%1-.5)*2; sh=(.70+.42*np.clip(fine*1.5,0,1))*(1+.10*noise(820,50,9)); col=np.where((b>=0)[...,None],col*sh[...,None],col); col=np.where(F['lip'][...,None],C[5]*.96,col); ro=b==99; g1=(.17+.012*noise(820,40,21)+.012*noise(820,5,22))[...,None]*np.array([1.,.95,1.12]); col=np.clip(np.where(ro[...,None],g1,col),0,1)
    mesh_part('band',F,H,(b>=0)&(b<99),pmat('band',attr=1,Roughness=.16,Coat_Weight=.6,Coat_Roughness=.05,Subsurface_Weight=.12,Subsurface_Scale=.06),col); mesh_part('rock',F,H,ro,pmat('rock',attr=1,Roughness=.85),col); e=C[6]; mesh_part('floor',F,H,b<0,pmat('floor',Base_Color=(*C[1],1),Emission_Color=(*e,1),Emission_Strength=.10))
    crystals(F,k,pmat('cry',attr=1,Roughness=.04,Transmission_Weight=.25,IOR=1.6,Emission_Color=(*e,1),Emission_Strength=.10,Coat_Weight=1.),cols=(C[2],C[3]*.7+C[4]*.3,C[5]))
    camera((0,-8,0),(0,0,0),(0,0,1),2*U*1.0); light('AREA',(-5.0,-3.6,4.8),900,'#fff4e4',1.0); light('AREA',(-1.0,-6.5,3.4),90,'#ffffff',.7); light('AREA',(4.6,-4.0,-2.6),110,'#90a8ff',3.5); light('AREA',(0,-7,1.5),70,'#ffffff',5)
    s=bpy.context.scene; s.cycles.use_denoising=True; render(PP+f'geo-{k}.png',px,sm)
def go(g,k):
    km(g); F=field(k,760); H=height(F,k); b=F['bi']
    np.savez(PP+f'geo-{k}.npz',u=F['u'],bi=b,q=F['q'],lip=F['lip'],di=F['di'],R=F['R'],rim=F['rim'])
    for n in('lipa','aga','agb','agc','agd','age','agf','rocka','crya','floora'): g[n]=mat(n,'#888888')
    for i,c in enumerate(SEQ): 
        if ((b==i)&~F['lip']).any(): mesh_part('bd',F,H,(b==i)&~F['lip'],g[('aga','agb','agc','agd','age','agf')[c]])
    mesh_part('lp',F,H,F['lip'],g['lipa']); mesh_part('rk',F,H,b==99,g['rocka']); mesh_part('fl',F,H,b<0,g['floora']); crystals(F,k,g['crya']); camera((0,-8,0),(0,0,0),(0,0,1),4.6)
if __name__=='__main__': real(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
