"""pen and flat colour for the tressym: every lock of fur its own tapered stroke, every feather barbed and barred"""
import sys,json,numpy as np,cv2; from PIL import Image
import ink; from ink import hx,st,P; from backs import B
SC=sys.argv[1] if len(sys.argv)>1 else 'tr'; V=sys.argv[2]; OUT='tr'+V; d=ink.go(SC,ret=True); al,C,idx,names,lit,z,H,W=[d[k] for k in 'al C idx names lit z H W'.split()]; J=json.load(open(P+f'tr-{SC}.json')); S=W/1000; sc=W/5.55
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rs=np.random.RandomState(5); INK=hx('#0c0914'); M=lambda *q:np.isin(idx,[i for i,m in names.items() if m in q])
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),max(s,.3))
def noise(s,sx=None): n=cv2.GaussianBlur(rs.randn(H//2,W//2).astype(np.float32),(0,0),sigmaX=max(.5,(sx or s)/2),sigmaY=max(.5,s/2)); n=cv2.resize(n,(W,H)); return n/n.std()
T4=lambda s:np.array([hx(c) for c in s.split()],np.float32)
PAL={'w':T4('#4b3f78 #9c96c8 #ece9f6 #ffffff'),'s':T4('#1f1c46 #535a90 #9dabd2 #e6eefc'),'d':T4('#0c0a1c #16132e #2e2c54 #54578a'),
 'page':T4('#5a2c4a #b07a5c #f2dcae #fff8e0'),'cover':T4('#2a0818 #6a1024 #b4222e #f06a4a'),'gold':T4('#5a2010 #b4640e #f8b82a #fff4b0'),'ruby':T4('#5a0420 #b00a34 #ff2c50 #ffb0b8'),'rib':T4('#0a1450 #1c3ca0 #2c80e0 #a0dcff'),'ear':T4('#4a1438 #9a3a62 #e8809a #ffc4c4'),
 'fp':T4('#081a48 #0c4c80 #14a0b0 #8cf0e0'),'fs':T4('#06264c #0c5a84 #18a0b8 #98f0ec'),'fc':T4('#062a44 #0a6470 #1cb89c #b4fadc'),'fm':T4('#04263a #0a5058 #1c9484 #a4f0cc'),'tip':T4('#081440 #14348a #2468d4 #9cd4ff'),'bar':T4('#6a2414 #cc6a14 #ffc238 #fff4b4')}
PAL.update({'s':T4('#3a4286 #9eabda #dde6fa #ffffff'),'w':T4('#7d74b4 #cdc8ea #ffffff #ffffff'),'d':T4('#15143a #2b2e62 #4a5192 #7f89c4')})
WG={'a':dict(fp=T4('#053a5a #0a86a0 #1ed8d0 #c8fff0'),fs=T4('#06305a #0c70a8 #22b8e8 #c0f4ff'),fc=T4('#054a50 #0a9a88 #3cf0b8 #d8ffe8'),fm=T4('#05404a #0a8a80 #30dcb0 #d0ffe8'),tip=T4('#0a1c60 #1448b8 #2f84ff #b0dcff'),bar=T4('#8a3a08 #e08a10 #ffd23a #fff6b0')),
 'b':dict(fp=T4('#7a1c10 #dc5a10 #ffa41e #fff0a0'),fs=T4('#6a1420 #c83c1c #ff7a24 #ffdc90'),fc=T4('#8a3a08 #e89010 #ffd43a #fffac0'),fm=T4('#8a3a08 #e89010 #ffdc50 #fffcd0'),tip=T4('#4a0824 #a01430 #ec2c3c #ffb09a'),bar=T4('#5a0c20 #b01c2c #f0383a #ffc0a0')),
 'c':dict(fp=T4('#0a1450 #1838a8 #2f6cf0 #b0d8ff'),fs=T4('#0a1048 #142c90 #2456d8 #a0c8ff'),fc=T4('#0a3a78 #1478c8 #36b8ff #d0f4ff'),fm=T4('#0a4880 #1a90d8 #58d0ff #e0faff'),tip=T4('#06082c #0c1450 #18287c #6078d0'),bar=T4('#8a3a08 #e08a10 #ffd23a #fff6b0'))}
PAL.update(WG[V]); BG=dict(a=('#1c0a3c','#7a1ea0','#3a1064','#c04ad8','#0e0424'),b=('#120a4a','#3a34c8','#1c1478','#7a80ff','#080426'),c=('#e0208c','#ff8ccc','#f04aa8','#ffd0ea','#a00c68'))[V]
def cel(p,t,lv=(.10,.36,.72),w=.03):
    z_=np.zeros(t.shape+(3,),np.float32)+p[0]
    for l,c in zip(lv,p[1:]): q=st(t,l-w,l+w)[...,None]; z_=z_*(1-q)+c*q
    return z_
tone=np.clip(lit,0,1); tb=blur(tone,3*S); col=np.zeros((H,W,3),np.float32); pen=np.zeros((H,W),np.float32)
on=al>.5
for m in('page','cover','gold','ruby','rib','ear'): q=M(m); col[q]=cel(PAL[m],np.maximum(blur(tone,1.2*S),.38*(m in('ruby',)) + .20*(m=='gold')))[q]
q=M('fur'); col[q]=cel(PAL['s'],tone*.7)[q]; PW=np.isin(idx,J['fc']['pid']); col[PW]=cel(PAL['w'],np.maximum(blur(tone,1.5*S),.14))[PW]; LG=np.isin(idx,J['fc']['lid'])
def edge(a): e=np.zeros((H,W),bool); e[:,1:]|=a[:,1:]!=a[:,:-1]; e[1:]|=a[1:]!=a[:-1]; return e
# ---- feathers
n1=noise(1.3*S,1.3*S); clump=noise(9*S)
for f in J['fe']:
    m=(idx==f['i'])&on
    if m.sum()<30: continue
    ys,xs=np.nonzero(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; bx=np.s_[y0:y1,x0:x1]; mm=m[bx]; p,q=np.array(f['p'][:2]),np.array(f['q'][:2]); L=np.hypot(*(q-p)); a=(q-p)/L; X=xx[bx]-p[0]; Y=yy[bx]-p[1]; u=(X*a[0]+Y*a[1])/L; v=(-X*a[1]+Y*a[0])/L; 
    # follow the bend of the quill
    bend=(.10 if f['row'] in 'psc' else 0); v=v-0*bend; t=tb[bx]*.80+.24; r=f['row']; lx=np.abs(v)
    t=np.clip(t*1.02+.05*clump[bx]-.42*np.exp(-np.maximum(u-(.42 if r in'ps' else .30),0)/.07)*(u>.0)*(r!='m')*1.0,0,1); base=cel(PAL['f'+r],t)
    ck=u+.9*lx+.010*clump[bx]
    if r in 'ps':
        for c0,w0 in((.60,.035),(.745,.030)): k=((np.abs(ck-c0)<w0)[...,None]); base=np.where(k,cel(PAL['bar' if r=='p' else 'tip'],t),base)
        base=np.where((ck>.86)[...,None],cel(PAL['tip'],t),base); pen[bx]=np.maximum(pen[bx],mm*np.max([1-st(np.abs(ck-c),.004,.009) for c in((.565,.635,.715,.775,.86))],0)*.85)
    if r in'cm': base=np.where((ck>.88)[...,None],cel(PAL['bar'],t),base); pen[bx]=np.maximum(pen[bx],mm*(1-st(np.abs(ck-.88),.010,.018))*.85)
    col[bx]=np.where(mm[...,None],base,col[bx])
    g=4.3*S/L; ph=(u-.75*lx)/g+.45*clump[bx]*.6; w=np.clip(.44-.55*t,.05,.34); k=(1-st(np.abs(ph%1-.5)-w*.5*(.55+.45*np.sin(ph*1.7)),-.05,.06)); pen[bx]=np.maximum(pen[bx],k*mm*np.where(t<.10,.0,np.where(t<.74,.42,.10)))
    hl=(1-st(np.abs((ph+.5)%1-.5)-.10,-.05,.05))*(t>.36)*(np.abs(lx*L-14*S)<7*S)*mm; col[bx]=col[bx]*(1-.45*hl[...,None])+.45*hl[...,None]*np.array([1,1,1],np.float32)
    ph2=(u+.75*lx)/(5.4*S/L); k=(1-st(np.abs(ph2%1-.5)-np.clip(.30-.75*t,0,.22),-.05,.06)); pen[bx]=np.maximum(pen[bx],k*mm*(t<.26)*.7)
    pen[bx]=np.maximum(pen[bx],mm*(1-st(t+.03*np.sin(ph*6.28),.030,.055))*(r!='m'))                                    # spotted black under the row above
    qv=v-.004*np.sin(u*9); wq=.0042*sc/L*(1-.75*u); pen[bx]=np.maximum(pen[bx],mm*((np.abs(qv)>wq)&(np.abs(qv)<wq+1.2*S/L)&(u>.12)&(u<.93))*.95); kq=((np.abs(qv)<=wq)&(u<.93)&mm)[...,None]; col[bx]=np.where(kq,cel(PAL['f'+r],np.clip(t+.42,0,1)),col[bx])
    gl_=((np.abs(v*L/sc-.035-.02*np.sin(u*17+f['i']))<.007*np.clip(np.sin((u-.45)*6.5),0,1))&(t>.5)&mm); col[bx]=np.where(gl_[...,None],1,col[bx]); pen[bx][gl_]=0
    # splits in the vane
    for k_ in range(6 if r in'ps' else 2):
        uu=rs.uniform(.35,.95); sg=rs.choice((-1,1)); q_=(np.abs(u-uu-.8*(lx-.02))<(.010*np.clip((lx*L/sc-.03)/.08,0,1)))&(v*sg>0)&mm; pen[bx][q_]=.95
FE=M('feat')
# page lines
for k,L in J['ln']:
    p=np.array(L)[:,:2]; 
    cv=np.zeros((H,W),np.uint8)
    if k=='t':
        i=0
        while i<len(p)-1:   # broken into words of a hand nobody can read
            j=min(len(p)-1,i+rs.randint(2,4)); seg=np.linspace(0,1,14); A=np.stack([np.interp(seg,np.linspace(0,1,j-i+1),p[i:j+1,c]) for c in(0,1)],1); A[:,1]+=(np.sin(np.arange(14)*2.2+rs.rand()*6)*2.6-1)*S; cv2.polylines(cv,[(A*16).astype(np.int32)],False,255,max(1,round(1.25*S)),cv2.LINE_AA,4); i=j+rs.choice((0,1))
            if i==j: i=j
    else: cv2.polylines(cv,[(p*16).astype(np.int32)],False,170,max(1,round(1.1*S)),cv2.LINE_AA,4)
    pen=np.maximum(pen,cv/255.*M('page')*(.8 if k=='t' else .9))
# hatching on the hard things in shade
def hat(ang,gap,w): a=np.radians(ang); q=(xx*-np.sin(a)+yy*np.cos(a))/(gap*S)+.25*noise(24*S); return 1-st(np.abs(q%1-.5)-w,-.05,.05)
fe_=cv2.distanceTransform((~edge(np.where(on,idx,0))).astype(np.uint8),cv2.DIST_L2,5)/S
q=(np.abs(fe_-5.5)<.9)*M('cover','gold')*(yy>H*.6); col=np.where((q&M('cover'))[...,None],hx('#ffc24a'),col); pen=np.maximum(pen,q*M('gold')*.9)
pen=np.maximum(pen,st(noise(1.1*S,15*S)+.3*noise(40*S),2.0,2.4)*M('cover','page')*.85); pen=np.maximum(pen,st(noise(1.9*S),2.1,2.5)*st(noise(22*S),-.2,.7)*M('cover','page','gold')*.85)
cr2=np.abs(noise(12*S)+.3*noise(3*S)); pen=np.maximum(pen,(1-st(cr2,.02,.05))*st(noise(30*S),.2,.6)*M('cover')*.9); q=((fe_>2)&(fe_<3.4+1.3*noise(5*S))&M('cover','page')&(tone>.35))[...,None]; col=np.where(q,col*.4+hx('#ffe9c0')*.6,col)
hd=M('page','cover','gold','rib','ear'); pen=np.maximum(pen,hat(38,5.6,np.clip(.26-1.1*tb,0,.20))*hd*(tb<.24)*.92); pen=np.maximum(pen,hat(-52,6.0,np.clip(.33-.6*tb,0,.24))*hd*(tb<.55)*.9)
# ink on the joints
sid=cv2.medianBlur(idx.astype(np.uint16),3).astype(np.int32); sid[M('fur')&~PW]=1; e=edge(np.where(on,sid,0)); od=cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5)/S; wv=np.clip(1+.4*noise(24*S),.4,1.8); pen=np.maximum(pen,(1-st(od,1.5*wv,1.5*wv+1.0))*on)
Cn=np.maximum(np.abs(C-np.roll(C,2,0)).max(-1),np.abs(C-np.roll(C,2,1)).max(-1))>.5; pen=np.maximum(pen,st(blur((Cn&M('cover','gold','page','ruby')).astype(np.float32),.8*S),.3,.6)*.9)
k=np.array([-.42,.52,.74]); k/=np.linalg.norm(k); q=st(C@k,.965,.972)*M('gold','ruby'); col=col*(1-q[...,None])+q[...,None]
col=col*(1-pen[...,None])+INK*pen[...,None]
# ---- the coat
def coat(p,x,y,zq,s):
    ax=abs(x)
    if p=='head':
        if zq<-.02 and ax<.27 and y<-.26: return 'w'
        if ax<.035+.03*max(0,.2-zq) and zq<.30: return 'w'
        if zq<-.27: return 'w'
        if zq>.17 and ax<.34: return 'd' if np.cos((ax-.05)*36-(zq-.2)*2)>.35 or (zq<.215 and ax>.09) else 's'
        if ax>.26 and zq<.12: return 'd' if np.cos((zq+.30*ax)*27)>.45 else 's'
        return 's'
    if p=='tuft': return 'd'
    if p=='ear': return 'd' if zq>.55 else 's'
    if p=='body':
        if y<-.05 and ax<.25+.25*max(0,zq+.4) and zq>-.75: return 'w'
        return 'd' if np.cos(zq*11+ax*3+.4)>.45 else 's'
    if p=='leg': return 'w' if zq<-1.08 else ('d' if np.cos(zq*15+.8)>.45 else 's')
    if p=='paw': return 'w'
    if p=='tail': return 'd' if s>.86 or np.cos(s*24)>.25 else 's'
    return 's'
ORD=dict(arm=0,tail=1,body=2,leg=3,paw=4,ear=5,tuft=5.5,head=6); LEN=dict(head=.13,tuft=.15,ear=.085,body=.19,leg=.125,paw=.042,tail=.23,arm=.12)
zs=np.where(on,z,99); Q=[]
for t in J['st']:
    p,x,y,zz,dx,dy,nx,ny,nz,qx,qy,qz,s=t; ix,iy=int(x),int(y); zz=0 if p=='tuft' else zz
    if not(2<ix<W-2 and 2<iy<H-2) or zz>zs[iy-1:iy+2,ix-1:ix+2].min()+.075: continue
    if p=='head': r=np.hypot(qx,np.hypot(qy+.55,qz+.08)*.9); k=-r; L=.055+.24*max(0,r-.22); L=min(L,.21)*(1.25 if qz<-.1 and abs(qx)>.22 else 1)
    else: L=LEN[p]; k=-y if p in('body','leg') else -s if p in('tail','arm','tuft') else -qz if p=='ear' else y; k=-(-k)
    if p in('body','leg'): k=-y
    if p=='body' and qy<-.1 and abs(qx)<.25: L*=1.25
    if p=='leg' and qz<-1.0: L*=.7
    o=ORD[p]; 
    if p=='tail' and s>.30: o=2.5
    if p=='body' and qy<-.05 and qz>-.42 and abs(qx)<.30: o=3.5
    if p=='paw' and nz<.15: continue
    if p=='leg' and qz>-.27: continue
    Q.append((o,k+rs.randn()*(.02 if p in('head','ear','tail','arm') else 6*S),t,L*(.75+.5*rs.rand())))
Q.sort(key=lambda a:(a[0],a[1])); SS=2; X=cv2.resize(col,(W*SS,H*SS),interpolation=cv2.INTER_LINEAR); A=cv2.resize(al,(W*SS,H*SS)); rim=hx(BG[3])
u_=np.linspace(0,1,9); pf=np.sin(np.pi*np.minimum(1,u_*.93+.10))**.8*(1-u_)**.42
def leaf(x,y,dx,dy,L,w,cv,o=0):
    nx,ny=-dy,dx; cx=x+dx*L*u_+nx*cv*L*u_**2; cy=y+dy*L*u_+ny*cv*L*u_**2; hw=w*pf+o*(1-.6*u_); a=np.c_[cx+nx*hw,cy+ny*hw]; b=np.c_[cx-nx*hw,cy-ny*hw][::-1]; return (np.r_[a,b]*SS*16).astype(np.int32)
LT=np.array([-.62,-.78]); CL=dict(head=.17,ear=.20,tuft=.25,body=.16,leg=.20,tail=.17,arm=.3); BIG=dict(head=1.55,ear=1.5,tuft=1.0,body=1.75,leg=1.5,tail=1.75,arm=1.5)
def poly_(A_,c): cv2.fillPoly(X,[A_],tuple(map(float,np.clip(c,0,1))),cv2.LINE_AA,4)
def half(x,y,dx,dy,L,w,cv,side):   # the shaded side of a lock
    nx,ny=-dy,dx; cx=x+dx*L*u_+nx*cv*L*u_**2; cy=y+dy*L*u_+ny*cv*L*u_**2; hw=w*pf*side; m_=.12*w*side*np.sin(u_*7); return (np.r_[np.c_[cx+nx*m_,cy+ny*m_],np.c_[cx+nx*hw,cy+ny*hw][::-1]]*SS*16).astype(np.int32)
G={}
for q in Q: G.setdefault(q[0],[]).append(q)
for o in sorted(G):
    lock=[]; hair=[]
    under=[q for q in G[o]]
    for q in G[o]: (lock if rs.rand()<CL.get(q[2][0],.3) else hair).append(q)
    for kind,LS in((2,under),(0,lock),(1,hair)):
        for _,k,t,L in LS:
            p,x,y,zz,dx,dy,nx,ny,nz,qx,qy,qz,s=t; n=np.hypot(dx,dy)
            if n<1e-3: continue
            f=np.clip(n,.45,1); dx,dy=dx/n,dy/n; j=rs.randn()*(.02 if t[0]=='tuft' else .13 if kind==0 else .20); dx,dy=dx-dy*j,dy+dx*j; iy,ix=min(int(y),H-1),min(int(x),W-1); ct=coat(p,qx,qy,qz,s); near=p=='head' and np.hypot(qx,(qy+.55)*.9)<.40
            tn=float(tb[iy,ix]); tn=tn+.17+rs.randn()*(.07 if kind==2 else .03)
            if ct=='w': tn=max(tn,(.55 if p=='head' else .24 if qz>.08 else .48)+.08*rs.randn())
            elif p=='head': tn=max(tn,.31+.06*rs.randn())
            else: tn=max(tn,(.30 if ct=='s' else .16)+.06*rs.randn())
            P4=PAL[ct]; lv=int(np.digitize(tn,(.12,.36,.70))); cv=rs.randn()*.11+(.12 if qx>0 else -.12)*(p in('body','head')); tf=p=='tuft'; cv=cv*(.1 if tf else 1); sd=1 if (-dy*LT[0]+dx*LT[1])<0 else -1
            if kind==2:   # the coat laid in flat, colour against colour
                Lp=L*sc*f; w=max(1.5*S,Lp*.13); poly_(leaf(x,y,dx,dy,Lp*1.03,w,cv,.8*S),P4[max(0,lv-1)]); cv2.fillPoly(A,[leaf(x,y,dx,dy,Lp*1.03,w,cv,.8*S)],1.0,cv2.LINE_AA,4); poly_(leaf(x,y,dx,dy,Lp,w,cv),P4[lv])
            elif kind==0:
                if p=='leg' and qz<-1.10: continue
                if p in('tail','body') and nz<.35: L=L*.62
                if (p=='body' and qz<-1.05) or (p=='leg' and qz<-.9): L=L*.6
                Lp=L*sc*f*BIG.get(p,1.5)*(.72 if near else 1); w=max(2*S,Lp*(.165 if p!='tuft' else .085)); c=P4[lv]; e_=(.8 if near else 1.15)*S*(1.2 if lv<2 else 1)
                P1=leaf(x,y,dx,dy,Lp*1.06,w,cv,e_); poly_(P1,INK if lv==0 or nz<.22 else (P4[0]*.6+P4[1]*.4 if lv>1 else P4[0])); cv2.fillPoly(A,[P1],1.0,cv2.LINE_AA,4); poly_(leaf(x,y,dx,dy,Lp,w,cv),c); poly_(half(x,y,dx,dy,Lp,w,cv,sd),P4[lv]*.62+P4[lv-1]*.38 if lv else INK*.6+P4[0]*.4)
                if nx>.50 and nz<.75 and tn<.55 and rs.rand()<.35: poly_(half(x,y,dx,dy,Lp*.96,w*.62,cv,1 if -dy>0 else -1),rim)          # the circle's glow from behind
                elif lv>=2 and rs.rand()<.55: poly_(half(x+(-dy*-sd)*w*.40,y+(dx*-sd)*w*.40,dx,dy,Lp*.62,w*.26,cv,-sd),P4[3])
                for i_ in range(2 if not near and rs.rand()<.6 else 1): o_=rs.uniform(-.55,.55)*w; q0=rs.uniform(.12,.35); poly_(leaf(x+dx*Lp*q0-dy*o_*.8,y+dy*Lp*q0+dx*o_*.8,dx,dy,Lp*rs.uniform(.30,.52),max(.55*S,w*.055),cv),P4[0]*.8+P4[1]*.2 if lv>1 else INK)
            else:   # single hairs: black into the shade, white into the light
                if near or tf or rs.rand()<.55: continue
                Lp=L*sc*f*rs.uniform(.55,1.1); 
                if tn<.30 and rs.rand()<(.36-.9*tn)*(.35 if ct=='w' else 1): poly_(leaf(x,y,dx,dy,Lp,1.05*S,cv),INK)
                elif tn>.46 and rs.rand()<.16: poly_(leaf(x,y,dx,dy,Lp*.8,.95*S,cv),P4[3])
col2=cv2.resize(X,(W,H),interpolation=cv2.INTER_AREA); al2=np.clip(cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA),0,1)
cg=(M('ruby')|(M('gold')&(yy<H*.62))).astype(np.uint8); n_,L_,q_,_=cv2.connectedComponentsWithStats(cg); cg=(L_==1+np.argmax(q_[1:,4])).astype(np.uint8); F=blur(cg,.7*S); F=np.maximum(F,blur(cv2.dilate(cg,np.ones((3,3))),.7*S)); q=F[...,None]; col=col2*(1-q)+col*q; al=al2
# ---- the face, drawn
le=edge(np.where(LG,idx,0))&LG&(M('fur')&~PW); lm_=st(blur(cv2.dilate(le.astype(np.uint8),np.ones((3,3))),1.0*S),.25,.5)*st(noise(16*S),-.9,-.3)*(yy>H*.62); hc_=sum(hat(a_,5.2,np.clip(.30-.75*tb,0,.24))*(tb<.4) for a_ in(-52,)); col=col*(1-.9*lm_[...,None])+INK*.9*lm_[...,None]; X=cv2.resize(col,(W*SS,H*SS),interpolation=cv2.INTER_LINEAR); fc=J['fc']; pt=lambda L:np.array(L)[:,:2]
def smooth(Pt,n=24):
    Pt=np.asarray(Pt,float); Pt=np.r_[[2*Pt[0]-Pt[1]],Pt,[2*Pt[-1]-Pt[-2]]]; o=[]
    for i in range(1,len(Pt)-2):
        a,b,c,e=Pt[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    return np.array(o+[Pt[-2]])
fill=lambda Pt,c:cv2.fillPoly(X,[(np.asarray(Pt)*SS*16).astype(np.int32)],tuple(map(float,hx(c) if isinstance(c,str) else c)),cv2.LINE_AA,4)
def stroke(Pt,w0,w1,c,mid=None):   # a pen line that swells
    Pt=smooth(Pt); g=np.gradient(Pt,axis=0); g/=np.maximum(np.hypot(*g.T),1e-6)[:,None]; n=np.c_[-g[:,1],g[:,0]]; t=np.linspace(0,1,len(Pt)); w=(w0+(w1-w0)*t if mid is None else w0*(1-t)**2+2*mid*t*(1-t)+w1*t*t)*S; fill(np.r_[Pt+n*w[:,None],(Pt-n*w[:,None])[::-1]],c)
for e in fc['eyes']:
    U,L=smooth(pt(e['up'])),smooth(pt(e['lo'])); O=np.r_[U,L]; c0=O.mean(0); fill(c0+(O-c0)*1.24,INK); m=np.zeros((H*SS,W*SS),np.uint8); cv2.fillPoly(m,[(O*SS*16).astype(np.int32)],255,cv2.LINE_AA,4); r=np.hypot(*(np.array(e['r'][:2])-np.array(e['c'][:2]))); cx,cy=e['c'][:2]; bx=np.s_[int((cy-3*r)*SS):int((cy+3*r)*SS),int((cx-3*r)*SS):int((cx+3*r)*SS)]
    Y_,X_=np.mgrid[bx].astype(np.float32); X_=X_/SS-cx; Y_=Y_/SS-cy; rr=np.hypot(X_,Y_)/r; th=np.arctan2(Y_,X_); v=np.clip((Y_/r+1.0)/2,0,1)[...,None]
    I=hx('#0fa860')*(1-v)+hx('#d8ff4a')*v; I=I*(1-.55*st(rr,.85,1.35)[...,None]); ray=(np.sin(th*47+2*np.sin(th*7))>.25)&(rr>.56+.05*np.sin(th*19))&(rr<1.05+.14*np.sin(th*13)); I=np.where(ray[...,None],hx('#06502e'),I); ray=(np.sin(th*37+1.3)>.55)&(rr>.24)&(rr<.46); I=np.where(ray[...,None],hx('#f6ffa0'),I); I=np.where(((rr>1.02)&(np.sin(th*60)>-.2))[...,None],hx('#043020'),I); q=(1-st(np.abs(rr-.52),.05,.10))[...,None]; I=I*(1-.7*q)+hx('#ffe04a')*.7*q
    sl=np.hypot(X_/(r*.20),Y_/(r*1.0)); q=(1-st(sl,.94,1.02))[...,None]; I=I*(1-q)+INK*q; I=np.where((Y_/r<-.52+.0*X_)[...,None],I*.45,I)
    for hx_,hy_,hr in((-.36,-.42,.24),(.34,.40,.11)): q=(1-st(np.hypot(X_/r-hx_,Y_/r-hy_),hr-.03,hr+.03))[...,None]; I=I*(1-q)+q
    q=(m[bx]/255.)[...,None]; X[bx]=X[bx]*(1-q)+I.astype(np.float32)*q; stroke(pt(e['up']),2.0,6.5,INK,8.5); b=pt(e['up'])[-1]; a=pt(e['up'])[-2]; stroke([b,b+(b-a)*.55],6,.6,INK)
nz=pt(fc['nose']); c0=nz.mean(0); fill(c0+(nz-c0)*1.38,INK); fill(nz,'#e8708a'); fill(c0+(nz-c0)*np.array([.55,.35])+np.array([-3*S,-3.4*S]),'#ffc8d0')
for sg in(-1,1): fill(c0+np.array([[sg*9*S+3.4*S*np.cos(t),2.6*S+2.2*S*np.sin(t)] for t in np.linspace(0,6.28,14)]),INK)
stroke(pt(fc['mouth'][0]),2.4,2.6,INK); [stroke(pt(m),2.8,.8,INK,3.2) for m in fc['mouth'][1:]]
[stroke(pt(t_),1.2,1.6,INK,2.6) for t_ in fc['toes']]
for q in fc['dots']: fill(np.array([[q[0]+1.9*S*np.cos(t),q[1]+1.9*S*np.sin(t)] for t in np.linspace(0,6.28,12)]),INK)
A=cv2.resize(al,(W*SS,H*SS))
for w in fc['wh']: stroke(pt(w),2.9,1.3,INK); stroke(pt(w),1.6,.35,'#ffffff')
col=cv2.resize(X,(W,H),interpolation=cv2.INTER_AREA)
wm=np.zeros((H*SS,W*SS),np.uint8)
for w in fc['wh']: cv2.polylines(wm,[(smooth(pt(w))*SS*16).astype(np.int32)],False,255,max(2,int(4*S*SS*.8)),cv2.LINE_AA,4)
wm=cv2.resize(wm,(W,H),interpolation=cv2.INTER_AREA)/255.
# ---- behind: the magenta of his cards, and the circle the spell was drawn in
b=B(W,12,BG[0]); R=np.hypot(b.x,b.y+.12); th=np.arctan2(b.y+.12,b.x); b.mix(1-st(R,.35,1.45),BG[1],.95); w_=th*9/np.pi+1.6*R+.10*b.n(.3); b.mix((np.abs(w_%1-.5)<.25)*st(R,.10,.3),BG[2],.55); b.mix((np.abs((w_+.33)%1-.5)<.06)*st(R,.4,.9),BG[3],.45)
ph=w_*15+.25*b.n(.05); k_=np.abs(w_%1-.5); wd=np.clip(.10+.34*st(R,.35,1.25)-.30*st(k_,.05,.40)+.06*b.n(.14),0,.46); b.mix((1-st(np.abs(ph%1-.5)-wd,-.05,.05))*st(R,.30,.55),BG[4],.55)
b.mix((1-st(np.abs((R*34+.3*b.n(.06))%1-.5)-np.clip(.34*st(R,.85,1.5)+.05*b.n(.1)-.05,0,.3),-.05,.05))*(k_<.27),BG[4],.5)
r9=np.random.RandomState(8); kk=220; ai=(th+np.pi)/(2*np.pi)*kk; ii=np.floor(ai).astype(int)%kk; r0_=.86+r9.rand(kk)*.6; b.mix(((np.abs(ai%1-.5)<(.10+.34*r9.rand(kk))[ii]*np.clip((R-r0_[ii])/.45,0,1))&(r9.rand(kk)[ii]<.6))*1.,INK)
b.dots(np.clip(.42-.0*R-np.abs(R-.55)*.8,0,.4)*.8,BG[3],.035)
gl='#ffd24a'
def arc(r,w,c=gl,o=1): m=1-st(np.abs(R-r)-w,-.003,.003); b.mix(1-st(np.abs(R-r)-w,.0,.05),'#ff9a3a',.40*o); b.mix(1-st(np.abs(R-r)-w-.007,-.003,.003),'#3a0838',.9*o); b.mix(m,c,o)
arc(1.06,.016); arc(.88,.010); arc(.66,.012); r2=np.random.RandomState(3)
def seg(P_,w=.012): m=b.line(P_,w); b.mix(b.line(P_,w+.012),'#3a0838',.9); b.mix(m,gl)
pol=lambda r,a:(r*np.cos(a),r*np.sin(a)-.12)
for q in range(2): [seg([pol(.90,2*np.pi*(k_+q/2)/3-np.pi/2),pol(.90,2*np.pi*(k_+1+q/2)/3-np.pi/2)],.008) for k_ in range(3)]
for k_ in range(30):   # runes between the rings
    a0=2*np.pi*k_/30; c_=np.array(pol(.98,a0)); ux,uy=np.array([np.cos(a0),np.sin(a0)]),np.array([-np.sin(a0),np.cos(a0)]); g=lambda i,j_:tuple(c_+ux*(i-1)*.036+uy*(j_-.5)*.052); Pp=[g(*q_) for q_ in((0,0),(1,1),(2,0),(0,1),(1,0),(2,1))]; o_=r2.permutation(6)[:4]; seg([Pp[i] for i in o_],.010)
for k_ in range(26):
    a0,r0,s0=r2.rand()*6.28,r2.uniform(.45,1.3),r2.uniform(.012,.034); x0,y0=pol(r0,a0); b.mix(b.soft(s0*.5-np.sqrt(np.abs(b.x-x0)*np.abs(b.y-y0))*1.5-np.hypot(b.x-x0,b.y-y0)*.22),'#fff4c0')
b.fr(BG[4],.95,1.4,.6); bg=b.c
a_=np.maximum(al,wm); sol=(al>.5).astype(np.uint8); dd=cv2.distanceTransform(1-sol,cv2.DIST_L2,5)/S; dd=blur(dd,1.0*S); q=(1-st(dd,10.5,12))[...,None]; bg=bg*(1-q)+hx('#fff6ff')*q; q=(1-st(dd,5.4,6.6))[...,None]; bg=bg*(1-q)+INK*q
# where the pen ran past the edge
o=bg*(1-al[...,None])+col*al[...,None]; q=wm[...,None]*(1-al[...,None]); o=o*(1-q)+col*q
Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(P+f'full-new-{OUT}.png')
