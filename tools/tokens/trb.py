"""a tressym on Gydion's spellbook: form, light, and a combed coat for the pen (furink.py) to draw"""
import sys,json; from model import *
KEY=(-3.4,-5.2,5.2); PX=int(sys.argv[1]) if len(sys.argv)>1 else 900; NAME=sys.argv[2] if len(sys.argv)>2 else 'trb'
reset(); g={k:mat(k,c) for k,c in dict(fur='#8890b0',ear='#c06a88',feat='#2a9aa0',page='#e8d8b0',cover='#8a1f2a',gold='#e0a030',ruby='#e02040',rib='#2a6ac0',nose='#d06a80').items()}
Rz=lambda a:M.Rotation(math.radians(a),4,'Z'); Ry=lambda a:M.Rotation(math.radians(a),4,'Y'); Rx=lambda a:M.Rotation(math.radians(a),4,'X')
FUR=[]   # (object, part, transform)
def put(o,T): o.matrix_world=T; return o
def fur(name,E,part,T=M(),vox=.026,sm=6): o=blob(name,E,g['fur'],vox=vox,smooth=sm); o.matrix_world=T; FUR.append((o,part,T)); return o
def furtube(name,P,R,part): o=tube(name,P,R,g['fur'],n=60,seg=22); FUR.append((o,part,M())); return o
TOE=[]
both=lambda E:E+[((-c[0],)+tuple(c[1:]),r)+((( e[0][0],-e[0][1],-e[0][2]),) if e else ()) for c,r,*e in E]
# ---- body: sitting tall, turned a little to its right
TB=M.Translation((0,.05,-.12))@M.Scale(1.18,4)
body=[((0,-.05,-.30),(.42,.36,.50)),((0,-.20,-.02),(.36,.30,.34)),((0,.25,-.62),(.50,.50,.44))]+both([((.30,-.16,-.22),(.19,.24,.34)),((.44,.25,-.72),(.26,.36,.30))])
fur('body',body,'body',TB); K=1.28
for s in(-1,1):
    furtube('leg',[TB@V(p) for p in((s*.30,-.26,-.28),(s*.33,-.42,-.55),(s*.33,-.60,-.80),(s*.33,-.70,-.90))],[.21,.185,.165,.16],'leg'); T=M.Translation((s*.39,-.86,-1.11))@Rz(s*-4)@M.Scale(K*1.15,4)
    fur('paw',[((0,0,0),(.145,.18,.11)),((-.092,-.13,-.03),(.060,.09,.080)),((0,-.17,-.025),(.062,.09,.085)),((.092,-.13,-.03),(.060,.09,.080))],'paw',T,vox=.02,sm=3); TOE+=[[T@V((q,y,z)) for y,z in((-.18,.035),(-.225,-.01),(-.22,-.055))] for q in(-.047,.047)]
