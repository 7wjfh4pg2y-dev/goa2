"""a tressym on Gydion's spellbook: form, light, and a combed coat for the pen (furink.py) to draw"""
import sys,json; from model import *
KEY=(-3.4,-5.2,5.2); PX=int(sys.argv[1]) if len(sys.argv)>1 else 900; NAME=sys.argv[2] if len(sys.argv)>2 else 'tr'
reset(); g={k:mat(k,c) for k,c in dict(fur='#8890b0',ear='#c06a88',feat='#2a9aa0',page='#e8d8b0',cover='#8a1f2a',gold='#e0a030',ruby='#e02040',rib='#2a6ac0',nose='#d06a80').items()}
Rz=lambda a:M.Rotation(math.radians(a),4,'Z'); Ry=lambda a:M.Rotation(math.radians(a),4,'Y'); Rx=lambda a:M.Rotation(math.radians(a),4,'X')
FUR=[]   # (object, part, transform)
def put(o,T): o.matrix_world=T; return o
def fur(name,E,part,T=M(),vox=.026,sm=6): o=blob(name,E,g['fur'],vox=vox,smooth=sm); o.matrix_world=T; FUR.append((o,part,T)); return o
def furtube(name,P,R,part): o=tube(name,P,R,g['fur'],n=60,seg=22); FUR.append((o,part,M())); return o
TOE=[]
both=lambda E:E+[((-c[0],)+tuple(c[1:]),r)+((( e[0][0],-e[0][1],-e[0][2]),) if e else ()) for c,r,*e in E]
# ---- body: sitting tall, turned a little to its right
TB=Rz(14)
body=[((0,-.10,-.20),(.36,.35,.48)),((0,-.20,.06),(.31,.30,.36)),((0,.10,-.72),(.46,.46,.52)),((0,-.26,-.45),(.30,.24,.42))]+both([((.36,.02,-.98),(.27,.42,.36),(0,0,-10)),((.24,-.26,-.10),(.17,.20,.34))])
fur('body',body,'body',TB)
for s in(-1,1):
    T=TB; P=[T@V(p) for p in((s*.21,-.30,-.18),(s*.20,-.38,-.62),(s*.17,-.40,-1.04),(s*.165,-.44,-1.30))]; furtube('leg',P,[.17,.14,.118,.125],'leg')
    fur('paw',[((s*.175,-.52,-1.30),(.145,.18,.11)),((s*.175-.092,-.65,-1.33),(.060,.09,.080)),((s*.175,-.69,-1.325),(.062,.09,.085)),((s*.175+.092,-.65,-1.33),(.060,.09,.080))],'paw',T,vox=.018,sm=3); TOE+=[[T@V((s*.175+q,y,z)) for y,z in((-.70,-1.27),(-.74,-1.325),(-.73,-1.395))] for q in(-.047,.047)]
    fur('hpaw',[((s*.50,-.38,-1.32),(.14,.26,.10)),((s*.50-.065,-.60,-1.335),(.065,.09,.078)),((s*.50+.065,-.60,-1.335),(.065,.09,.078))],'paw',T,vox=.02,sm=3); TOE+=[[T@V((s*.50+q,y,z)) for y,z in((-.665,-1.28),(-.69,-1.33),(-.68,-1.40))] for q in(0,)]
