"""ink for the dead: flat tones, solid blacks, contour hatching, veins, moss and chips; then a night of its own behind each"""
import sys,numpy as np,cv2; from PIL import Image
import ink; from ink import hx,st,P; from backs import B
SC=sys.argv[1]; import os; BG=os.environ.get('BG','a'); d=ink.go(SC,ret=True); al,C,idx,names,lit,H,W=[d[k] for k in 'al C idx names lit H W'.split()]; S=W/1000; INK=hx('#0c0914'); rs=np.random.RandomState(3); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),max(s,.3)); M=lambda *q:np.isin(idx,[i for i,m in names.items() if m in q])&on
def noise(s,sx=None): n=cv2.GaussianBlur(rs.randn(H//2,W//2).astype(np.float32),(0,0),sigmaX=max(.5,(sx or s)/2),sigmaY=max(.5,s/2)); n=cv2.resize(n,(W,H)); return n/n.std()
def edge(a): e=np.zeros((H,W),bool); e[:,1:]|=a[:,1:]!=a[:,:-1]; e[1:]|=a[1:]!=a[:-1]; return e
def hat(ang,gap,w): a=np.radians(ang); q=(xx*-np.sin(a)+yy*np.cos(a))/(gap*S)+.3*noise(24*S); return 1-st(np.abs(q%1-.5)-w,-.05,.05)
on=al>.5; tone=blur(np.clip(lit,0,1),1.4*S); tone=np.where(np.isin(idx,[i for i,m in names.items() if m=='tomb']),np.maximum(tone,.17),tone); tone=np.clip(np.where(M('crya'),tone*.72+.26,np.where(M('lipa'),tone*.4+.62,np.where(M('rocka'),tone*.8+.16,tone*.42+.50))),0,1) if SC[:3]=='nrg' else tone; FL=('flesh','flesh2'); OLD=SC in('ng4','ng7','ng8'); GLW={'nmp6':'#ffd890','nmp4':'#ffd890','nmb4':'#ffd890','nmb5':'#ffd890','nmb6':'#ffd890','nmb7':'#ffd890','nmp1':'#ffd890','nmp2':'#ffd890','nmp3':'#ffd890','nmb1':'#ffd890','nmb2':'#ffd890','nmb3':'#ffd890','ng6':'#fff0c0','ng7':'#ff9a78','ng8':'#c0a0e0','ng5':'#ffd8b0','ng1':'#ffb8e8','ng2':'#ffb8e8','ng3':'#ffe9a0','ng4':'#c0a0e0','n7':'#ffb8e8','n8':'#ffd890','n5':'#ffd070','n6':'#ffd070','n4':'#ffd070','n1':'#ffd070','n2':'#ffd070','n3':'#e8ff60','z7':'#ffb040','z8':'#5af0ff','z9':'#ff7a1c','z1':'#ffb040','z2':'#5af0ff','z3':'#d8ff50','z4':'#ff8a2a','z5':'#fff04a','z6':'#ff3a4a'}.get(SC,{'1':'#7ae8ff','2':'#ffb850','3':'#ffd890','4':'#a0f0ff'}.get(SC[2:3],'#ffd890'))
PAL={'venom':'#0a5a22 #18a434 #4ce02c #d0ff70','venlit':'#1c8a28 #7cf03c #d0ff70 #ffffff','flask':'#0a2a34 #1c6a68 #6cc8b0 #e4fff0','corkz':'#3a1a10 #8a4c26 #cc8a4c #f4cc90','ropez':'#3a2014 #92602e #d8a65c #fce4a8','paper':'#7a5434 #c8a066 #f2dda6 #fff8dc','plank':'#1c0a10 #48201c #7a3a28 #a86040','bladez':'#26304c #6a7ea4 #c0d0e6 #ffffff','wrapz':'#4a3a40 #9c8a80 #e0d4b8 #ffffff','ruby':'#3c0414 #9c1020 #e82c30 #ffa890','sackz':'#3a2010 #8a5a2a #cc9850 #f4d490','boltz':'#0a0e34 #1c3490 #3c6cf0 #a8d0ff','stonez':'#1a242e #46565e #84989c #d4e4e0','heartz':'#4a0410 #980c1e #e0202a #ff5248','feltz':'#1e0410 #5a0c20 #96182c #d04048','coatz':'#1c0412 #56101f #a01c34 #dc4a4c','hatz':'#36061c #981630 #e4343c #ffb090','bandz':'#0a0814 #241c34 #4a3e60 #9a8cb0','lensz':'#b8e8f4 #e8fbff #ffffff #ffffff','oakz':'#2c1010 #7c3a1c #c4703a #f4b878','shadz':'#0c0818 #1c1230 #3a2650 #5a3a68','kinz':'#1a1448 #3a4898 #6c94d8 #c4e8ff','brdz':'#2c1850 #6c58a8 #beb4ec #ffffff','wyrmz':'#04243c #0c6a78 #28bca0 #a8f8c8','wyrmb':'#5a1a10 #c8581c #ffb838 #fff0a0','relic':'#142430 #345064 #6e92a0 #cce4dc','runea':'#0a1020 #1e2c46 #3c506e #7c98b8','runeb':'#0a0616 #1e1636 #3a3058 #6c5e94','ironr':'#121826 #323e54 #64748e #b4c6dc','plk':'#12070c #341820 #56302a #8a583c','dialz':'#6a4a34 #c49a68 #f4e2b4 #fffbe6','steelz':'#0e1628 #34466c #7c94bc #dcecff','bluez':'#060a20 #0e1a48 #1e3488 #5c80e0','glassz':'#2a88b0 #6accec #c0f4ff #ffffff','skinz':'#0a1024 #1c3050 #40689a #9cc4e8','skullz':'#4a3024 #a88458 #ecd8a4 #ffffff','lapis':'#060c2c #10246a #2448b0 #7aa0f0','tealz':'#042a30 #0c5e64 #22a49c #90f0d8','cloakz':'#060818 #0c1230 #16204a #2a3a74','hoodz':'#050818 #0b1840 #15316a #3466ac','goldz':'#3a1c0a #94601a #e4b040 #fff0a8','goldd':'#2a140a #6e4216 #b8802c #f0cc70','ribz':'#241006 #6c4214 #b27e30 #f2d692','redz':'#2c0610 #74101e #b8242c #f0605a','stripz':'#0a1838 #1c4478 #3a7cb8 #9cd4f4','socket':'#06060e #06060e #0c0a18 #181428','toothz':'#6a4a34 #c8a878 #fff4d4 #ffffff','inkz':'#0c0914 #0c0914 #0c0914 #0c0914','flesh':'#17301f #357a3a #7cc84a #dcf79a','flesh2':'#14304a #2a7a80 #5cc4a0 #ccf8cc','claw':'#4a3320 #a07a40 #ead08a #fff8d8','bonez':'#5a3a30 #b89468 #f4e4b8 #ffffff','tomb':'#2a2440 #665a80 #aca0c0 #ece4f4','cuffz':'#3a0616 #8a1226 #e22c36 #ff9a80','studz':'#262a40 #667090 #b8c4d8 #ffffff','maw':'#14040c #3a0a1c #6a1430 #9a2a48','tong':'#5a1030 #a82a4c #ee5a78 #ffb8b8','eyew':'#8a6a70 #dccab0 #fffbe6 #ffffff','eyer':'#7a0a10 #c81a18 #ff3a24 #ff9a60','hairz':'#4a0a4a #a81a7c #ff3aa0 #ffb0d8','cwood':'#1c0a24 #4c2050 #84407c #c884b0','cwood2':'#160820 #3a1844 #683264 #a86a98','cone':'#141424 #33344e #5c6086 #a8b0d8','ringz':'#20223a #565c80 #9aa4c4 #f0f6ff','ironz':'#1a1c30 #464e70 #8490b4 #e0ecff','darkz':'#08060e #08060e #120e1c #241c34','dirt':'#180b12 #3c1f18 #6a3c22 #94602f','vinyl':'#0a0912 #262338 #56527c #c4c0ec','vest':'#06060e #12121f #262a42 #7480b0','trimz':'#4a3020 #a8823c #f0d488 #fffbe0','torn':'#26263e #5c5e80 #9ca0c4 #eceeff','grassz':'#0a2a1c #1c6a30 #4ab83c #c0f070'}
if SC[:3]=='nrg':
    HU={'1':'#1c0308 #5c0a18 #b81428 #f0503c #ffc8a0 #fff4e4','2':'#030a28 #0a2668 #1758c0 #3aa4f4 #b8e8ff #f6feff','3':'#02180f #06402e #0f8054 #3cc878 #c4f6a8 #faffe8','4':'#200a02 #642404 #c4600a #ffa41c #ffe48c #fffdec'}[SC[3]].split(); RGB=lambda c:[int(c[i:i+2],16) for i in(1,3,5)]; MX=lambda a,b_,k:'#%02x%02x%02x'%tuple(round(x*(1-k)+y*k) for x,y in zip(RGB(a),RGB(b_)))
    for i,n in enumerate('abcdef'): c=HU[i]; PAL['ag'+n]=' '.join((MX(c,'#0a0618',.62),MX(c,'#0a0618',.30),c,MX(c,HU[min(5,i+1)],.45)))
    PAL.update({'lipa':' '.join((MX(HU[3],'#0a0618',.35),HU[3],HU[4],'#ffffff')),'floora':' '.join((HU[0],HU[0],HU[1],HU[2])),'crya':' '.join((MX(HU[1],HU[2],.45),MX(HU[2],HU[3],.45),MX(HU[3],HU[4],.55),HU[5])),'rocka':'#0e0c1c #2e2c46 #66668a #b0b0cc'})
if SC in('z4','z5','z6'): PAL.update({'cwood':'#08060e #191224 #30243e #7c6a90','cwood2':'#060409 #110c1a #221a30 #5e5074'})
if SC=='z4': PAL['flesh']='#0e3a3c #2a8a78 #7ee0b0 #e4ffdc'
if SC=='z5': PAL['flesh2']='#2a1a5a #6a58b0 #b0a4ec #f0ecff'
if SC in('ng6','ng7'): tone=np.where(M('ribz'),np.maximum(tone,.20),tone)
PAL['polish']='#08060e #1c1430 #3c2c5c #c8b8f0'
if SC=='z8': PAL['flesh2']='#122038 #245a7c #4aa4b8 #b8f0e4'; PAL['tomb']='#1c1838 #4a4478 #8c88b8 #dcdcf8'
if SC=='z9': PAL['vest']='#1a0c30 #3c1f66 #6a40a4 #b48cee'; PAL['tomb']='#1c1420 #4a3a4c #8a7888 #dccad0'; PAL['trimz']='#5a5870 #b4b4c8 #ffffff #ffffff'
if SC=='ng6': PAL['dirt']='#080c1c #1a2648 #3c4e80 #7c90c4'
PAL={k:[hx(c) for c in v.split()] for k,v in PAL.items()}; 
if OLD: PAL.update({k:[hx(c) for c in v.split()] for k,v in {'goldz':'#0c1c20 #22504c #4c9080 #a8dcc0','goldd':'#1a100c #4c2a1a #80502c #b88850','ribz':'#0e1a1c #2a4a44 #5c8470 #a0c8a4','dialz':'#2a1c18 #6a4c38 #a4845c #d0b484','steelz':'#160e0c #3c2418 #744428 #b07848','tealz':'#0a1416 #1c302e #38544c #708c7c','lapis':'#0a1016 #1a2830 #344a54 #6c8890','bluez':'#0a0808 #221814 #40302a #705848','dirt':'#120c14 #30222e #5c4450 #8c6c70','grassz':'#1c1410 #54381e #94683a #d0a468'}.items()})
PAL['tomb'][0]=PAL['tomb'][0]*.55+PAL['tomb'][1]*.45; tone=np.where(M('skullz','toothz')&(SC in('n5','n6')),np.clip(tone*1.05+.20,0,1),tone); tone=np.where(M('toothz')&(SC in('n5','n6')),np.clip(tone*.7+.45,0,1),tone); tone=np.clip(tone*.8+.24,0,1) if SC=='n8' else tone; tone=np.where(M('hoodz','cloakz','redz'),np.maximum(tone,.15),tone); col=np.zeros((H,W,3),np.float32)
for m,p in PAL.items():
    q=M(m)
    if not q.any(): continue
    t=tone+(.10 if m in FL+('hairz','bonez','claw','eyew') else .04); z=np.zeros((H,W,3),np.float32)+p[0]
    for l,c in zip((.13,.40,.76),p[1:]): k=st(t,l-.022,l+.022)[...,None]; z=z*(1-k)+c*k
    col=np.where(q[...,None],z,col)
pen=np.zeros((H,W),np.float32); F=M(*FL); HD=M('venom','flask','corkz','ropez','paper','plank','bladez','wrapz','ruby','sackz','boltz','stonez','heartz','feltz','aga','agb','agc','agd','age','agf','lipa','floora','crya','rocka','kinz','brdz','wyrmz','wyrmb','relic','runea','runeb','ironr','plk','coatz','hatz','bandz','oakz','shadz','dialz','steelz','bluez','skinz','lapis','tealz','cloakz','hoodz','goldz','goldd','ribz','redz','stripz','skullz','toothz','vinyl','vest','trimz','torn','tomb','cwood','cwood2','ironz','ringz','cuffz','cone','dirt','studz')
# light from behind catching the far edges
rim=(st(C[...,0]*.78+C[...,1]*.10-C[...,2]*.60,.22,.27)*M('hoodz','goldz','flesh','flesh2','tomb','cuffz','hairz','cwood','cwood2','bonez')*(tone<.5)*(0 if SC=='z5' else .85)*np.where(F,cv2.distanceTransform(on.astype(np.uint8),cv2.DIST_L2,5)<15*S,1))[...,None]; col=col*(1-rim)+hx(GLW)*rim
# flesh: rot, veins, pores
rot=st(noise(12*S)+.5*noise(4*S),1.52,1.60)*F; q=rot[...,None]*.85; col=col*(1-q)+(hx('#4a1c4a')*(1-st(tone,.38,.42)[...,None])+hx('#8a3a6e')*st(tone,.38,.42)[...,None])*q; e_=st(noise(13*S)*0+blur(rot,1.5*S),.15,.4)*(1-st(blur(rot,1.5*S),.55,.8)); pen=np.maximum(pen,e_*F*.75)
pass
pen=np.maximum(pen,st(noise(1.7*S),2.15,2.5)*st(noise(20*S),-.2,.7)*(F|HD|M('bonez'))*.85); pen=np.maximum(pen,st(noise(1.1*S,14*S),2.4,2.8)*M('tomb','ironz','cuffz','ringz','cone')*.8)
if SC=='z4': rg=np.abs((np.hypot(xx-W/2,yy-H*.508)/(5.6*S))%1-.5); q=((rg<.16)*M('vinyl')*(tone>.2)*.6)[...,None]; col=col*(1-q)+hx('#07060c')*q
# wood grain, stone cracks, moss
pen=np.maximum(pen,st(noise(15*S,1.2*S)+.3*noise(30*S,5*S),1.5,1.95)*M('cwood','cwood2')*.85); q=(st(-noise(15*S,1.2*S),1.7,2.1)*M('cwood','cwood2')*(tone>.3)*.5)[...,None]; col=col*(1-q)+hx('#e0a0c4')*q
ck=np.abs(noise(30*S)+.22*noise(7*S)+.05*noise(2.5*S)); gt=st(noise(56*S),-.2,.1)*M('tomb'); pen=np.maximum(pen,(1-st(ck,.030,.05))*gt); q=(st(ck,.055,.068)*(1-st(ck,.095,.11))*gt*(tone>.3)*.8)[...,None]; col=col*(1-q)+hx('#fff4ff')*q
q=(st(noise(9*S)+.6*noise(3*S)+.9*C[...,1],2.25,2.35)*M('tomb')*(SC!='n8'))[...,None]; col=col*(1-q)+(hx('#2a6a34')*(1-st(tone,.36,.42)[...,None])+hx('#74c040')*st(tone,.36,.42)[...,None])*q
wx=xx+26*S*noise(60*S); wy=yy+26*S*noise(60*S); dl=np.abs(((wy-.10*wx+8*S*noise(22*S))/(15*S))%1-.5); pen=np.maximum(pen,(1-st(dl-.05*np.clip(1.6-tone,.5,1.6),.0,.05))*st(noise(12*S,34*S),.15,.6)*M('dirt')*.85)
pen0=pen.copy()
# hatching round the form
vx,vy=-C[...,1],-C[...,0]; ts=blur(tone,3*S); pen=np.maximum(pen,hat(-52,5.7,np.clip(.36-.75*ts,0,.26)*np.where(M('tomb','hoodz','cloakz'),.60,1))*(F|HD|M('hairz','claw','bonez'))*(ts<.5)*.95); pen=np.maximum(pen,hat(34,5.6,np.clip(.25-1.4*ts,0,.21))*(F|(HD&~M('tomb','hoodz','cloakz'))|M('hairz'))*.95)
if SC[0]=='n':
    from scipy.special import ndtri
    pen=pen0.copy(); Cs=blur(C,3.2*S); vx_,vy_=Cs[...,1],Cs[...,0]; mg=np.hypot(vx_,vy_)+1e-4; k_=st(mg,.05,.22); vx_=vx_/mg*k_+(1-k_)*.80; vy_=vy_/mg*k_+(1-k_)*.60; mg=np.hypot(vx_,vy_)+1e-4; vx_/=mg; vy_/=mg
    def drag(c,q,w,L,seed):
        r8=np.random.RandomState(seed); n8=cv2.GaussianBlur(r8.randn(H,W).astype(np.float32),(0,0),w*S); ux,uy=vx_*c-vy_*q,vx_*q+vy_*c; ac=n8.copy()
        for sg in(-1,1):
            px_,py_=xx.copy(),yy.copy()
            for i in range(L): dx=cv2.remap(ux,px_,py_,cv2.INTER_LINEAR); dy=cv2.remap(uy,px_,py_,cv2.INTER_LINEAR); px_+=sg*dx*1.5*S; py_+=sg*dy*1.5*S; ac+=cv2.remap(n8,px_,py_,cv2.INTER_LINEAR)
        ac-=blur(ac,7*S); return ac/ac[on].std()
    l1=drag(1,0,1.05,15,1); l2=drag(.45,.89,1.0,12,2); WH=F|HD|M('skinz','hairz','claw','bonez'); pt=.05*noise(26*S)
    d1=np.interp(ts+pt,[0,.12,.32,.52,.74,.95],[.62,.52,.34,.17,.06,.012]); d2=np.interp(ts+pt,[0,.10,.24,.36],[.40,.30,.10,0.001]); tt=lambda l,d:st(l-ndtri(1-np.clip(d,.002,.9)),-.16,.16)
    ho=np.where(M('paper'),.10,1)*np.where(M('aga','agb','agc','agd','age','agf'),.10,1)*np.where(M('crya','lipa'),.45,1)*np.where(M('dialz'),.45 if not OLD else .9,np.where(M('hoodz','cloakz','redz'),.80,1.)); pen=np.maximum(pen,tt(l1,d1*ho)*WH*.97); pen=np.maximum(pen,tt(l2,d2*ho)*WH*.95)
    wi=tt(-l1,np.interp(ts,[.45,.72,1],[.002,.05,.16]))*M('venom','flask','bladez','ruby','boltz','heartz','hatz','stonez','steelz','goldz','ribz','hoodz','skullz','skinz','lapis','tealz','goldd')   # white ink, only where the light lands
    col=col*(1-wi[...,None]*.85)+wi[...,None]*.85
# joints, folds, outlines
sid=cv2.medianBlur(np.where(on,idx,0).astype(np.uint16),3).astype(np.int32); IK=M('inkz')
if IK.any():   # brush lines take no outline of their own
    from scipy.ndimage import distance_transform_edt as edt
    ii_=edt(IK,return_distances=False,return_indices=True); sid=sid[ii_[0],ii_[1]]; C=C[ii_[0],ii_[1]]
od=cv2.distanceTransform((~edge(sid)).astype(np.uint8),cv2.DIST_L2,5)/S; wv=np.clip(1+.45*noise(24*S),.4,1.9); lw=np.where(M('hairz'),.42,np.where(M('dirt'),.8,np.where(M('crya'),.42,np.where(M('lipa','aga','agb','agc','agd','age','agf'),.62,1.0)))); pen=np.maximum(pen,(1-st(od,1.8*wv*lw,1.8*wv*lw+1))*on)
Cb=blur(C,1.0*S); DR=M('dirt'); dn=np.maximum(np.abs(Cb-np.roll(Cb,int(2*S)+1,0)).max(-1),np.abs(Cb-np.roll(Cb,int(2*S)+1,1)).max(-1))>np.where(F,.20,np.where(DR,.26,.34)); n_,L_,q_,_=cv2.connectedComponentsWithStats((dn&on&~M('lipa','aga','agb','agc','agd','age','agf')&~M('grassz','darkz','glowz','hairz','inkz')).astype(np.uint8),connectivity=8); ok=np.hypot(q_[:,2],q_[:,3])>22*S; ok[0]=False; pen=np.maximum(pen,st(blur(ok[L_],.8*S),.30,.58)*.95*np.clip(1.25-ts,.35,1))
q=((od>2.6)*(od<4.4+1.4*noise(5*S))*M('tomb','cwood','cwood2','ironz','cuffz')*(tone>.42)*.75)[...,None]; col=col*(1-q)+hx('#fff0f4')*q
k=np.array([-.42,.52,.74]); k/=np.linalg.norm(k); q=(st(C@k,.968,.974)*M('venom','flask','bladez','ironr','crya','lipa','aga','agb','agc','agd','wyrmz','relic','ruby','heartz','hatz','goldz','ribz','skullz','toothz','vinyl','trimz','studz','ironz','ringz','eyew','claw','cone','tong','cuffz'))[...,None]; col=col*(1-q)+q
# hair: long lights that follow the lock
hl=(st(C@k,.90,.93)*(1-st(C@k,.985,.99))*M('hairz')*(tone>.3))[...,None]; col=col*(1-.75*hl)+hx('#ffd0ec')*.75*hl
hs=np.abs(noise(16*S,1.6*S)); 
col=col*(1-pen[...,None])+INK*pen[...,None]
GCO=({'5':('#1c9cff','#46d0ff'),'8':('#ff8a18','#ffb52e'),'1':('#1c9cff','#46d0ff'),'2':('#ff8a18','#ffb52e')}.get(SC[2:3]) if SC[:2]=='nr' else None) or ('#7aff3a','#9aff3a')
G=M('glowz')
if G.any():
    gl=np.clip(blur(G,16*S)*3.2+blur(G,6*S)*1.0,0,.9)*on*(~G)*np.where(M('bluez','socket')|(M('steelz','goldd','ribz')&(tone<2)&(SC!='ng5')),.10,1); col=col*(1-gl[...,None])+(1-(1-col)*(1-hx('#30d8ff' if SC=='z8' else GCO[0])))*gl[...,None]; dg=cv2.distanceTransform(G.astype(np.uint8),cv2.DIST_L2,5)/S; q=st(dg,*((.8,2.2) if SC=='z8' else (2.5,5)))[...,None]; col=np.where(G[...,None],hx('#50e8ff' if SC=='z8' else GCO[1])*(1-q)+hx('#ffffff')*q,col)
if SC[:2]=='nr' and G.any():   # cut symbols: light pooled in the groove, deepest colour at the lip
    c0,c1,c2,c3=[hx(c) for c in (('#0c5ae0','#28b8ff','#8cecff','#f4ffff') if SC[2] in '15' else ('#e04a08','#ff9a1c','#ffd65a','#fffbe0'))]; dg=cv2.distanceTransform(G.astype(np.uint8),cv2.DIST_L2,5)/S+1.6*noise(5*S); L3=lambda a,b_,k:a*(1-k[...,None])+b_*k[...,None]
    z=L3(L3(L3(c0+0*col,c1,st(dg,2.5,4)),c2,st(dg,8,10)),c3,st(dg,16,19)); z=L3(z,c1,tt(l1,np.full_like(dg,.10))*st(dg,4,7)); col=np.where(G[...,None],z,col).astype(np.float32)
# ---- behind
b=B(W,31,'#000000'); r=np.random.RandomState(9)
def tree(x,y,s,a,w,dep,co):
    if dep==0 or s<.03: return
    x2,y2=x+np.sin(a)*s,y-np.cos(a)*s; b.mix(b.poly([(x-w*np.cos(a),y-w*np.sin(a)),(x+w*np.cos(a),y+w*np.sin(a)),(x2+w*.62*np.cos(a),y2+w*.62*np.sin(a)),(x2-w*.62*np.cos(a),y2-w*.62*np.sin(a))]),co)
    for q in((-.55,.35) if dep>1 else (.2,)): tree(x2,y2,s*r.uniform(.62,.82),a+q+r.uniform(-.2,.2),w*.62,dep-1,co)
def bat(x,y,s,a=0):
    hw=[(0,.42),(.07,.22)]+[(.07+.25*k,.20-.13*np.sin(np.pi*k)) for k in(.25,.5,.75)]+[(.32,.26)]+[(.32+.30*k,.26-.24*k-.13*np.sin(np.pi*k)) for k in(.25,.5,.75)]+[(.62,.06)]+[(.62+.38*k,.06-.10*k-.12*np.sin(np.pi*k)) for k in(.25,.5,.75)]+[(1.0,-.02),(.80,-.30),(.58,-.42),(.34,-.24),(.16,-.12),(.11,-.34),(.03,-.20)]; Pt=hw+[(-u,v) for u,v in hw[::-1]]; c,q=np.cos(a),np.sin(a); b.mix(b.poly([(x+s*(u*c-v*q),y+s*(u*q+v*c)) for u,v in Pt]),INK)
if SC=='n1' or (SC=='n4' and BG=='b'):   # a temple wall: columns cut into sandstone, and his light washing over it
    b.mix(b.x*0+1,'#d9963e'); b.mix(b.soft(.5-np.abs(b.n(.5)-.4)*.9),'#e2a44c',.7); GR,SH,LT='#8a4a1e','#6a3414','#ffd890'
    def cut(P_,w):   # a groove: shadow, body, lit lower lip
        for dx,dy,co in((.007,.008,LT),(0,0,GR)): b.mix(b.line([(x+dx,y+dy) for x,y in P_],w),co)
    def disc(x,y,q,w): cut([(x+q*np.cos(t),y+q*np.sin(t)) for t in np.linspace(0,2*np.pi,17)],w)
    def glyph(k,x,y,s):
        L=lambda *P_:cut([(x+s*u,y+s*v) for u,v in P_],.018)
        if k==0: disc(x,y-.45*s,.30*s,.018); L((0,-.15),(0,.9)); L((-.5,.15),(.5,.15))                      # ankh
        if k==1: [L(*[(u,.32*q+(.14 if i%2 else -.14)) for i,u in enumerate(np.linspace(-.7,.7,8))]) for q in(-1.3,0,1.3)]   # water
        if k==2: L((-.75,0),(-.3,-.38),(.3,-.38),(.75,0),(.3,.30),(-.3,.30),(-.75,0)); disc(x,y-.03*s,.17*s,.018); L((-.15,.32),(-.3,.8)); L((.2,.32),(.55,.62),(.7,.45))   # eye
        if k==3: disc(x,y,.5*s,.018); disc(x,y,.12*s,.018)                                                   # sun
        if k==4: L((-.55,.75),(-.2,.1),(-.25,-.45),(.05,-.75),(.35,-.6),(.62,-.45)); L((-.2,.1),(.25,.5),(.3,.8)); L((.05,-.4),(.25,.5)); L((.05,.8),(.5,.8))   # ibis
        if k==5: L((-.3,.8),(-.3,-.8)); L((.3,.8),(.3,-.8)); L((-.3,-.5),(.3,-.5)); L((-.3,0),(.3,0)); L((-.3,.5),(.3,.5))    # ladder
    for x in(-1.06,-.76,-.46,-.16,.16,.46,.76,1.06): cut([(x-.15,-1.3),(x-.15,1.3)],.010)
    r5=np.random.RandomState(3)
    for i,x in enumerate((-.91,-.61,-.31,0,.31,.61,.91)):
        for q in range(9): glyph((q*2+i*5+r5.randint(2))%6,x,-1.08+.27*q+.04*(i%2),.095)
    R=np.hypot(b.x,b.y+.18); b.mix(st(b.n(.012),2.0,2.4),SH,.6); b.hatch(np.clip((R-.62)*.45,0,.34),-50,'#6a2c10',.028,.34,.8)
    R=np.hypot(b.x,b.y+.13)+(9 if SC=='n4' else 0); b.mix(b.soft(.735-R),'#0e6a78'); b.mix(b.soft(.705-R),'#7af0e4'); b.mix(b.soft(.645-R),'#d8fff0'); b.dots(np.clip(.42-np.abs(R-.655)*3.4,0,.4)*(R<.70),'#aaf8ea',.032); b.mix(b.edge((R<.735).astype(np.float32),.008),'#0a1a20'); b.fr('#3a1608',.95,1.4,.6)
if SC=='n2':   # the ultimate's sky, turning
    b.mix(b.x*0+1,'#c81e10'); cx,cy=-.10,-.10; R=np.hypot(b.x-cx,(b.y-cy)*1.12); th=np.arctan2(b.y-cy,b.x-cx); w_=R*4.4-th/(2*np.pi)*2+.10*b.n(.22)
    for lo,co in((.30,'#f04a12'),(.52,'#ff8a1a'),(.74,'#ffc23a')): b.mix(1-st(np.abs(w_%1-.5)-(.5-lo*.62),-.012,.012),co)
    fl=np.abs((w_*3.0+.22*b.n(.05))%1-.5); b.mix((fl<.055)*st(b.n(.16),-.1,.2),'#6a0a10',.9); b.dots(np.clip(.46*st(R,.5,1.4),0,.4),'#5a0410',.036); b.fr('#2a0408',.95,1.4,.6)
def rays(cx,cy,n,r0,r1,w,co,seed,bend=0.):   # brush strokes thrown out from a point, thin at the near end
    r4=np.random.RandomState(seed); th=np.arctan2(b.y-cy,b.x-cx); R=np.hypot(b.x-cx,b.y-cy); ai=(th+np.pi+bend*R)/(2*np.pi)*n+.37; ii=np.floor(ai).astype(int)%n; st_=(r0+(r1-r0)*r4.rand(n)**1.4)[ii]; wd=(w*(.25+.75*r4.rand(n)))[ii]; b.mix(st(wd*np.clip((R-st_)/.55,0,1)-np.abs(ai%1-.5)*1.,-.02,.02),co)
def layer(n_,s_,dx,dy): z=np.load(P+f'lay-{n_}.npz'); return z['c'],z['a'],s_,dx,dy
if SC=='n4' and BG=='a':   # the dark he works from
    b.mix(b.x*0+1,'#2a1c44'); R=np.hypot(b.x*1.05,b.y+.66)+.02*b.n(.05)
    for q,co in((1.02,'#3a2858'),(.80,'#543a78'),(.60,'#77549a'),(.43,'#a47cc0'),(.28,'#d8b4e4')): b.mix(b.soft(q-R),co)
    b.dots(np.clip(.44-np.abs(((R-.28)/.16)%1-.5)*.9,0,.4)*(R>.26)*(R<1.02),'#c49ad8',.028); rays(0,-.66,150,.30,.78,.44,'#140c26',5); rays(0,-.66,90,.24,.5,.20,'#f4e0ff',8); b.fr('#0e081c',.95,1.4,.6)
if SC=='n4' and BG=='b':   # a page from the book: black sun, bone paper, brush
    b.mix(b.x*0+1,'#efe4cc'); cx,cy=0,-.62; R=np.hypot(b.x-cx,b.y-cy); b.dots(np.clip(.10+.42*(R-.45),0,.42),'#b8a68c',.030); rays(cx,cy,170,.42,.85,.46,'#171222',4); rays(cx,cy,60,.36,.62,.30,'#171222',9)
    th=np.arctan2(b.y-cy,b.x-cx); r5=np.random.RandomState(6)
    def crown(n,l0,l1,co,sd,base=.205):
        r6=np.random.RandomState(sd); ai=(th+np.pi)/(2*np.pi)*n; ii=np.floor(ai).astype(int)%n; L=(l0+(l1-l0)*r6.rand(n)**1.8)[ii]; b.mix(b.soft(base+L*(1-np.abs(ai%1-.5)*2)**1.5-R),co)
    crown(30,.07,.26,'#171222',1); crown(30,.045,.225,'#ffb43a',1); crown(44,.03,.12,'#fff2c0',2); b.mix(b.soft(.222-R),'#fff8e0'); b.mix(b.soft(.200-R),'#140d1e')
    b.mix(b.soft(.190-R)*b.soft(np.hypot(b.x-cx-.035,b.y-cy-.045)-.180),'#5a4478')
    for q in range(16): a0=r5.uniform(0,6.3); q0=.17+.012*r5.rand(); b.mix(b.line([(cx+q0*np.cos(a0),cy+q0*np.sin(a0)),(cx+(q0-.05)*np.cos(a0+.06),cy+(q0-.05)*np.sin(a0+.06))],.004),'#7c62a0')
    b.fr('#7a684e',1.05,1.5,.35)
if SC=='n4' and BG=='c':   # gate within gate, and something bright at the end of it
    b.mix(b.x*0+1,'#ffe9b0'); R=np.hypot(b.x,b.y+.36); b.mix(b.soft(.20-R),'#fffbe8'); rays(0,-.38,60,.10,.24,.36,'#f0b860',3)
    c,a,s_,dx,dy=layer('n8',.92,0,-.12); g3=c.mean(-1,keepdims=True); c=np.clip((c*.45+g3*.55)*np.float32([1.04,.88,.66]),0,1).astype(np.float32); m_=np.float32([[s_,0,W/2*(1-s_)],[0,s_,H/2*(1-s_)+dy*70/176*W]]); c=cv2.warpAffine(c,m_,(W,H),borderMode=cv2.BORDER_REPLICATE); a=cv2.warpAffine(a,m_,(W,H),borderMode=cv2.BORDER_REPLICATE)
    gl=np.exp(-(R/.52)**2)[...,None]*.80; c=c*(1-gl)+hx('#ffcf80')*gl*np.clip(c.mean(-1,keepdims=True)*1.6,0,1)+c*gl*.35; b.c=b.c*(1-a[...,None])+c*a[...,None]; b.fr('#1c0e1c',.95,1.4,.5)
if SC=='n3':   # the storm that comes when he laughs
    b.mix(b.x*0+1,'#dede1c'); R=np.hypot(b.x,b.y+.10); f=b.n(.24,.12)+.35*b.n(.06)+3.2*(np.abs(b.x)-.80)+1.2*(-b.y-.95)
    for lv,co in((-.10,'#a8b414'),(.35,'#64800e'),(.85,'#2c4a0e')): b.mix(st(f,lv,lv+.05),co)
    b.dots(np.clip(.44-np.abs(f+.3)*.55,0,.4),'#f8f860',.034)
    def bolt3(P_,w):
        for k,co in((2.6,'#3a6a08'),(1.7,'#141c08'),(1.0,'#ffffff')):
            m=np.zeros((H,W),np.float32)
            for i,(p,q) in enumerate(zip(P_,P_[1:])): m=np.maximum(m,b.line([p,q],w*k*(1-.35*i/len(P_))))
            b.mix(m,co)
    bolt3([(.10,-1.3),(-.07,-.86),(.07,-.80),(-.05,-.46),(.05,-.42),(-.01,-.15)],.046); b.fr('#0c1606',.95,1.4,.6)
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
RAMP=[hx(c) for c in '#053052 #0c78b4 #22c0ec #8cf6fa #ffffff'.split()]
def holo(c,RAMP=RAMP):   # the same drawing, made of light
    v=np.clip((c*np.array([.30,.50,.35],np.float32)).sum(-1)*1.06+.02,0,1)*4; i=np.clip(v.astype(int),0,3); f=(v-i)[...,None]; R_=np.stack(RAMP).astype(np.float32); f=st(f,.30,.70); return R_[i]*(1-f)+R_[i+1]*f
def sticker(al_,col_,ink=INK,kl='#fffaf0',a=5,b_=10):   # ink line, then the white keyline; premultiplied layer
    dd=blur(cv2.distanceTransform((al_<.5).astype(np.uint8),cv2.DIST_L2,5)/S,1*S); q1=(1-st(dd,b_,b_+1.5)); q2=(1-st(dd,a,a+1.2)); c=np.zeros_like(col_)+hx(kl); c=c*(1-q2[...,None])+ink*q2[...,None]; c=c*(1-al_[...,None])+col_*al_[...,None]; return c.astype(np.float32),np.maximum(q1,al_).astype(np.float32)
bg=b.c
if SC=='n4' and BG=='b': g3=bg.mean(-1,keepdims=True); bg=np.clip((bg*.34+g3*.66)*np.float32([1.16,1.06,.88])*1.12+.10,0,1).astype(np.float32)
over=lambda bg,c,a:bg*(1-a[...,None])+c*a[...,None]; UN=70/176*W
def place(c,a,s_,dx,dy): m=np.float32([[s_,0,W/2*(1-s_)+dx*UN],[0,s_,H/2*(1-s_)+dy*UN]]); return cv2.warpAffine(c,m,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(a,m,(W,H),flags=cv2.INTER_LINEAR)
def dissolve(o,c,a,size,field,drift,seed,line='#d8ffff',dark='#04182c',shy=None):
    """the picture (c,a) laid over o, cut into hexagons; where field > 0 they let go, shrink and ride the drift"""
    r7=np.random.RandomState(seed); s_=size*UN; w3=np.sqrt(3); X=xx-W/2; Y=yy-H/2; q=2/3*X/s_; t=(-X/3+w3/3*Y)/s_; u=-q-t; rq,rt,ru=np.rint(q),np.rint(t),np.rint(u); dq,dt,du=abs(rq-q),abs(rt-t),abs(ru-u); m1=(dq>dt)&(dq>du); m2=~m1&(dt>du); rq=np.where(m1,-rt-ru,rq); rt=np.where(m2,-rq-ru,rt); rq=rq.astype(int); rt=rt.astype(int)
    N=2*int(1.5*W/s_)+9; O=N//2; cid=(rq+O)*N+(rt+O); ids=np.unique(cid[a>.5]); qx=ids//N-O; rx=ids%N-O; cx=s_*1.5*qx; cy=s_*w3*(rx+qx/2); f=field(cx/UN,cy/UN)+r7.normal(size=len(ids))*.035; loose=np.zeros(N*N,bool); loose[ids[f>0]]=True; rel=loose[cid]
    # still held: the cut shows as thin light, stronger near the edge that is going
    fld=field(X/UN,Y/UN); hd=np.maximum(np.abs(X-s_*1.5*rq),np.maximum(np.abs(.5*(X-s_*1.5*rq)+w3/2*(Y-s_*w3*(rt+rq/2))),np.abs(.5*(X-s_*1.5*rq)-w3/2*(Y-s_*w3*(rt+rq/2))))); hd=np.maximum(np.abs(w3/2*(X-s_*1.5*rq)+.5*(Y-s_*w3*(rt+rq/2))),np.maximum(np.abs(Y-s_*w3*(rt+rq/2)),np.abs(w3/2*(X-s_*1.5*rq)-.5*(Y-s_*w3*(rt+rq/2)))))/(s_*w3/2)
    g_=st(hd,.86,.96)*st(fld,-.30,0)*.8; c1=c*(1-g_[...,None])+hx(line)*g_[...,None]; o=over(o,c1.astype(np.float32),a*(~rel)); o=o.copy()
    ang=np.arange(6)*np.pi/3; order=np.argsort(f)
    for i in order:
        ff=f[i]
        if ff<=0 or r7.rand()<max(0,ff-.25)*.75: continue
        k=max(.22,1.0-.80*min(1,ff*.95))*r7.uniform(.80,1.08); k=min(k,.95); dx,dy=drift(cx[i]/UN,cy[i]/UN,ff,r7); 
        if shy and ((cx[i]/UN+dx-shy[0])/shy[2])**2+((cy[i]/UN+dy-shy[1])/shy[3])**2<1: continue
        px_,py_=W/2+cx[i],H/2+cy[i]; tx,ty=px_+dx*UN,py_+dy*UN; R_=int(s_*1.5)+4; ix,iy=int(round(tx)),int(round(ty)); x0,y0,x1,y1=ix-R_,iy-R_,ix+R_+1,iy+R_+1
        if x0<0 or y0<0 or x1>W or y1>H: continue
        sx,sy=int(round(px_)),int(round(py_))
        if sx-R_<0 or sy-R_<0 or sx+R_+1>W or sy+R_+1>H: continue
        src=c[sy-R_:sy+R_+1,sx-R_:sx+R_+1]; ro=r7.uniform(-.6,.6)*min(1,ff*2); P_=lambda kk:np.array([(R_+tx-ix+s_*kk*np.cos(t_+ro),R_+ty-iy+s_*kk*np.sin(t_+ro)) for t_ in ang]); sz=(2*R_+1,2*R_+1)
        def mk(kk): m=np.zeros(sz,np.float32); cv2.fillPoly(m,[np.round(P_(kk)*16).astype(np.int32)],1.,cv2.LINE_AA,4); return m[...,None]
        mm,mi=mk(k),mk(k-min(.13,.35*k)); md=mk(k+.20); e=(mm-mi)*min(1,.35+ff*2); cc=src*(1-e)+hx(line)*e; hot=min(1,max(0,ff-.45)*1.6); cc=cc*(1-.6*hot)+hx('#bffcff')*.6*hot; z=o[y0:y1,x0:x1]; z=z*(1-md)+hx(dark)*md; o[y0:y1,x0:x1]=z*(1-mm)+cc*mm
    return o
if SC in('n7','n8') or SC[:2] in('ng','nm','nr'): np.savez(P+f'lay-{SC}.npz',c=col.astype(np.float32),a=al.astype(np.float32)); Image.fromarray((np.clip(col*al[...,None]+.5*(1-al[...,None]),0,1)*255).astype(np.uint8)).save(P+f'full-new-{SC}.png'); sys.exit()
if SC in('n4','n5','n6'):
    keep=blur(M('skullz','toothz','glowz','socket').astype(np.float32),1*S)[...,None]; col=col*(keep+(1-keep)*(.74 if SC=='n4' else .66*np.where(M('redz','stripz','cloakz'),.42,1)[...,None]))
    if SC!='n4': np.savez(P+f'lay-{SC}.npz',c=col.astype(np.float32),a=al.astype(np.float32)); sys.exit()
    
    MOOD={'n5':[hx(c) for c in '#04202e #0a4a5c #16828a #4ccab4 #dafff0'.split()],'n6':[hx(c) for c in '#0c1236 #1e2e78 #3a5cb4 #7ea4ec #e2eeff'.split()]}
    fc,fa_=sticker(al,holo(col),hx('#031226'),'#d0ffff',5,9); o=bg
    TH=[]
    if BG=='a':
        c,a,s_,dx,dy=layer('n7',.375,.025,-.835); hc_,ha_=sticker(a,np.clip(c*np.float32([.92,.94,1.06]),0,1),INK,'#fff2ff',5,8); c,a=place(hc_,ha_,s_,dx,dy); o=over(o,c,a); tip=lambda x,z:(dx+s_*x/1.83,dy-s_*(z-.35)/1.83)
    for n_,dx in(('n6',.405),('n5',-.405)):
        z=np.load(P+f'lay-{n_}.npz'); bc,ba=sticker(z['a'],holo(z['c'],MOOD[n_]),hx('#050c20'),{'n5':'#c8fff0','n6':'#d4e0ff'}[n_],6,10); c,a=place(bc,ba,.465*7.4/5.35,dx,-.085); y0=int(H/2+.66*UN); c[y0:]=c[y0-1]; a[y0:]=a[y0-1]; a=a*((b.x<.004) if n_=='n5' else (b.x>-.004)); o=over(o,c,a)
    c,a=place(fc,fa_,.66,0,.475); F_=lambda x,y:np.where(x<.03,-.5,(x-.045-.08*np.clip(.36-y,0,.5)+.022*np.sin(y*17+1))*1.22)
    D_=lambda x,y,f,r:(.015*f+.95*f**2+r.normal()*.13*f**1.5,-.22*f**2*(1 if y>.25 else .1)+.12*np.sin(x*7+y*5)*f**1.5+r.normal()*.13*f**1.5); o=dissolve(o,c,a,.025,F_,D_,5,shy=(.405,.03,.155,.125))
elif SC=='n1': o=over(bg,*sticker(al,col))
elif SC=='n3':
    hc=holo(col); gc,ga=sticker(al,hc,hx('#04203c'),'#a8fff8'); o=bg
    for s_,dx,dy in((.57,-.45,-.235),(.57,.45,-.235)): c,a=place(gc,ga,s_,dx,dy); o=over(o,c,a*.94)
    c,a=place(*sticker(al,col),.76,0,.30); o=over(o,c,a)
else:
    lc,la=sticker(al,col); hc,ha=sticker(al,holo(col),hx('#04203c'),'#a8fff8',4,7); s_=.082*UN; r6=np.random.RandomState(5); L=np.zeros((H,W),np.float32); cells=[]
    for i in range(-2,17):
        for j in range(-17,18): x=i*s_*1.5; y=(j+.5*(i%2))*s_*np.sqrt(3); cells.append((x,y))
    hexp=lambda x,y,k:np.array([(W/2+x+s_*k*np.cos(t),H/2+y+s_*k*np.sin(t)) for t in np.arange(6)*np.pi/3])
    mask=lambda P_:(lambda m:(cv2.fillPoly(m,[np.round(P_*16).astype(np.int32)],1.,cv2.LINE_AA,4),m)[1])(np.zeros((H,W),np.float32))
    hol=np.zeros((H,W),np.float32)
    for x,y in cells:
        if x>.02*UN: hol=np.maximum(hol,mask(hexp(x,y,1.02)))
    o=over(bg,lc,la*(1-hol))
    for x,y in sorted(cells):
        if x<=.02*UN or x>1.05*UN or abs(y)>1.05*UN: continue
        u=x/UN; f=max(0,(np.hypot(max(0,u-.02),.55*(y/UN+.05))-.34)/.55); d=f**1.5*.36*UN; a0=np.arctan2(y+.15*UN,x)+r6.uniform(-.35,.35); dx,dy=d*np.cos(a0),d*np.sin(a0); k=1.0-.34*min(1,f*1.2)*r6.uniform(.5,1.2); P0=hexp(x,y,k); m=mask(P0)*(ha>.5)
        if m.sum()<.18*2.6*(s_*k)**2: continue
        rot=np.degrees(r6.uniform(-.5,.5)*min(1,f*1.6)); A_=cv2.getRotationMatrix2D((W/2+x,H/2+y),rot,1); A_[0,2]+=dx; A_[1,2]+=dy; m=mask(P0); e=(m-mask(hexp(x,y,k*.94)))*(.35+.65*min(1,f*3)); c=hc*(1-.75*e[...,None])+hx('#d8ffff')*.75*e[...,None]; c=np.where((ha<.5)[...,None],hx('#0a5488')*.6+hx('#18a8d8')*.4,c).astype(np.float32); c=c*(1-.75*e[...,None])+hx('#d8ffff')*.75*e[...,None]
        c2=cv2.warpAffine(c.astype(np.float32),A_,(W,H),flags=cv2.INTER_LINEAR); m2=cv2.warpAffine(m,A_,(W,H),flags=cv2.INTER_LINEAR); D=1-st(cv2.distanceTransform((m2<.5).astype(np.uint8),cv2.DIST_L2,3)/S,2.2,3.4); o=over(o,np.zeros_like(o)+hx('#04182c'),D*(f>0)); o=over(o,c2,m2)
if SC=='n4' and TH:
    for (x0,y0),(x1,y1) in TH:
        t_=np.linspace(0,1,24); sag=.035*np.sin(np.pi*t_)*(abs(x1-x0)>.1); P_=[(x0+(x1-x0)*t,y0+(y1-y0)*t+g) for t,g in zip(t_,sag)]
        o=over(o,np.zeros_like(o)+hx('#0c0a20'),b.line(P_,.0105)); o=over(o,np.zeros_like(o)+hx('#dffcff'),b.line(P_,.0052)); kn=np.hypot(b.x-x1,b.y-y1); o=over(o,np.zeros_like(o)+hx('#0c0a20'),b.soft(.016-kn)); o=over(o,np.zeros_like(o)+hx('#e8ffff'),b.soft(.010-kn))
Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(P+f'full-new-{SC}{BG if SC=="n4" else ""}.png')