furtube('tail',[V(p) for p in((.55,.55,-.95),(1.05,.30,-1.0),(1.30,-.35,-1.02),(1.22,-.92,-1.12),(1.0,-1.12,-1.42),(1.10,-1.14,-1.74),(1.32,-1.10,-1.80))],[.15,.16,.165,.165,.16,.12,.02],'tail')
# ---- head
TH=M.Translation((0,-.52,.42))@Rz(-6)@Ry(-6)@Rx(3)@M.Scale(1.52,4)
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
FR=[]
FR.append(tube('col',[TB@V((.40*math.cos(t),-.16+.36*math.sin(t),-.14+.13*math.sin(t))) for t in [2*math.pi*i/24 for i in range(25)]],[.055]*3,g['gold'],n=70,seg=10))
bm=bmesh.new(); ell(bm,TB@V((0,-.60,-.38)),(.125,.08,.15),u=8,v=5); FR.append(obj('gem',bm,g['ruby'],False)); FR.append(tube('bez',[TB@V((.122*math.cos(t),-.58,-.38+.145*math.sin(t))) for t in [2*math.pi*i/16 for i in range(17)]],[.036]*3,g['gold'],n=40,seg=8))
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
    S,W=V((s*.25,.45,.10)),V((s*.97,.42,.97*lift)); E=V((s*.64,.48,.72)); arm=spline([S,E,W],20); k0=len(FE)
    ang=lambda a:(s*math.sin(math.radians(a)),math.cos(math.radians(a)))
    for i in range(9):   # primaries, from the wrist: top one nearly upright
        t=i/8; a=34+t*112; L=(.50,.58,.66,.76,.90,1.06,1.22,1.34,1.38)[i]; r=W.lerp(arm[15],t*.9)+V((0,.10+.022*(8-i) if 0 else .06+.020*i,0)); feather(r,ang(a),L,.135,'p',i,s,curve=-s*.10)
    for i in range(8): t=i/7; a=148+t*26; L=1.40-.35*t; r=arm[int(15-14*t)]+V((0,.24+.012*i,0)); feather(r,ang(a),L,.145,'s',i,s,curve=-s*.08)
    for i in range(9): t=i/8; a=40+t*108; L=.36+.36*t; r=W.lerp(arm[11],t)+V((0,.02+.006*i,0)); feather(r,ang(a),L,.085,'c',i,s,curve=-s*.10)
    for i in range(7): t=i/6; a=150+t*24; L=.74-.14*t; r=arm[int(12-11*t)]+V((0,.09+.006*i,0)); feather(r,ang(a),L,.085,'c',i,s,curve=-s*.08)
    for i in range(9): t=i/8; a=50+t*100; L=.26+.16*t; r=W.lerp(arm[8],t)+V((0,-.03+.004*i,0)); feather(r,ang(a),L,.062,'m',i,s)
    for i in range(6): t=i/5; a=152+t*20; L=.40; r=arm[int(9-8*t)]+V((0,-.0+.004*i,0)); feather(r,ang(a),L,.062,'m',i,s)
    for row,(y_,off) in enumerate(((-.10,.02),(-.15,.075))):
        for i in range(15):
            t=i/14; k=int(20*(1-t*.93)); q_=arm[k]; tn=(arm[min(k+1,20)]-arm[max(k-1,0)]).normalized(); no=V((-tn.z*s*-1,0,tn.x*s*-1)); no=no if no.x*s>0 or no.z<0 else -no; a=60+t*110; feather(q_+V((-s*off*.5,y_+.004*i,off*.8)),ang(a),.19,.055,'m',i,s)
    o=tube('arm',[S+V((0,-.02,0)),E+V((0,.04,.0)),W+V((0,.05,0)),W+V((s*.03,.05,.06))],[.10,.075,.055,.015],g['fur'],n=40,seg=16); FUR.append((o,'arm',M()))
    T=Rz(yaw)
    for f in range(k0,len(FE)): o,p,q,row,s_,sd=FE[f]; o.matrix_world=T; FE[f]=(o,T@p,T@q,row,s_,T.to_3x3()@sd)
    FUR[-1]=(FUR[-1][0],'arm',T); o=FUR[-1][0]; o.matrix_world=T
wing(-1,1.0,3); wing(1,.97,-3)
# ---- two shut tomes
LN=[]
def tome(z,h,m,yaw,W_,D):
    T=M.Translation((.02,-.30,z))@Rz(yaw); f=lambda c,sz,mt,bv=.02:put(rbox('cv',(0,0,0),sz,g[mt],bev=bv),T@M.Translation(c)); f((0,0,0),(W_,D,h),m,h*.30)
    for x in(-.40,-.13,.13,.40): f((x*W_,-.012,0),(.075,D+.02,h+.03),'gold',h*.28)
    for s in(-1,1): f((s*.265*W_,-D/2-.01,0),(.20,.05,h*.42),'gold',.02)
    o=bmesh.new(); ell(o,V((0,-D/2-.01,0)),(.10,.05,h*.30),u=8,v=5); put(obj('gem2',o,g['ruby'],False),T)
