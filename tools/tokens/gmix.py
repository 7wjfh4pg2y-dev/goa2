"""the Glitch: one watch, one place, two ages; the picture slips, and in the watch's face time falls down a pit of itself"""
import sys,json,numpy as np,cv2; from PIL import Image; from ink import hx,st,P; from backs import B,ridge
L=lambda n:(lambda z:(z['c'],z['a']))(np.load(P+f'lay-{n}.npz')); OUT=sys.argv[1] if len(sys.argv)>1 else 'gx'
c6,a6=L('ng6'); c7,a7=L('ng7'); s0,_=L('ng2'); s8,_=L('ng8'); H,W=a6.shape; S=W/1000; UN=70/176*W; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); INK=hx('#0a0814')
if s0.shape[0]!=H: s0=cv2.resize(s0,(W,H),interpolation=cv2.INTER_AREA)
if s8.shape[0]!=H: s8=cv2.resize(s8,(W,H),interpolation=cv2.INTER_AREA)
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),max(s,.3)); over=lambda bg,c,a:bg*(1-a[...,None])+c*a[...,None]; flat=lambda co:np.zeros((H,W,3),np.float32)+hx(co)
def sticker(c,a,kl='#fffaf0',i=5,k=10): dd=blur(cv2.distanceTransform((a<.5).astype(np.uint8),cv2.DIST_L2,5)/S,1*S); q1=1-st(dd,k,k+1.5); q2=1-st(dd,i,i+1.2); o=flat(kl)*(1-q2[...,None])+INK*q2[...,None]; return (o*(1-a[...,None])+c*a[...,None]).astype(np.float32),np.maximum(q1,a).astype(np.float32)
# ---- the pit: each turn of the spiral lies deeper behind the dial than the last
J=json.load(open(P+'gw3.json')); o_=np.array(J['o']); ax={k:np.array(J[k])-o_ for k in 'xyz'}; A=np.linalg.inv(np.stack([ax['x'],ax['z']],1)); PU=W/5.35; r0,r1=.47,1.40; Pd=np.log(r1/r0); al=np.arctan(Pd/(2*np.pi)); RD=1.022
dep=lambda R:-.06+.86*(1-np.clip(R/RD,0,1))**1.2
from concurrent.futures import ThreadPoolExecutor
def local(X,Y):
    u,v=(X+.5)/W-.5-o_[0],.5-(Y+.5)/H-o_[1]; x=z=0*u; 
    for i in range(34): D=dep(np.hypot(x,z)); p,q=u-ax['y'][0]*D,v-ax['y'][1]*D; x2=A[0,0]*p+A[0,1]*q; z2=A[1,0]*p+A[1,1]*q; x,z=.4*x+.6*x2,.4*z+.6*z2
    return x,z
r_=np.random.RandomState(4); no=blur(r_.randn(H,W),9*S); no/=no.std(); nf=blur(r_.randn(H,W),2.5*S); nf/=nf.std()
def pit(flip,ss=3):
    out=np.zeros((H,W,3),np.float32); xb,yb=xx[BB],yy[BB]
    for i in range(ss):
        for j in range(ss):
            x,z=local(xb+(i-(ss-1)/2)/ss,yb+(j-(ss-1)/2)/ss); R=np.hypot(x,z)+1e-6; w=np.log(R/r1*1.36)+1j*np.arctan2(-z,x); w=w/(np.cos(al)*np.exp(1j*al)); u=np.mod(w.real,Pd); k=np.floor(w.real/Pd); rr=np.exp(u)*r0; mx=(rr*np.cos(w.imag)*PU+W/2).astype(np.float32); my=(rr*np.sin(w.imag)*PU+H/2).astype(np.float32)
            T=-(k-w.imag/(2*np.pi)) if np.sign(al)>0 else -(k+w.imag/(2*np.pi)); ph=np.abs(((T*.5+(.0 if flip else .5)+.12))%1-.5)*2; g=st(ph+.02*nf[BB],.48,.52)[...,None]
            out[BB]+=cv2.remap(s0,mx,my,cv2.INTER_LINEAR)*g+cv2.remap(s8,mx,my,cv2.INTER_LINEAR)*(1-g)
    return out/ss**2