furtube('tail',[TB@V(p) for p in((.20,.45,-1.12),(.75,.36,-1.22),(1.10,-.02,-1.18),(1.16,-.42,-.92),(1.28,-.50,-.56),(1.16,-.44,-.24),(.98,-.42,-.20))],[.13,.15,.16,.165,.16,.12,.03],'tail')
# ---- head
TH=M.Translation((-.03,-.40,.68))@Rz(-7)@Ry(7)@Rx(2)@M.Scale(1.13,4)
skull=[((0,.02,.03),(.50,.44,.43)),((0,-.20,.13),(.36,.26,.26)),((0,-.38,-.02),(.135,.17,.20),(18,0,0)),((0,-.38,-.235),(.13,.14,.085))]+both([((.33,-.10,-.13),(.24,.26,.21)),((.105,-.43,-.145),(.125,.125,.095)),((.20,-.33,.16),(.12,.10,.07),(0,-20,0))])
fur('skull',skull,'head',TH,vox=.02,sm=5)
for s in(-1,1):   # ears: a shell with a hollow in it
    tip=V((s*.47,.02,.80)); a,b=V((s*.10,-.06,.37)),V((s*.47,.02,.17)); bk=V((s*.30,.20,.32)); bm=bmesh.new(); n=14; rows=[]
    for i in range(n+1):
        t=i/n; w=(1-t)**.80; A=a.lerp(tip,t)+V((-s*.035,0,.03))*math.sin(math.pi*t); B=b.lerp(tip,t)+V((s*.05,0,0))*math.sin(math.pi*t); r=[]
        for j in range(13): u=j/12; r.append(bm.verts.new(A.lerp(B,u)+(bk-a.lerp(b,.5)).normalized()*(.20*math.sin(math.pi*u)*(1-t))))
        rows.append(r)
    for r0,r1 in zip(rows,rows[1:]): [bm.faces.new((r0[j],r0[j+1],r1[j+1],r1[j])) for j in range(12)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('ear',bm,g['ear']); put(o,TH)
    # thick furry rim round it
    for A0,q in((a,-s*.035),(b,s*.05)): P=[TH@(A0.lerp(tip,t)+V((q,0,.02))*math.sin(math.pi*t)) for t in(-.08,.2,.45,.7,.88,.97)]; o=tube('rim',P,[.075,.062,.052,.042,.032,.010],g['fur'],n=30,seg=12); FUR.append((o,'ear',M()))
    P=[TH@(a.lerp(b,.5).lerp(tip,t)+(bk-a.lerp(b,.5)).normalized()*(.24*(1-t))) for t in(-.05,.3,.6,.85,1)]; 
# ---- collar
C=[TB@V((.335*math.cos(t),-.17+.335*math.sin(t),.15+.11*math.sin(t))) for t in [2*math.pi*i/24 for i in range(25)]]; tube('col',C,[.042]*3,g['gold'],n=70,seg=10)
bm=bmesh.new(); ell(bm,TB@V((0,-.58,-.10)),(.095,.06,.115),u=8,v=5); obj('gem',bm,g['ruby'],False); tube('bez',[TB@V((.108*math.cos(t),-.56,-.10+.13*math.sin(t))) for t in [2*math.pi*i/16 for i in range(17)]],[.026]*3,g['gold'],n=40,seg=8)
# ---- wings
FE=[]
def feather(p,d,L,w,row,lay,s,curve=.0):
    """a flat blade with a raised quill; p root, d direction in the picture plane"""
    p=V(p); d=V((d[0],0,d[1])).normalized(); n=16; bm=bmesh.new(); R=[]; side=V((-d.z,0,d.x))
    for i in range(n+1):
        t=i/n; c=p+d*L*t+side*curve*L*t*t+V((0,-.05*math.sin(math.pi*t),0)); prof=(min(1,t/.16)**.7)*(1 if t<.60 else max(0,1-((t-.60)/.40)**1.7)**.82)*(.82+.18*t); ww=w*prof+.004
        R.append([bm.verts.new(c+side*ww*k+V((0,.045*abs(k)-.0*k,0))) for k in(-1,-.5,0,.5,1)])
    for a,b in zip(R,R[1:]): [bm.faces.new((a[j],a[j+1],b[j+1],b[j])) for j in range(4)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('fe',bm,g['feat']); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.012; c1=p+d*L+side*curve*L; FE.append((o,p,c1,row,s,side)); return o
def wing(s,lift=1.0,yaw=0):
    S,W=V((s*.20,.26,.02)),V((s*.92,.30,.60*lift)); E=V((s*.60,.34,.12)); arm=spline([S,E,W],20); k0=len(FE)
    ang=lambda a:(s*math.sin(math.radians(a)),math.cos(math.radians(a)))
    for i in range(9):   # primaries, from the wrist: top one nearly upright
        t=i/8; a=2+t*82; L=(.90,.90,.88,.90,.95,1.0,1.0,.97,.93)[i]; r=W.lerp(arm[15],t*.9)+V((0,.10+.022*(8-i) if 0 else .06+.020*i,0)); feather(r,ang(a),L,.125,'p',i,s,curve=-s*.10)
    for i in range(8): t=i/7; a=86+t*56; L=.92-.30*t; r=arm[int(15-14*t)]+V((0,.24+.012*i,0)); feather(r,ang(a),L,.125,'s',i,s,curve=-s*.08)
    for i in range(9): t=i/8; a=4+t*92; L=.56-.06*t; r=W.lerp(arm[11],t)+V((0,.02+.006*i,0)); feather(r,ang(a),L,.085,'c',i,s,curve=-s*.10)
    for i in range(7): t=i/6; a=98+t*46; L=.48-.14*t; r=arm[int(12-11*t)]+V((0,.09+.006*i,0)); feather(r,ang(a),L,.085,'c',i,s,curve=-s*.08)
    for i in range(9): t=i/8; a=12+t*100; L=.30; r=W.lerp(arm[8],t)+V((0,-.03+.004*i,0)); feather(r,ang(a),L,.062,'m',i,s)
    for i in range(6): t=i/5; a=112+t*30; L=.27; r=arm[int(9-8*t)]+V((0,-.0+.004*i,0)); feather(r,ang(a),L,.062,'m',i,s)
    for row,(y_,off) in enumerate(((-.10,.02),(-.15,.075))):
        for i in range(15):
            t=i/14; k=int(20*(1-t*.93)); q_=arm[k]; tn=(arm[min(k+1,20)]-arm[max(k-1,0)]).normalized(); no=V((-tn.z*s*-1,0,tn.x*s*-1)); no=no if no.x*s>0 or no.z<0 else -no; a=10+t*122; feather(q_+V((-s*off*.5,y_+.004*i,off*.8)),ang(a),.19,.055,'m',i,s)
    o=tube('arm',[S+V((0,-.02,0)),E+V((0,.04,.0)),W+V((0,.05,0)),W+V((s*.03,.05,.06))],[.10,.075,.055,.015],g['fur'],n=40,seg=16); FUR.append((o,'arm',M()))
    T=Rz(yaw)
    for f in range(k0,len(FE)): o,p,q,row,s_,sd=FE[f]; o.matrix_world=T; FE[f]=(o,T@p,T@q,row,s_,T.to_3x3()@sd)
    FUR[-1]=(FUR[-1][0],'arm',T); o=FUR[-1][0]; o.matrix_world=T
wing(-1,1.0,6); wing(1,1.0,12)
# ---- the book, open and thick
TK=M.Translation((0,-.12,-1.50))@Rz(5); LN=[]
prof=lambda u:(.11*math.sin(math.pi*min(1,u*1.02))**.75*(1-.35*u)+.015)   # page swell from the gutter out
def block(s):
    n=22; bm=bmesh.new(); X=1.06; Y0,Y1=-.80,.72; top=[]; 
    F=[]; 
    for y in(Y0,Y1): F.append([bm.verts.new((s*X*i/n,y,prof(i/n)-.02)) for i in range(n+1)]+[bm.verts.new((s*X*i/n,y,-.14)) for i in range(n,-1,-1)])
    a,b=F; m=len(a); [bm.faces.new((a[i],a[(i+1)%m],b[(i+1)%m],b[i])) for i in range(m)]; bm.faces.new(a); bm.faces.new(b[::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('pg',bm,g['page'],False); put(o,TK)
    for k in range(6): y=-.70+.24*k; LN.append(('t',[TK@V((s*X*u,y,prof(u)-.012)) for u in [.14+.72*q/16 for q in range(17)]]))
    for k in range(5): z=-.13+.028*k; LN.append(('e',[TK@V((s*X*u,Y0-.004,z+(prof(u)-.02)*(k/5)*1.0)) for u in [q/16 for q in range(17)]]))
for s in(-1,1): block(s)
rb=lambda c,sz,m,bv=.02:put(rbox('cv',(0,0,0),sz,g[m],bev=bv),TK@M.Translation(c))
rb((0,-.04,-.185),(2.30,1.70,.085),'cover',.03)
for s in(-1,1): rb((s*1.05,-.80,-.185),(.24,.20,.115),'gold',.03)
rb((0,-.86,-.185),(.22,.10,.12),'gold',.03)
o=tube('rib',[TK@V(p) for p in((.02,-.60,.02),(.03,-.83,.0),(.05,-.93,-.12),(.02,-.95,-.32),(.08,-.97,-.52))],[.055,.055,.055,.06,.075],g['rib'],n=30,seg=8,flat=.25,nrm=(0,-1,0))
cam=camera((-.2,-8,1.45),(.02,0,-.01),(0,0,1),5.55)
bpy.context.view_layer.update()
passes(f'./p-{NAME}.exr',KEY,PX,6)
# ---- comb the coat
R3=cam.matrix_world.to_3x3(); ci=cam.matrix_world.inverted(); sc=PX/5.55
def pj(p): q=ci@p; return [PX/2+q.x*sc,PX/2-q.y*sc,-q.z]
rng=random.Random(4); ST=[]; dg=bpy.context.evaluated_depsgraph_get(); THi=TH.inverted(); TBi=TB.inverted()
def flow(part,p,n,o):
    if part=='head':
        q=THi@p; d=q-V((0,-.55,-.05)); d=V((d.x*1.0,d.y*1.1,d.z*.9+.05)); 
        if q.z<-.10: d+=V((d.x*.4,0,-.22))
        return TH.to_3x3()@d
    if part=='ear': return TH.to_3x3()@V((.25*(1 if (THi@p).x>0 else -1),0,1))
    if part=='body': q=TBi@p; f=max(0,-q.y)*max(0,q.z+.5); return TB.to_3x3()@V((q.x*.55,.10-.35*f,-1))
    if part in('leg',): return V((0,.12,-1))
    if part=='paw': return V((0,-1,-.35))
    if part=='tail' or part=='arm': return None
D0=dict(head=5200,ear=520,body=4200,leg=1500,paw=0,tail=3400,arm=0)
for o,part,T in FUR:
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); vs=[o.matrix_world@v.co for v in me.vertices]; tr=[tuple(t.vertices) for t in me.loop_triangles]; ar=[((vs[b]-vs[a]).cross(vs[c]-vs[a])).length for a,b,c in tr]
    cnt=D0[part]*(2.2 if part in('body','head') else 1); 
    if part in('tail','arm'): sp=[vs[i] for i in range(0,len(vs)-1,22 if part=='tail' else 16)]; ax=[sum((vs[i+j] for j in range(22 if part=='tail' else 16)),V((0,0,0)))/(22 if part=='tail' else 16) for i in range(0,len(vs)-(22 if part=='tail' else 16)+1,22 if part=='tail' else 16)]
    for a,b,c in rng.choices(tr,ar,k=int(cnt)):
        u,v=rng.random(),rng.random(); 
        if u+v>1: u,v=1-u,1-v
        p=vs[a]*(1-u-v)+vs[b]*u+vs[c]*v; n=((vs[b]-vs[a]).cross(vs[c]-vs[a])).normalized(); nc=R3.transposed()@n
        if part in('tail','arm','ear','leg') and nc.z<0 and len(tr)<4000: pass
        if nc.z<-.12: continue
        if part in('tail','arm'): i=min(range(len(ax)),key=lambda i:(ax[i]-p).length); d=(ax[min(i+1,len(ax)-1)]-ax[max(i-1,0)]); s_=i/len(ax)
        else: d=flow(part,p,n,o); s_=0
        d=d.normalized(); d=(d-n*d.dot(n)); d=(d.normalized() if d.length>.05 else V((0,0,-1)))+n*.30; x,y,z=pj(p); x2,y2,_=pj(p+d*.1)
        q=(THi@p) if part in('head','ear') else (TBi@p); ST.append([part,x,y,z,(x2-x)/(.1*sc),(y2-y)/(.1*sc),nc.x,nc.y,nc.z,q.x,q.y,q.z,s_])
    e.to_mesh_clear()
for s in(-1,1):   # lynx tufts to finish the ears
    for k in range(46):
        u=rng.random()**.8; a,b,t_=V((s*.10,-.06,.37)),V((s*.47,.02,.17)),V((s*.47,.02,.80)); q=t_.lerp(a if k%2 else b,.02+.26*u**1.2); d=(t_+V((s*.035,0,.11))-q).normalized(); x,y,z=pj(TH@q); x2,y2,_=pj(TH@(q+d*.1)); ST.append(['tuft',x,y,z-.1,(x2-x)/(.1*sc),(y2-y)/(.1*sc),.1,.2,.9,q.x,q.y,q.z,1-u])
# ---- things drawn on: eyes, nose, mouth, whiskers, by ray onto the skull
sk=next(o for o,p,_ in FUR if o.name.startswith('skull')); bt=bake(sk)
def on(x,z,lift=.004):
    h=bt.ray_cast(TH@V((x,-2,z)),TH.to_3x3()@V((0,1,0))); p=h[0] if h[0] else TH@V((x,-.3,z)); return pj(p)
FC={'eyes':[],'nose':[on(x,z) for x,z in((-.062,-.045),(-.03,-.030),(.03,-.030),(.062,-.045),(.045,-.082),(.012,-.108),(-.012,-.108),(-.045,-.082))]}
for s in(-1,1):
    # almond: inner corner low, outer corner high
    U=[(.070,.000),(.105,.105),(.185,.172),(.280,.180),(.365,.135)]; L=[(.365,.135),(.335,.045),(.255,-.022),(.155,-.035),(.070,.000)]
    FC['eyes'].append(dict(up=[on(s*x,z) for x,z in U],lo=[on(s*x,z) for x,z in L],c=on(s*.215,.070),r=on(s*.215+.112,.070),b=[on(s*x,z) for x,z in((.05,.075),(.11,.155),(.20,.195),(.30,.185))]))
FC['mouth']=[[on(0,z) for z in(-.105,-.13,-.155)]]+[[on(s*x,z) for x,z in((0,-.155),(.045,-.190),(.105,-.195),(.165,-.160))] for s in(-1,1)]
FC['wh']=[[on(s*x,z)]+[pj(TH@V((s*x2,y2,z2))) for x2,y2,z2 in((.50,-.55,z+.03+dz*.5),(.86,-.45,z+dz))] for s in(-1,1) for x,z,dz in((.15,-.115,.12),(.17,-.145,.0),(.15,-.175,-.13))]
FC['dots']=[on(s*x,z) for s in(-1,1) for x,z in((.075,-.120),(.115,-.118),(.155,-.122),(.09,-.150),(.13,-.150))]
F2=[dict(i=o.pass_index,p=pj(p),q=pj(q),row=row,s=s_,sd=[*(R3.transposed()@sd)][:2]) for o,p,q,row,s_,sd in FE]
FC['toes']=[[pj(p) for p in P] for P in TOE]
FC['pid']=[o.pass_index for o,p,_ in FUR if p=='paw']; FC['lid']=[o.pass_index for o,p,_ in FUR if p=='leg']
json.dump(dict(px=PX,st=ST,fc=FC,fe=F2,ln=[(k,[pj(p) for p in P]) for k,P in LN]),open(f'tr-{NAME}.json','w')); print('strokes',len(ST))