tome(-1.43,.40,'cover',4,2.45,1.35); tome(-1.86,.42,'rib',-5,2.7,1.4)
sk0=next(o for o,p,_ in FUR if o.name.startswith('skull')); bpy.context.view_layer.update(); bh=bake(sk0); iN=TH.inverted()
def shell(lo,hi,X,n,m,mt,off,name):   # a plate beaten to the shape of the brow
    bm=bmesh.new(); R=[]
    for i in range(n+1):
        x=-X+2*X*i/n; r=[]
        for j in range(m+1):
            z=lo(x)+(hi(x)-lo(x))*j/m; h=bh.ray_cast(TH@V((x,-2,z)),(TH.to_3x3()@V((0,1,0))).normalized()); p=h[0]+h[1]*off if h[0] else TH@V((x,-.1,z)); r.append(bm.verts.new(p))
        R.append(r)
    for a,b in zip(R,R[1:]): [bm.faces.new((a[j],a[j+1],b[j+1],b[j])) for j in range(m)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj(name,bm,g[mt]); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.05; q.offset=0; FR.append(o); return o
lo=lambda x:.225-.17*max(0,1-abs(x)/.085)+.10*abs(x)-.10*max(0,abs(x)-.24); hi=lambda x:.375-.42*max(0,abs(x)-.10)**1.5
shell(lo,hi,.37,60,12,'gold',.050,'helm')
def hb(p,d=.05): h=bh.ray_cast(TH@V((p[0],-2,p[1])),(TH.to_3x3()@V((0,1,0))).normalized()); return (h[0]+h[1]*d) if h[0] else TH@V((p[0],-.2,p[1]))
FR.append(tube('ridge',[hb((0,.07),.09),hb((0,.18),.12),hb((0,.30),.12),hb((0,.37),.10)],[.012,.045,.05,.03],g['gold'],n=20,seg=8))
for s in(-1,1):
    FR.append(tube('trim',[hb((s*x,lo(s*x)+.012),.075) for x in(.09,.17,.25,.32,.36)],[.022]*3,g['gold'],n=30,seg=7))
    FR.append(tube('horn',[hb((s*.03,.335),.08),TH@V((s*.115,-.36,.43)),TH@V((s*.185,-.34,.58)),TH@V((s*.165,-.32,.74)),TH@V((s*.09,-.31,.84))],[.05,.062,.055,.036,.004],g['gold'],n=30,seg=10))
    c=hb((s*.35,.17),.07); bm=bmesh.new(); ell(bm,c,(.085,.06,.085),u=8,v=5); FR.append(obj('stud',bm,g['ruby'],False))
    for k in range(5): d=V((s*(.04+.035*k),-.04,-.62-.05*(k%2))); FR.append(tube('tas',[c+V((s*(k-2)*.022,-.02,-.05)),c+d*.5+V((s*(k-2)*.035,-.03,0)),c+d*.95+V((s*(k-2)*.05,.0,0))],[.030,.040,.010],g['cover'],n=14,seg=7))
bm=bmesh.new(); ell(bm,hb((0,.262),.14),(.062,.04,.085),u=8,v=5); FR.append(obj('gem3',bm,g['ruby'],False))
cam=camera((0,-8,1.0),(0,0,-.03),(0,0,1),5.55)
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
D0=dict(head=7600,ear=520,body=4600,leg=1500,paw=0,tail=3400,arm=0)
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
sk=next(o for o,p,_ in FUR if o.name.startswith('skull')); bt=bh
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
FC['pid']=[o.pass_index for o,p,_ in FUR if p=='paw']; FC['front']=[o.pass_index for o in FR]; FC['lid']=[o.pass_index for o,p,_ in FUR if p=='leg']
json.dump(dict(px=PX,st=ST,fc=FC,fe=F2,ln=[(k,[pj(p) for p in P]) for k,P in LN]),open(f'tr-{NAME}.json','w')); print('strokes',len(ST))