X0,Z0=local(xx,yy); R=np.hypot(X0,Z0); inn=1-st(R,RD-.004,RD+.002); q_=np.argwhere(inn>0); BY0,BX0=q_.min(0); BY1,BX1=q_.max(0)+1; BB=(slice(BY0,BY1),slice(BX0,BX1))
def fill(c,flip):
    D=pit(flip); th=np.arctan2(Z0,X0)
    sh=np.cos(th-np.radians(150))*(.55+.45*st(R,.05,.6))+.03*no-.15*st(R,.45,.05)-.40*st(R,.94,1.02)*(np.cos(th-np.radians(125))>-.2)
    lum=D.mean(-1); s1=st(sh,.30,.33); s2=st(sh,.70,.73); D=D*(1-s1[...,None]*np.float32([.34,.27,.16])); D=D*(1-s2[...,None]*np.float32([.34,.28,.16]))
    q=np.abs((th*np.where(R>.30,27,14)+.12*no)%1-.5); D=over(D,flat('#0a0814'),(1-st(q-.30*np.clip((sh-.22)*1.1,0,.8),-.05,.05))*st(sh,.22,.30)*st(R,.16,.26)*.85)   # pen strokes that run down into it
    gl=np.exp(-(R/.15)**2)+.45*np.exp(-(R/.30)**2); D=1-(1-D)*(1-hx('#30d8ff')*np.clip(gl,0,1)[...,None]); 
    for q_,co in((.100,'#7af0ff'),(.066,'#ffffff')): D=over(D,flat(co),1-st(R+.004*nf,q_-.006,q_+.006))
    o=over(c,D.astype(np.float32),inn); return over(o,flat('#0a0814'),np.exp(-((R-RD)/.018)**2)*inn)
def put(c,a,s_=.80,dx=-.045,dy=.071): m=np.float32([[s_,0,W/2*(1-s_)+dx*UN],[0,s_,H/2*(1-s_)+dy*UN]]); return cv2.warpAffine(c,m,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE),cv2.warpAffine(a,m,(W,H))
EX=ThreadPoolExecutor(4); FN=EX.submit(lambda:put(*sticker(fill(c6,False),a6))); FT=EX.submit(lambda:put(*sticker(fill(c7,True),a7,'#ffe4d0')))
# ---- open space, the stars dragged round into rings; blue-shifted now, red-shifted then
def PN(b,R,th):   # noise combed round the centre: long along the turn, short across it
    r=np.random.RandomState(13); o=0
    for nr,na,w,sm in((26,14,.42,1.),(70,26,.22,1.)):
        g=r.randn(nr,na).astype(np.float32); g=np.hstack([g,g[:,:3]]); u=np.clip(R/1.75,0,.98)*(nr-3)+1; v=((th+2.3*np.log(R+.15))/(2*np.pi)%1)*na+1; o=o+w*cv2.remap(g,v.astype(np.float32),u.astype(np.float32),cv2.INTER_CUBIC)
    return o
