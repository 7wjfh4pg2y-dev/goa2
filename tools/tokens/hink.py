"""ink for the dead: flat tones, solid blacks, contour hatching, veins, moss and chips; then a night of its own behind each"""
import sys,numpy as np,cv2; from PIL import Image
import ink; from ink import hx,st,P; from backs import B
SC=sys.argv[1]; d=ink.go(SC,ret=True); al,C,idx,names,lit,H,W=[d[k] for k in 'al C idx names lit H W'.split()]; S=W/1000; INK=hx('#0c0914'); rs=np.random.RandomState(3); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),max(s,.3)); M=lambda *q:np.isin(idx,[i for i,m in names.items() if m in q])&on
def noise(s,sx=None): n=cv2.GaussianBlur(rs.randn(H//2,W//2).astype(np.float32),(0,0),sigmaX=max(.5,(sx or s)/2),sigmaY=max(.5,s/2)); n=cv2.resize(n,(W,H)); return n/n.std()
def edge(a): e=np.zeros((H,W),bool); e[:,1:]|=a[:,1:]!=a[:,:-1]; e[1:]|=a[1:]!=a[:-1]; return e
def hat(ang,gap,w): a=np.radians(ang); q=(xx*-np.sin(a)+yy*np.cos(a))/(gap*S)+.3*noise(24*S); return 1-st(np.abs(q%1-.5)-w,-.05,.05)
on=al>.5; tone=blur(np.clip(lit,0,1),1.4*S); tone=np.where(np.isin(idx,[i for i,m in names.items() if m=='tomb']),np.maximum(tone,.17),tone); FL=('flesh','flesh2'); GLW={'z7':'#ffb040','z8':'#5af0ff','z9':'#ff7a1c','z1':'#ffb040','z2':'#5af0ff','z3':'#d8ff50','z4':'#ff8a2a','z5':'#fff04a','z6':'#ff3a4a'}[SC]
PAL={'inkz':'#0c0914 #0c0914 #0c0914 #0c0914','flesh':'#17301f #357a3a #7cc84a #dcf79a','flesh2':'#14304a #2a7a80 #5cc4a0 #ccf8cc','claw':'#4a3320 #a07a40 #ead08a #fff8d8','bonez':'#5a3a30 #b89468 #f4e4b8 #ffffff','tomb':'#2a2440 #665a80 #aca0c0 #ece4f4','cuffz':'#3a0616 #8a1226 #e22c36 #ff9a80','studz':'#262a40 #667090 #b8c4d8 #ffffff','maw':'#14040c #3a0a1c #6a1430 #9a2a48','tong':'#5a1030 #a82a4c #ee5a78 #ffb8b8','eyew':'#8a6a70 #dccab0 #fffbe6 #ffffff','eyer':'#7a0a10 #c81a18 #ff3a24 #ff9a60','hairz':'#4a0a4a #a81a7c #ff3aa0 #ffb0d8','cwood':'#1c0a24 #4c2050 #84407c #c884b0','cwood2':'#160820 #3a1844 #683264 #a86a98','cone':'#141424 #33344e #5c6086 #a8b0d8','ringz':'#20223a #565c80 #9aa4c4 #f0f6ff','ironz':'#1a1c30 #464e70 #8490b4 #e0ecff','darkz':'#08060e #08060e #120e1c #241c34','dirt':'#180b12 #3c1f18 #6a3c22 #94602f','vinyl':'#0a0912 #262338 #56527c #c4c0ec','vest':'#06060e #12121f #262a42 #7480b0','trimz':'#4a3020 #a8823c #f0d488 #fffbe0','torn':'#26263e #5c5e80 #9ca0c4 #eceeff','grassz':'#0a2a1c #1c6a30 #4ab83c #c0f070'}
if SC in('z4','z5','z6'): PAL.update({'cwood':'#08060e #191224 #30243e #7c6a90','cwood2':'#060409 #110c1a #221a30 #5e5074'})
if SC=='z4': PAL['flesh']='#0e3a3c #2a8a78 #7ee0b0 #e4ffdc'
if SC=='z5': PAL['flesh2']='#2a1a5a #6a58b0 #b0a4ec #f0ecff'
PAL['polish']='#08060e #1c1430 #3c2c5c #c8b8f0'
if SC=='z8': PAL['flesh2']='#122038 #245a7c #4aa4b8 #b8f0e4'; PAL['tomb']='#1c1838 #4a4478 #8c88b8 #dcdcf8'
if SC=='z9': PAL['vest']='#1a0c30 #3c1f66 #6a40a4 #b48cee'; PAL['tomb']='#1c1420 #4a3a4c #8a7888 #dccad0'; PAL['trimz']='#5a5870 #b4b4c8 #ffffff #ffffff'
PAL={k:[hx(c) for c in v.split()] for k,v in PAL.items()}; PAL['tomb'][0]=PAL['tomb'][0]*.55+PAL['tomb'][1]*.45; col=np.zeros((H,W,3),np.float32)
for m,p in PAL.items():
    q=M(m)
    if not q.any(): continue
    t=tone+(.10 if m in FL+('hairz','bonez','claw','eyew') else .04); z=np.zeros((H,W,3),np.float32)+p[0]
    for l,c in zip((.13,.40,.76),p[1:]): k=st(t,l-.022,l+.022)[...,None]; z=z*(1-k)+c*k
    col=np.where(q[...,None],z,col)
pen=np.zeros((H,W),np.float32); F=M(*FL); HD=M('vinyl','vest','trimz','torn','tomb','cwood','cwood2','ironz','ringz','cuffz','cone','dirt','studz')
# light from behind catching the far edges
rim=(st(C[...,0]*.78+C[...,1]*.10-C[...,2]*.60,.22,.27)*M('flesh','flesh2','tomb','cuffz','hairz','cwood','cwood2','bonez')*(tone<.5)*(0 if SC=='z5' else .85)*np.where(F,cv2.distanceTransform(on.astype(np.uint8),cv2.DIST_L2,5)<15*S,1))[...,None]; col=col*(1-rim)+hx(GLW)*rim
# flesh: rot, veins, pores
rot=st(noise(12*S)+.5*noise(4*S),1.52,1.60)*F; q=rot[...,None]*.85; col=col*(1-q)+(hx('#4a1c4a')*(1-st(tone,.38,.42)[...,None])+hx('#8a3a6e')*st(tone,.38,.42)[...,None])*q; e_=st(noise(13*S)*0+blur(rot,1.5*S),.15,.4)*(1-st(blur(rot,1.5*S),.55,.8)); pen=np.maximum(pen,e_*F*.75)
pass
pen=np.maximum(pen,st(noise(1.7*S),2.15,2.5)*st(noise(20*S),-.2,.7)*(F|HD|M('bonez'))*.85); pen=np.maximum(pen,st(noise(1.1*S,14*S),2.4,2.8)*M('tomb','ironz','cuffz','ringz','cone')*.8)
if SC=='z4': rg=np.abs((np.hypot(xx-W/2,yy-H*.508)/(5.6*S))%1-.5); q=((rg<.16)*M('vinyl')*(tone>.2)*.6)[...,None]; col=col*(1-q)+hx('#07060c')*q
# wood grain, stone cracks, moss
pen=np.maximum(pen,st(noise(15*S,1.2*S)+.3*noise(30*S,5*S),1.5,1.95)*M('cwood','cwood2')*.85); q=(st(-noise(15*S,1.2*S),1.7,2.1)*M('cwood','cwood2')*(tone>.3)*.5)[...,None]; col=col*(1-q)+hx('#e0a0c4')*q
ck=np.abs(noise(30*S)+.22*noise(7*S)+.05*noise(2.5*S)); gt=st(noise(56*S),-.2,.1)*M('tomb'); pen=np.maximum(pen,(1-st(ck,.030,.05))*gt); q=(st(ck,.055,.068)*(1-st(ck,.095,.11))*gt*(tone>.3)*.8)[...,None]; col=col*(1-q)+hx('#fff4ff')*q
q=(st(noise(9*S)+.6*noise(3*S)+.9*C[...,1],2.25,2.35)*M('tomb'))[...,None]; col=col*(1-q)+(hx('#2a6a34')*(1-st(tone,.36,.42)[...,None])+hx('#74c040')*st(tone,.36,.42)[...,None])*q
wx=xx+26*S*noise(60*S); wy=yy+26*S*noise(60*S); dl=np.abs(((wy-.10*wx+8*S*noise(22*S))/(15*S))%1-.5); pen=np.maximum(pen,(1-st(dl-.05*np.clip(1.6-tone,.5,1.6),.0,.05))*st(noise(12*S,34*S),.15,.6)*M('dirt')*.85)
# hatching round the form
vx,vy=-C[...,1],-C[...,0]; ts=blur(tone,3*S); pen=np.maximum(pen,hat(-52,5.7,np.clip(.36-.75*ts,0,.26)*np.where(M('tomb'),.55,1))*(F|HD|M('hairz','claw','bonez'))*(ts<.5)*.95); pen=np.maximum(pen,hat(34,5.6,np.clip(.25-1.4*ts,0,.21))*(F|(HD&~M('tomb'))|M('hairz'))*.95)
# joints, folds, outlines
sid=cv2.medianBlur(np.where(on,idx,0).astype(np.uint16),3).astype(np.int32); IK=M('inkz')
if IK.any():   # brush lines take no outline of their own
    from scipy.ndimage import distance_transform_edt as edt
    ii_=edt(IK,return_distances=False,return_indices=True); sid=sid[ii_[0],ii_[1]]; C=C[ii_[0],ii_[1]]
od=cv2.distanceTransform((~edge(sid)).astype(np.uint8),cv2.DIST_L2,5)/S; wv=np.clip(1+.45*noise(24*S),.4,1.9); lw=np.where(M('hairz'),.42,np.where(M('dirt'),.8,1.0)); pen=np.maximum(pen,(1-st(od,1.8*wv*lw,1.8*wv*lw+1))*on)
Cb=blur(C,1.0*S); DR=M('dirt'); dn=np.maximum(np.abs(Cb-np.roll(Cb,int(2*S)+1,0)).max(-1),np.abs(Cb-np.roll(Cb,int(2*S)+1,1)).max(-1))>np.where(F,.20,np.where(DR,.26,.34)); n_,L_,q_,_=cv2.connectedComponentsWithStats((dn&on&~M('grassz','darkz','glowz','hairz','inkz')).astype(np.uint8),connectivity=8); ok=np.hypot(q_[:,2],q_[:,3])>22*S; ok[0]=False; pen=np.maximum(pen,st(blur(ok[L_],.8*S),.30,.58)*.95*np.clip(1.25-ts,.35,1))
q=((od>2.6)*(od<4.4+1.4*noise(5*S))*M('tomb','cwood','cwood2','ironz','cuffz')*(tone>.42)*.75)[...,None]; col=col*(1-q)+hx('#fff0f4')*q
k=np.array([-.42,.52,.74]); k/=np.linalg.norm(k); q=(st(C@k,.968,.974)*M('vinyl','trimz','studz','ironz','ringz','eyew','claw','cone','tong','cuffz'))[...,None]; col=col*(1-q)+q
# hair: long lights that follow the lock
hl=(st(C@k,.90,.93)*(1-st(C@k,.985,.99))*M('hairz')*(tone>.3))[...,None]; col=col*(1-.75*hl)+hx('#ffd0ec')*.75*hl
hs=np.abs(noise(16*S,1.6*S)); 
col=col*(1-pen[...,None])+INK*pen[...,None]
G=M('glowz')
if G.any():
    gl=np.clip(blur(G,16*S)*3.2+blur(G,6*S)*1.0,0,.9)*on*(~G); col=col*(1-gl[...,None])+(1-(1-col)*(1-hx('#30d8ff' if SC=='z8' else '#7aff3a')))*gl[...,None]; dg=cv2.distanceTransform(G.astype(np.uint8),cv2.DIST_L2,5)/S; q=st(dg,*((.8,2.2) if SC=='z8' else (2.5,5)))[...,None]; col=np.where(G[...,None],hx('#50e8ff' if SC=='z8' else '#9aff3a')*(1-q)+hx('#ffffff')*q,col)
# ---- behind
b=B(W,31,'#000000'); r=np.random.RandomState(9)
def tree(x,y,s,a,w,dep,co):
    if dep==0 or s<.03: return
    x2,y2=x+np.sin(a)*s,y-np.cos(a)*s; b.mix(b.poly([(x-w*np.cos(a),y-w*np.sin(a)),(x+w*np.cos(a),y+w*np.sin(a)),(x2+w*.62*np.cos(a),y2+w*.62*np.sin(a)),(x2-w*.62*np.cos(a),y2-w*.62*np.sin(a))]),co)
    for q in((-.55,.35) if dep>1 else (.2,)): tree(x2,y2,s*r.uniform(.62,.82),a+q+r.uniform(-.2,.2),w*.62,dep-1,co)
def bat(x,y,s,a=0):
    hw=[(0,.42),(.07,.22)]+[(.07+.25*k,.20-.13*np.sin(np.pi*k)) for k in(.25,.5,.75)]+[(.32,.26)]+[(.32+.30*k,.26-.24*k-.13*np.sin(np.pi*k)) for k in(.25,.5,.75)]+[(.62,.06)]+[(.62+.38*k,.06-.10*k-.12*np.sin(np.pi*k)) for k in(.25,.5,.75)]+[(1.0,-.02),(.80,-.30),(.58,-.42),(.34,-.24),(.16,-.12),(.11,-.34),(.03,-.20)]; Pt=hw+[(-u,v) for u,v in hw[::-1]]; c,q=np.cos(a),np.sin(a); b.mix(b.poly([(x+s*(u*c-v*q),y+s*(u*q+v*c)) for u,v in Pt]),INK)
if SC in('z1','z7'):   # a sick orange evening, the moon low and huge behind crosses
    b.mix(b.x*0+1,'#c8380e'); f=b.y+.05*b.n(.14,.7)
    for y0,co in((-.62,'#e85a10'),(-.28,'#ff8a1c'),(.04,'#ffb834'),(.30,'#ffe07a')): b.mix(b.soft(f-y0),co)
    R=np.hypot(b.x+.42,b.y+.40); b.mix(b.soft(.47-R),'#fff2b0'); b.mix(b.soft(.47-R)*st(b.n(.06),.8,.9),'#ffd66a'); b.mix(b.edge((R<.47).astype(np.float32),.008),'#a82a0a')
    b.hatch(np.clip(-.30-f,0,.6)*1.1,-14,'#6a1210',.026,.34,.9); b.dots(np.clip(.38-np.abs(f+.05)*.7,0,.4),'#ff7a14',.034)
    from backs import ridge; m=b.poly(ridge(b,.34,.05,.5,4)); b.mix(m,'#6a1a2e')
    for x,y,s,a in((-.86,.36,.16,-.14),(.80,.34,.20,.12),(1.0,.40,.13,-.1),(-.62,.36,.10,.1)): c,q=np.cos(a),np.sin(a); g_=lambda u,v:(x+s*(u*c-v*q),y+s*(u*q+v*c)); b.mix(b.poly([g_(-.14,.6),g_(-.14,-.45),g_(-.55,-.45),g_(-.55,-.75),g_(-.14,-.75),g_(-.14,-1.2),g_(.14,-1.2),g_(.14,-.75),g_(.55,-.75),g_(.55,-.45),g_(.14,-.45),g_(.14,.6)]),'#3a0c24')
    tree(1.02,.62,.38,-.18,.045,6,'#2a0a1e'); tree(-1.10,.60,.34,.22,.040,6,'#2a0a1e'); m=b.poly(ridge(b,.52,.04,.5,8)); b.mix(m,'#2a0a1e'); [bat(*q) for q in((.62,-.42,.115,.16),(.30,-.78,.075,-.2))]; b.fr('#3a0812',.95,1.4,.5)
if SC=='z8':   # the riff lands: a violet storm and one bolt down onto the stone
    b.mix(b.x*0+1,'#3c0a4c'); f=b.y+.06*b.n(.16,.6)
    for y0,co in((-.70,'#6a1068'),(-.34,'#a81a78'),(.02,'#e0307c'),(.30,'#ff6a7a')): b.mix(b.soft(f-y0),co)
    b.hatch(np.clip(-.20-f,0,.6)*1.0,-14,'#1c0630',.026,.34,.9); b.dots(np.clip(.36-np.abs(f+.02)*.7,0,.38),'#c0186e',.034)
    from backs import ridge
    def bolt(P,w):
        for k,co in((2.6,'#7a3af0'),(1.6,'#35d8f0'),(.75,'#ffffff')):
            m=np.zeros((H,W),np.float32)
            for i,(p,q) in enumerate(zip(P,P[1:])): m=np.maximum(m,b.line([p,q],w*k*(1-.45*i/len(P))))
            b.mix(m,co,.9 if k<2 else .5)
    bolt([(.50,-1.25),(.36,-.86),(.54,-.80),(.36,-.52),(.50,-.46),(.42,-.10)],.050); bolt([(.36,-.86),(.16,-.80),(.10,-.62),(-.06,-.54)],.020); bolt([(.54,-.80),(.72,-.66),(.70,-.48),(.92,-.36)],.022)
    b.mix(b.poly(ridge(b,.36,.05,.5,4)),'#4a0e50'); tree(1.02,.62,.38,-.18,.045,6,'#1e0628'); tree(-1.10,.60,.34,.22,.040,6,'#1e0628'); b.mix(b.poly(ridge(b,.52,.04,.5,8)),'#1e0628'); b.fr('#1a0428',.95,1.4,.5)
if SC=='z9':   # the crowd behind it, against the pyro
    b.mix(b.x*0+1,'#ff7a14'); cx,cy=.05,.18; R=np.hypot(b.x-cx,b.y-cy); th=np.arctan2(b.y-cy,b.x-cx); r4=np.random.RandomState(4); kk=34; ai=(th+np.pi+.02*np.sin(R*14))/(2*np.pi)*kk; ii=np.floor(ai).astype(int)%kk; wd=(.20+.26*r4.rand(kk))[ii]; ray=1-st(np.abs(ai%1-.5)-wd,-.03,.03); b.mix(ray,'#d8260c'); b.mix(ray*(1-st(np.abs(ai%1-.5)-wd*.45,-.03,.03)),'#7a0c12',.9); tr=np.abs((th/(2*np.pi)*22)%1-.5)*2; b.mix(b.soft(.66+.13*tr-R),'#ffb01e'); b.mix(b.soft(.50+.10*tr-R),'#ffe678')
    b.dots(np.clip(.42-np.abs(R-.66)*1.4,0,.4),'#ff7a14',.034)
    def fan(x,y,s,a,co,kind):
        c,q=np.cos(a),np.sin(a); g_=lambda u,v:(x+s*(u*c-v*q),y+s*(u*q+v*c)); L_=lambda P,w:b.mix(b.line([g_(*p) for p in P],w*s),co)
        L_([(0,2.4),(0,.5)],.36); b.mix(b.poly([g_(-.34,.5),g_(-.38,-.05),(g_(.38,-.05)),g_(.32,.5)]),co); L_([(-.30,.3),(-.55,.0),(-.2,-.05)],.18)
        if kind: L_([(-.29,.0),(-.36,-.62)],.17); L_([(.30,.0),(.40,-.50)],.15); L_([(-.10,-.0),(-.10,-.14)],.2); L_([(.11,.0),(.11,-.12)],.2)
        else: [L_([(u,.0),(u*1.5,-.6+.5*abs(u))],.16) for u in(-.3,-.1,.1,.3)]
    for row,(y,co,s) in enumerate(((.12,'#9a1a10',.19),(.40,'#3a0812',.27))):
        for i,x in enumerate(np.arange(-1.12+.07*row,1.2,s*1.5)): fan(x+r.uniform(-.03,.03),y+r.uniform(-.09,.07),s*r.uniform(.85,1.1),r.uniform(-.22,.22),co,r.rand()<.85)
        for x in np.arange(-1.2,1.3,s*.62): x+=r.uniform(-.03,.03); y1=y+s*1.15+r.uniform(-.03,.03); b.mix(b.soft(s*.27-np.hypot(b.x-x,(b.y-y1)*.85)),co); b.mix(b.poly([(x-s*.5,1.5),(x-s*.42,y1+s*.36),(x+s*.42,y1+s*.36),(x+s*.5,1.5)]),co)
    b.fr('#2a0508',.95,1.4,.55)
if SC=='z2':   # house lights: beams, haze and a sea of raised hands
    b.mix(b.x*0+1,'#1a0c40'); b.mix(1-st(np.hypot(b.x,b.y-.1),.1,1.3),'#4a1a86',.9)
    for x0,a,w,co in((-.95,.42,.15,'#1fb8d8'),(-.35,.10,.13,'#c8f050'),(.42,-.16,.14,'#1fb8d8'),(1.0,-.46,.15,'#ff5ab0'),(.05,.60,.09,'#8a5af0')):
        u=(b.x-x0)*np.cos(a)-(b.y+1.15)*np.sin(a)*1; v=(b.x-x0)*np.sin(a)+(b.y+1.15)*np.cos(a); m=b.soft(w*(.25+v*.75)-np.abs(u),2)*(v>0); b.mix(m,co,.62); b.mix(b.soft(w*.45*(.25+v*.75)-np.abs(u),2)*(v>0),'#ffffff',.22); b.mix(b.soft(.085-np.hypot(b.x-x0,b.y+1.10)),'#ffffe8')
    b.hatch(np.clip(.55-np.hypot(b.x,b.y)*.0-.35+.3*b.n(.2),0,.32),-50,'#0c0628',.026,.32,.8); b.dots(np.clip(.36-np.abs(b.y)*.35,0,.3),'#d8b0ff',.034)
    for row,(y,co,s) in enumerate(((.34,'#3a1870',.15),(.48,'#241050',.19),(.66,'#12082e',.24))):
        for x in np.arange(-1.3,1.35,s*1.05):
            x=x+r.uniform(-.03,.03); y0=y+r.uniform(-.04,.04); b.mix(b.soft(s*.36-np.hypot(b.x-x,(b.y-y0)*.88)),co); b.mix(b.poly([(x-s*.55,1.4),(x-s*.5,y0+s*.42),(x+s*.5,y0+s*.42),(x+s*.55,1.4)]),co)
            if r.rand()<.55:
                h=r.uniform(1.0,1.7)*s; q=x+s*.5*r.choice((-1,1)); t=r.uniform(-.25,.25); w=s*.10; tx,ty=q+t*h,y0-h; b.mix(b.line([(q,y0+s*.6),(tx,ty)],s*.20),co); b.mix(b.soft(s*.16-np.hypot(b.x-tx,b.y-ty)),co)
                for o in(-.12,.12): b.mix(b.line([(tx+o*s,ty),(tx+o*s*1.6,ty-s*.42)],s*.085),co)
    b.fr('#080320',.9,1.35,.6)
if SC=='z3':   # acid fog, and the noise it makes coming off it in rings
    b.mix(b.x*0+1,'#5a9a10'); R=np.hypot(b.x-.10,(b.y+.12)); b.mix(1-st(R,.1,1.3),'#d8f03a',.95); w_=R*7.5+.10*b.n(.10); b.mix((np.abs(w_%1-.5)<.24)*st(R,.35,.55),'#3f7e14',.72); b.mix((np.abs((w_+.5)%1-.5)<.05)*st(R,.35,.55),'#f8ffb0',.8)
    th=np.arctan2(b.y+.12,b.x-.10); b.mix((1-st(np.abs((R*46+.3*b.n(.05))%1-.5)-np.clip(.46*st(R,.5,1.4)-.02,0,.34),-.05,.05)),'#1c4a10',.85)
    f=b.y-.05*np.sin(b.x*5)+.06*b.n(.10,.4); b.mix(b.soft(f-.34),'#b8e070',.0)
    from backs import ridge; tree(-1.02,.66,.42,.16,.05,6,'#12280e'); tree(1.06,.62,.40,-.20,.05,6,'#12280e'); b.mix(b.poly(ridge(b,.52,.05,.5,6)),'#12280e'); [bat(*q) for q in((-.62,-.70,.10,.2),(.72,-.60,.12,-.15),(-.88,-.30,.07,0),(.92,-.22,.06,.2))]
    b.fr('#0c2008',.95,1.4,.6)
if SC=='z4':   # the sleeve is one flat orange; the record is the halo
    b.mix(b.x*0+1,'#ff5a14'); b.dots(np.clip(.30+.30*b.y,0,.42),'#e02c0c',.040)
    cx,cy=0,.02; R=np.hypot(b.x-cx,b.y-cy); th=np.arctan2(b.y-cy,b.x-cx); D=b.soft(.80-R); b.mix(b.soft(.835-R),INK); b.mix(D,'#17151f'); g_=(R/.0135)%1; b.mix(D*(R>.33)*(1-st(np.abs(g_-.5)-.17,-.06,.06)),'#3a3750')
    for a0,w,o in((-2.30,.30,.85),(.84,.30,.7),(-.9,.12,.4),(2.2,.12,.4)): dl=np.abs((th-a0+np.pi)%(2*np.pi)-np.pi); b.mix(D*(R>.33)*(1-st(dl-w*(.6+.4*np.sin(R*60)),-.05,.05))*(np.abs(g_-.5)<.34),'#c8c4e8',o)
    for q in(.46,.62,.74): b.mix(D*(np.abs(R-q)<.007),'#07060c')
    b.mix(b.soft(.32-R),'#d01c2c'); b.mix(b.soft(.32-R)*(np.abs(R-.285)<.006),'#ffd8a0'); b.mix(b.soft(.32-R)*(np.abs(R-.20)<.004),'#ffd8a0')
    hx0,hy0=0,.46; r4=np.random.RandomState(6)
    for q in range(13):   # it splits outward from the fist
        a=2*np.pi*q/13+r4.uniform(-.15,.15); P_=[(hx0,hy0)]; 
        for i in range(9): a+=r4.uniform(-.22,.22); P_.append((P_[-1][0]+.15*np.cos(a),P_[-1][1]+.15*np.sin(a)))
        for w_,co in((.026,'#ff5a14'),(.013,'#07060c')): b.mix(b.line(P_,w_)*(R<.835),co)
    b.mix(b.soft(.27+.03*b.n(.05)-np.hypot(b.x-hx0,b.y-hy0)),'#050409')
if SC=='z5':   # a gig poster: one ink of yellow, one of its shade, and the noise as strokes
    b.mix(b.x*0+1,'#ffe01c'); th=np.arctan2(b.y-.15,b.x+.10); R=np.hypot(b.x+.10,b.y-.15); b.dots(np.clip(st(R,.55,1.45)*.52,0,.46),'#ff9a0a',.052)
    r4=np.random.RandomState(2); kk=90; ai=(th+np.pi)/(2*np.pi)*kk; ii=np.floor(ai).astype(int)%kk; b.mix((np.abs(ai%1-.5)<(.10+.30*r4.rand(kk))[ii]*np.clip((R-(.92+.35*r4.rand(kk))[ii])/.4,0,1))*(r4.rand(kk)[ii]<.6)*1.,INK)
if SC=='z6':   # crimson, and the one note it is playing
    b.mix(b.x*0+1,'#c80c28'); R=np.hypot(b.x,b.y+.25)+.012*np.sin(np.arctan2(b.y+.25,b.x)*24)
    for q,w,co in((.62,.05,'#ff3a3c'),(.80,.045,'#f02a34'),(.97,.04,'#e01c30'),(1.13,.035,'#d8142c')): b.mix(b.soft(w*.5-np.abs(R-q)),co)
    b.dots(np.clip(.44*st(b.y,-.2,1.1),0,.4),'#7a0620',.040); b.hatch(np.clip(b.y-.35,0,.5)*.7,-50,'#4a0418',.028,.32,.8)
bg=b.c; sol=on.astype(np.uint8); dd=blur(cv2.distanceTransform(1-sol,cv2.DIST_L2,5)/S,1*S); q=(1-st(dd,10,11.5))[...,None]*(1 if SC!='z4' else st(np.hypot(b.x,b.y-.02),.80,.82)[...,None]); bg=bg*(1-q)+hx('#fffaf0')*q; q=(1-st(dd,5,6.2))[...,None]; bg=bg*(1-q)+INK*q
o=bg*(1-al[...,None])+col*al[...,None]; Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(P+f'full-new-{SC}.png')