def world(old):
    b=B(W,31,'#000000'); r=np.random.RandomState(6); cx,cy=.12,.10; dx,dy=b.x-cx,b.y-cy; R=np.hypot(dx,dy); th=np.arctan2(dy,dx)
    pal=('#180410','#3c0a1c','#6c1424','#a82a24','#e06a30') if old else ('#040a20','#081c44','#0c3c70','#1470a0','#44b8c8'); ln='#ffb060' if old else '#a8f0ff'; I='#0a0208' if old else '#02040e'; b.mix(b.x*0+1,pal[0])
    f=np.cos(2*(th+1.9*np.log(R+.12))+.6)+PN(b,R,th)-.35*np.abs(R-.8)   # two arms of gas, winding in
    for lv,co in zip((-.15,.30,.72,1.08),pal[1:]): b.mix(st(f,lv,lv+.035),co)
    b.dots(np.clip(.34-np.abs(f-.25)*.55,0,.32),pal[3],.030); q=np.abs((R*34+.10*b.n(.2))%1-.5); b.mix((1-st(q-.30*np.clip(-.1-f,0,.8),-.05,.05)),I,.8)
    n=46; k=np.floor((R-.30)*n).astype(int); fr=((R-.30)*n)%1-.5   # each ring carries a few stars, smeared by the turn
    for q in range(3):
        a0,ln_,wd,br=[np.random.RandomState(20+q).rand(4,200)[z] for z in range(4)]; kk=np.clip(k,0,199); d=(th-a0[kk]*2*np.pi)%(2*np.pi); L_=(.12+1.0*ln_[kk]**2.2); on=(k>=0)&(d<L_)&(br[kk]<(.62 if q<2 else .4)); tp=np.clip(d/L_,0,1); w_=(.10+.26*wd[kk])*(1-tp)**.7
        b.mix(on*(1-st(np.abs(fr)-w_,-.07,.07)),(ln if q else '#ffffff') if br[0]>-1 else ln,.95)
    for i in range(26):   # the near ones hold still
        x,y=r.uniform(-1.1,1.1),r.uniform(-1.1,1.1); z=r.uniform(.010,.034)
        if i>8: b.mix(b.soft(z*.32-np.hypot(b.x-x,b.y-y)),'#ffffff'); continue
        g_=np.sqrt(np.abs(b.x-x))+np.sqrt(np.abs(b.y-y)); b.mix(b.soft(np.sqrt(z*2.1)-g_,3),'#ffffff')
    px,py,pr=(-.70,-.255,.165) if old else (-.46,-.55,.105); K=pr/.165; pd=np.hypot(b.x-px,b.y-py); a=-.38; u=(b.x-px)*np.cos(a)+(b.y-py)*np.sin(a); v=-(b.x-px)*np.sin(a)+(b.y-py)*np.cos(a)
    if not old:   # a world with its ring
        e=np.hypot(u,v*3.6); ring=b.soft(.315*K-e)*b.soft(e-.215*K); body_=b.soft(pr-pd); front=ring*(v>0)
        b.shape(ring,'#f0c878',.006,.3,hx(I)); b.mix(ring*(np.abs(e-.262*K)<.006),I); b.shape(body_,'#e8785c',.009,.4,hx(I)); b.mix(body_*(np.abs((v*21+.25*b.n(.12))%1-.5)<.20),'#ffb884'); b.mix(body_*st(np.hypot(b.x-px+.05,b.y-py+.05),.115,.121),'#7c2850',.85); b.mix(body_*(v<0)*(v>-.05)*0,I); b.shape(front,'#f0c878',.006,.3,hx(I)); b.mix(front*(np.abs(e-.262*K)<.006),I)
    else:   # what is left of it
        for i,(ax_,ay,s_) in enumerate(((-.07,-.05,.10),(.07,-.02,.085),(-.02,.09,.075),(.13,.10,.045),(-.16,.07,.05),(.19,-.09,.035),(-.19,-.12,.03),(.05,-.16,.035))):
            m=b.poly([(px+ax_+s_*r.uniform(.75,1.15)*np.cos(t),py+ay+s_*r.uniform(.75,1.15)*np.sin(t)) for t in np.linspace(0,2*np.pi,8)[:-1]]); b.shape(m,'#8a3a3c',.007,.4,hx(I)); b.mix(m*st(np.hypot(b.x-px-ax_+.03,b.y-py-ay+.03),s_*.75,s_*.8),'#3c1024')
    for x,y,s_ in((-.80,.52,.045),(-.66,.42,.022),(.80,.50,.036),(.70,.30,.020),(.52,-.70,.026),(-.70,-.02,.026),(-.78,.12,.040),(.78,-.22,.030)):   # splinters of the rock, adrift
        Q=[(x+s_*r.uniform(.7,1.2)*np.cos(t),y+s_*r.uniform(.6,1.0)*np.sin(t)) for t in np.linspace(0,2*np.pi,8)[:-1]]; m=b.poly(Q); b.mix(b.soft(.012-0*m)*0,I); b.shape(m,'#7a5058' if old else '#6a80b8',.007,.4,hx(I)); b.mix(m*st(np.hypot(b.x-x+s_*.35,b.y-y+s_*.35),s_*.8,s_*.86),'#2c1420' if old else '#1a2648')
    b.fr(I,.95,1.4,.5); return b.c.astype(np.float32)
FU=[EX.submit(world,False),EX.submit(world,True),FN,FT]
wn,wo,now,then=[f_.result() for f_ in FU]
Image.fromarray((np.clip(np.hstack([over(wn,*now),over(wo,*then)]),0,1)*255).astype(np.uint8)).resize((1400,700),Image.LANCZOS).save(P+'gx-worlds.png')
Y=(yy-H/2)/UN; X=(xx-W/2)/UN; sh=lambda im,dx:cv2.warpAffine(im,np.float32([[1,0,dx*UN],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
CUT=[(-1.4,-.38,0,0),(-.38,-.13,.17,1),(-.13,.36,0,0),(.36,.60,-.15,1),(.60,1.4,0,0)]
o=np.zeros((H,W,3),np.float32)
for y0,y1,dx,old in CUT:
    m=(Y>=y0)&(Y<y1); q=sh(wo if old else wn,dx*.5); c,a=then if old else now
    if abs(dx)>.05:
        for d,co in((-.075*np.sign(dx),'#ff2e88'),(-.038*np.sign(dx),'#28f0ff')): q=over(q,flat(co),sh(a,dx+d))
    q=over(q,sh(c,dx),sh(a,dx)); o[m]=q[m]
for y0 in [c[0] for c in CUT[1:]]: d=np.abs(Y-y0); o=over(o,flat('#0a0814'),1-st(d,.0085,.0105))
r=np.random.RandomState(5); ys=[c[0] for c in CUT[1:]]
for k in range(8):   # a few squares that have not caught up
    x0=r.uniform(.55,.95)*r.choice((-1,1)); y0=ys[k%len(ys)]+r.uniform(-.03,.03); w,h=r.uniform(.025,.075),r.choice((.012,.018)); m=(np.abs(X-x0)<w)&(np.abs(Y-y0)<h); e=(np.abs(X-x0)<w+.007)&(np.abs(Y-y0)<h+.007); o[e]=INK; o[m]=hx(('#28f0ff','#ff2e88','#fffbe0')[k%3])
Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(P+f'full-new-{OUT}.png')
