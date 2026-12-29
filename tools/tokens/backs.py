# A setting of its own behind each token. Units: the visible square is -1..1 both ways (y down).
#   python backs.py [scene ...]   -> full-new-<scene>.png (cut-<scene>.npz = the drawing lifted off its old burst, see cut.py)
import os,sys,numpy as np,cv2; from PIL import Image
hx=lambda c:np.array([int(c[i:i+2],16)/255 for i in (1,3,5)],np.float32)
INK=hx('#0c0914')
def st(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class B:
    def __init__(s,W,seed,base):
        s.W=W; s.h=70/176*W; s.r=np.random.RandomState(seed); y,x=np.mgrid[0:W,0:W].astype(np.float32); s.x=(x-W/2)/s.h; s.y=(y-W/2)/s.h; s.px=1/s.h*W/1500; s.c=np.zeros((W,W,3),np.float32)+hx(base)
    def n(s,sz,sx=None):   # soft noise, unit spread; sz in units
        k=8; g=s.r.randn(s.W//k+1,s.W//k+1).astype(np.float32); q=s.h/k; g=cv2.GaussianBlur(g,(0,0),sigmaX=max(.6,(sx or sz)*q),sigmaY=max(.6,sz*q)); g=cv2.resize(g,(s.W,s.W),interpolation=cv2.INTER_CUBIC); return (g-g.mean())/g.std()
    def mix(s,m,co,o=1): m=np.clip(m*o,0,1).astype(np.float32)[...,None]; s.c=s.c*(1-m)+(hx(co) if isinstance(co,str) else co)*m
    def soft(s,d,w=1.2): return st(d,-w*s.px,w*s.px)        # signed distance-ish field (units) -> edge
    def poly(s,P): m=np.zeros((s.W,s.W),np.uint8); q=((np.array(P)*s.h+s.W/2)*16).astype(np.int32); cv2.fillPoly(m,[q],255,cv2.LINE_AA,4); return m.astype(np.float32)/255
    def line(s,P,w,closed=False): m=np.zeros((s.W,s.W),np.uint8); q=((np.array(P)*s.h+s.W/2)*16).astype(np.int32); cv2.polylines(m,[q],closed,255,max(1,round(w*s.h)),cv2.LINE_AA,4); return m.astype(np.float32)/255
    def ring(s,x,y,r,w,a0=0,a1=360): m=np.zeros((s.W,s.W),np.uint8); cv2.ellipse(m,(int((x*s.h+s.W/2)*16),int((y*s.h+s.W/2)*16)),(int(r*s.h*16),)*2,0,a0,a1,255,max(1,round(w*s.h)),cv2.LINE_AA,4); return m.astype(np.float32)/255
    def edge(s,m,w,wob=.5):   # an inked contour round a mask, thick and thin
        b=(m>.5).astype(np.uint8); d=np.minimum(cv2.distanceTransform(b,cv2.DIST_L2,5)+cv2.distanceTransform(1-b,cv2.DIST_L2,5),1e4)/s.h; t=w*(1+wob*np.clip(s.n(.09),-1.6,1.6)); return 1-st(d,t-1.5*s.px,t+1.5*s.px)
    def shape(s,m,co,w=.011,wob=.5,ink=INK): s.mix(m,co); s.mix(s.edge(m,w,wob),ink)
    def dots(s,f,co,size=.03):   # f = 0..1 size of the dots
        u,v=(s.x+s.y)/size*.7071,(s.x-s.y)/size*.7071; d=np.hypot(u%1-.5,v%1-.5); s.mix(1-st(d-np.clip(f,0,1)*.5,-.05,.05),co)
    def hatch(s,m,ang,co=INK,gap=.03,w=.3,o=1,only=0):   # pen strokes that swell and break
        a=np.radians(ang); u=(s.x*-np.sin(a)+s.y*np.cos(a))/gap+.35*s.n(.25); v=s.n(.10,.10); s.mix((1-st(np.abs(u%1-.5)-w*np.clip(m+.18*v-.15,0,1),-.06,.06))*(st(m,.005,.05) if only else 1),co,o)
    def fr(s,co='#0a0814',a=.95,b=1.35,o=.45): s.mix(st(np.hypot(s.x,s.y),a,b),co,o)
def ridge(b,y0,amp,rough,seed,n=70,x0=-1.35,x1=1.35,peaks=()):
    r=np.random.RandomState(seed); X=np.linspace(x0,x1,n); Y=np.full(n,y0,float); f=1.6
    for k in range(5): Y+=amp*rough**k*np.sin(X*f+r.rand()*7); f*=2.1
    for p,h,w in peaks: Y-=h*np.clip(1-np.abs(X-p)/w,0,1)**1.15
    Y+=r.randn(n)*amp*.06; return np.r_[np.c_[X,Y],[[x1,1.5],[x0,1.5]]]

def mside(W):   # Pyro: a hide of great dragon scales, lit by its own fire
    b=B(W,3,'#2a0714'); r=np.random.RandomState(5); q=.25; fx,fy=.62,.26; rows=range(-8,9)
    sw=q*2*.86; RT=r.rand(17,20)-.5; no=b.n(.12); C=np.stack([hx(c) for c in ('#4c0d20','#8a1722','#cf3a1c','#ff8a1e')])
    for i in reversed(rows):          # each row overlaps the one under it, like roof tiles
        y=i*q*.62; of=.5*(i%2); J=np.round(b.x/sw-of); X=(b.x-(J+of)*sw)/q; Y=(b.y-y)/q; ov=st(b.y-(y-q*.75),-.004,.004)
        if y-q>1.05 or y+q<-1.05: continue
        d=np.abs(X)**1.9+np.where(Y>0,np.maximum(Y,0)**1.75,0)-1; m=st(-d,-.02,.02)*ov
        cx=(J+of)*sw; g=np.clip(1.15-np.hypot(cx-fx,(y-fy)*1.05)/1.0,0,1)+.13*RT[i+8,(J.astype(int)+10)%20]; g=np.clip(g,0,1); t=g*3; k=np.minimum(t.astype(int),2); t=(t-k)[...,None]; co=C[k]*(1-t)+C[k+1]*t
        b.mix(m,co); b.mix(m*st(Y,.15,-.75)*.7,'#1c0410')
        rim=st(d,-.36,-.29)*st(Y,.05,.35); b.mix(m*rim*st(-X,-.7,.4),np.clip(co*1.3+.10*g[...,None],0,1))
        pen=np.abs(((X*(1+.25*Y))/.105+.3*no)%1-.5); b.mix((1-st(pen-.40*np.clip(.55-.35*np.abs(X)-.55*Y,0,.5),-.06,.06))*m*(1-rim),'#1c0410',.75)
        b.mix(st(np.abs(d),.095*(1+.3*no),.055)*ov,INK)
    for k in range(40):
        x,y=r.rand()*2-.9,r.rand()*2.2-1.1; z=.006+.012*r.rand()**2; b.mix(b.soft(z-np.abs(b.x-x)-np.abs(b.y-y)*.7),'#ffd84a')
    b.fr('#14030a',.75,1.25,.55); return b.c
def twhole(W):   # the Turret: Trinkets' own blueprint
    b=B(W,4,'#1450a0'); b.mix(st(b.n(.5),-.6,1.6),'#1f66bd',.8); b.mix(st(b.n(.03,.03),1.2,2.6),'#0e3f86',.35)
    lt='#cfe8ff'
    for g,w,o in ((.1,.0035,.28),(.5,.007,.5)):
        for q in (b.x,b.y): d=np.abs((q/g+.5)%1-.5)*g; b.mix(1-st(d,w*.6,w*1.6),lt,o)
    w=.0125; cx,cy=.10,-.04; a=np.radians(-12); d=lambda t,o=0:(cx+np.cos(a)*t-np.sin(a)*o,cy+np.sin(a)*t+np.cos(a)*o)
    for r_ in (.62,.80): b.mix(b.ring(cx,cy,r_,w),lt,.95)
    for k in range(36): t=np.radians(k*10); r2=.86 if k%3 else .91; b.mix(b.line([(cx+.80*np.cos(t),cy+.80*np.sin(t)),(cx+r2*np.cos(t),cy+r2*np.sin(t))],.011),lt)
    def dash(p,q,w=.010,on=(.075,.03,.02,.03)):
        p,q=np.array(p),np.array(q); L=np.hypot(*(q-p)); t=0; k=0
        while t<L: e=min(L,t+on[k%4]); (k%2==0) and b.mix(b.line([p+(q-p)*t/L,p+(q-p)*e/L],w),lt,.95); t=e; k+=1
    dash(d(-1.7),d(1.7)); dash(d(0,-1.6),d(0,1.6))
    def arrow(p,q):
        p,q=np.array(p,float),np.array(q,float); b.mix(b.line([p,q],w*.8),lt); u=(q-p)/np.hypot(*(q-p)); v=np.array([-u[1],u[0]])
        for e,s_ in ((p,1),(q,-1)): b.mix(b.poly([e,e+u*s_*.075+v*.024,e+u*s_*.075-v*.024]),lt)
    arrow((-.93,-.62),(-.93,.70)); [b.mix(b.line([(-.99,y),(-.62,y)],.007),lt) for y in (-.62,.70)]
    arrow((-.62,-.93),(.42,-.93)); [b.mix(b.line([(x,-.99),(x,-.74)],.007),lt) for x in (-.62,.42)]
    # a gear worked out in the corner
    gx,gy=.80,-.72; P=[]
    for k in range(48): t=np.radians(k*7.5+3); q=.235 if k%4<2 else .185; P.append((gx+q*np.cos(t),gy+q*np.sin(t)))
    m=b.poly(P); b.mix(m,'#1450a0',.85); b.mix(b.line(P,.013,True),lt); [b.mix(b.ring(gx,gy,q,.010),lt) for q in (.125,.05)]
    b.hatch(b.soft(.125-np.hypot(b.x-gx,b.y-gy))*(1-b.soft(.05-np.hypot(b.x-gx,b.y-gy))),45,hx(lt),.028,.16)
    b.fr('#071f4c',.85,1.3,.55); return b.c
def msign(W):   # Min's hidden mine: worn hazard paint
    b=B(W,6,'#f5b50f'); b.mix(st(b.n(.4),0,1.6),'#ffcb2e',.8); b.mix(st(b.n(.3),.3,1.8),'#dc8f0a',.7)
    u=(b.x+b.y)*.7071/.47+.30+.008*b.n(.05); d=(np.abs(u%1-.5)-.25)*.47; m=b.soft(-d); 
    chip=st(b.n(.028)+.35*b.n(.3),2.1,2.25); m=m*(1-chip); b.mix(m,'#17131c'); b.mix(b.edge(m,.006,.6)*.9,INK); hole=(1-m)*st(b.n(.025)+.3*b.n(.3),2.7,2.85); b.shape(hole*1.,'#6b5a52',.005)
    b.hatch(m*st(b.y+b.x*.3,-.9,1.2)*.8,45,hx('#3d3644'),.030,.22); b.hatch((1-m)*st(b.y,-.2,1.2)*.8,-45,hx('#a85f06'),.032,.26)
    r=np.random.RandomState(3)
    for k in range(26): x,y=r.rand(2)*2.4-1.2; a=r.rand()*.7-.9; L=.08+.22*r.rand(); b.mix(b.line([(x,y),(x+np.cos(a)*L,y+np.sin(a)*L)],.005+.004*r.rand()),'#ffe9a8' if k%2 else '#17131c',.8)
    b.fr('#2a0f04',.8,1.35,.6); return b.c
def xdeath(W):   # the Grenade: a whirlpool with the bomb at its eye
    b=B(W,8,'#170a2c'); cx,cy=0,-.06; X,Y=b.x-cx,b.y-cy; r=np.hypot(X,Y)+1e-4; a=np.arctan2(Y,X); wv=.05*b.n(.16)
    s_=a/(2*np.pi)*7+1.9*np.log(r+.10)+wv; f=s_%1
    for lo,hi,co in ((.10,.80,'#3d1470'),(.22,.70,'#6a1fa0'),(.34,.60,'#a62aa8'),(.42,.52,'#ff5a6e')):
        t=np.clip(.55+r*.55,.4,1.1); mid=(lo+hi)/2; hw=(hi-lo)/2*t; b.mix(b.soft((hw-np.abs(f-mid))*r*.75,1.5),co)
    d=np.abs(f-.45)-.35*np.clip(.55+r*.55,.4,1.1); w=.012*(1+.5*b.n(.1)); b.mix(1-st(np.abs(d)*r*.8,w*.6,w*1.3),INK)
    s2=s_*9; ln=np.abs(s2%1-.5); b.mix((1-st(ln-.16*np.clip(b.n(.12)-.1,0,1.4),-.05,.05)),INK,.75)
    b.mix(1-st(r,.25,.8),'#170a2c',.55); b.fr('#0a0414',.85,1.35,.6); return b.c
def xsmoke(W):   # the Smoke Bomb: a getaway by night, a thin moon in the gap between the clouds
    b=B(W,9,'#170b3a'); f=b.y+.04*b.n(.2,.8); b.mix(b.soft(f+.62),'#25125a'); b.mix(b.soft(f+.34),'#3a1c80'); b.mix(b.soft(f+.12),'#5a2ba6'); b.dots(.30*st(f,-.1,-.6),'#120730',.034)
    mx,my,R=-.225,-.46,.115; d=np.hypot(b.x-mx,b.y-my); m=b.soft(R-d)*(1-b.soft(R*.86-np.hypot(b.x-mx-R*.48,b.y-my+R*.20))); b.shape(m,'#ffe27a',.010,.3)
    for x,y,q in ((-.30,-.27,.055),(-.12,-.62,.045),(-.13,-.30,.03),(.36,-.32,.05),(-.36,-.62,.03),(-.74,.13,.04),(.44,-.22,.03),(.33,-.44,.03)):
        b.mix(b.soft(q*.42-np.sqrt(np.abs(b.x-x)*np.abs(b.y-y))*1.5-np.hypot(b.x-x,b.y-y)*.42),'#fff6d0')
    return b.c
def xr(W):   # Wuk's Tree: mist lying in jade hills
    b=B(W,10,'#f6d58e'); f=b.y+.02*b.n(.3,1.)
    for y,co in ((-.95,'#f9e0a2'),(-.62,'#fbeabb'),(-.30,'#fdf3d3')): b.mix(b.soft(f-y),co)
    g=b.y/.022+.9*b.n(.18,1.4); b.mix(1-st(np.abs(g%1-.5),.05,.13),'#e0a94e',.42*0+.35)   # woodblock grain
    for i,(y,am,co,sh,pk) in enumerate(((.02,.05,'#a9d3bd','#8cc2aa',[(-.75,.34,.34),(-.28,.2,.3),(.62,.42,.36),(1.05,.2,.3)]),(.22,.05,'#63ab98','#4a9484',[(-1.0,.34,.4),(-.5,.2,.3),(.9,.36,.4),(.36,.14,.3)]),(.42,.05,'#2f7f78','#22655f',[(-.72,.2,.35),(.62,.16,.3),(1.15,.24,.3)]),(.62,.04,'#17534f','#0f3e3c',[(-1.1,.16,.4),(1.0,.12,.4)]))):
        m=b.poly(ridge(b,y,am,.5,20+i,peaks=pk)); b.shape(m,co,.009+.0015*i); b.hatch(m*st(b.y-y,-.45,.1)*.75,70 if i%2 else 110,hx(sh),.034,.42)
        if i<3:
            k=st(b.y-(y+.12)+.035*b.n(.10,.5),-.0,.012)*0+b.soft(.045+.018*b.n(.05,.5)-np.abs(b.y-(y+.13)-.02*np.sin(b.x*4+i*2))); b.mix(k,'#fdf6e0'); b.mix(b.edge(k,.0045,.6),hx('#3d6f68'),.8)
    for x,y,q in ((-.80,-.30,.055),(-.66,-.38,.04),(-.90,-.42,.035),(.86,-.32,.045)):
        b.mix(b.line([(x-q,y-q*.35),(x-q*.45,y-q*.55),(x,y),(x+q*.45,y-q*.55),(x+q,y-q*.35)],.011),INK)
    return b.c
def x8(W):   # Mrak's Rock: the wall it just broke
    b=B(W,11,'#07190c'); r=np.random.RandomState(4); cx,cy=0,-.10; N=13
    A=np.sort((np.arange(N)+.62*(r.rand(N)-.5))/N*2*np.pi); Rr=[.12,.50,.86,1.30,2.0]; G=np.zeros((len(Rr),N,2))
    for i,q in enumerate(Rr):
        for j in range(N): t=A[j]+.10*(r.rand()-.5); e=q*(1+.20*(r.rand()-.5)); G[i,j]=(cx+e*np.cos(t),cy+e*np.sin(t))
    pal=['#9be53a','#7fd42c','#66bd24','#b6f25a','#55a91f','#8adc34']
    L=np.array([-.55,-.83])
    for i in range(len(Rr)-1):
        for j in range(N):
            q=[G[i,j],G[i,(j+1)%N],G[i+1,(j+1)%N],G[i+1,j]]; T=[q] if r.rand()<.45 else ([[q[0],q[1],q[2]],[q[0],q[2],q[3]]] if r.rand()<.5 else [[q[0],q[1],q[3]],[q[1],q[2],q[3]]])
            for P in T:
                P=np.array(P); c=P.mean(0); u=(c-[cx,cy]); u/=np.hypot(*u)+1e-6; ang=r.randn()*.05; R2=np.array([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]]); g=.020+.013*i; sz=np.sqrt(np.ptp(P[:,0])*np.ptp(P[:,1])); k=1-g*1.6/max(sz,.08); P=(P-c)@R2.T*max(k,.5)+c+u*.02
                m=b.poly(P); th=np.array([.018,.036])*(1+.3*i); b.mix(np.maximum(b.poly(P+th),b.poly(P+th*.5)),'#143f14'); k_=r.randint(6); co=hx(pal[k_])*(1.06-.09*i); b.mix(m,co)
                e=np.roll(P,-1,0)-P; nrm=np.c_[e[:,1],-e[:,0]]; s0=np.sign(np.sum(nrm*(P-c),1)); nrm=nrm*s0[:,None]/(np.hypot(*e.T)[:,None]+1e-6)
                for p,e_,nn in zip(P,e,nrm):
                    if nn@L>.35: ins=p*.0+(-nn*.020); b.mix(b.poly([p,p+e_,p+e_*.94+ins,p+e_*.06+ins])*m,'#e3ff9a')
                for z in range(r.randint(1,4)):      # chipped hollows and a crack or two
                    w_=r.dirichlet(np.ones(len(P))); p0=w_@P; t=r.rand()*6.28; Lk=.05+.10*r.rand(); L_=[p0]
                    for zz in range(3): t+=r.randn()*.6; L_.append(L_[-1]+Lk*.5*np.array([np.cos(t),np.sin(t)]))
                    b.mix(b.line(np.array(L_)+[.006,.008],.010)*m,'#e3ff9a',.8); b.mix(b.line(L_,.009)*m,'#123c12')
                lo=np.clip(((b.x-c[0])*.55+(b.y-c[1])*.83)/(.5*max(sz,.1))+.10*b.n(.05),-1,1.5); b.mix(m*st(lo,.30,.36),co*.74)
                b.mix(b.edge(m,.0065,.4),INK)
    b.fr('#04140a',.9,1.5,.4); return b.c
def xz6(W):   # Tali's Ice: northern lights over a frozen range
    b=B(W,13,'#130f3d'); b.mix(b.soft(b.y+.35+.05*b.n(.2,.8)),'#1d1857'); b.mix(b.soft(b.y-.02+.05*b.n(.2,.8)),'#2c2374')
    r=np.random.RandomState(6)
    for k in range(80):
        x,y=r.rand()*2.6-1.3,r.rand()*1.7-1.25; q=.007+.018*r.rand()**4; b.mix(b.soft(q*.5-np.sqrt(np.abs(b.x-x)*np.abs(b.y-y))*1.6-np.hypot(b.x-x,b.y-y)*.25),'#f3efff')
    sx=cv2.resize(cv2.GaussianBlur(r.randn(1,W).astype(np.float32),(0,0),sigmaX=.012*b.h,sigmaY=.1),(W,W),interpolation=cv2.INTER_NEAREST); sx/=sx.std()
    for y0,am,fq,ph,ht,cs in ((-.42,.13,3.1,.4,.62,('#4b2aa8','#8a3fd0','#d06be0')),(-.08,.12,3.6,2.3,.66,('#0f6a6e','#1fae7c','#7af09a')),):
        yb=y0+am*np.sin(b.x*fq+ph)+.04*np.sin(b.x*fq*2.7+ph*3); t=(yb-b.y)/ht   # 0 at the hem, 1 at the top
        wn=.16*sx*np.clip(t+.15,0,1)
        for lim,co in zip((1.0,.62,.30),cs): b.mix(b.soft((lim+wn-t)*ht)*b.soft(t*ht),co)
        rib=np.abs(((b.x+.05*np.sin(b.y*3))/.05+.8*np.sin(b.x*7))%1-.5); b.mix((1-st(rib-.12*np.clip(1-t,0,1),-.04,.04))*(t>0)*(t<.95),INK,.38)
        b.mix(1-st(np.abs(yb-b.y),.005,.010),'#eafff0'); b.mix((1-st(np.abs(yb+.016-b.y),.005,.010)),INK,.9)
    for i,(y,co,sh,pk) in enumerate(((.36,'#6f7fd6','#4a56a8',[(-.95,.5,.34),(-.5,.28,.26),(.55,.32,.28),(.96,.52,.34)]),(.56,'#c9d6ff','#7f90d8',[(-1.05,.32,.3),(-.7,.24,.22),(.78,.30,.26),(1.12,.24,.3)]))):
        m=b.poly(ridge(b,y,.02,.5,30+i,90,peaks=pk)); b.shape(m,co,.011)
        for p,h_,w_ in pk: d=(b.x-p)+.05*np.sin((b.y)*24)+.02*b.n(.04); b.mix(m*b.soft(d)*b.soft(w_-(b.x-p))*st(b.y-(y-h_),0,.02),sh)
        b.mix(b.edge(m,.011),INK)
    return b.c
def xt1(W):   # the Totem as on the cards: a gold evening behind dark hills
    b=B(W,21,'#5a5a4a'); f=b.y+.05*b.n(.2,.9); d=np.hypot(b.x*.8,b.y-.12)
    for q,co in ((1.25,'#8a7a40'),(1.02,'#b89a34'),(.80,'#e0b82e'),(.58,'#ffd63a'),(.36,'#ffee88')): b.mix(b.soft(q-d+.03*b.n(.12,.4)),co)
    for i,(y,co,sh,pk) in enumerate(((.28,'#a07c58','#7c5a4a',[(-.9,.34,.4),(-.45,.18,.3),(.55,.30,.35),(1.0,.2,.3)]),(.46,'#6e4c48','#4e3238',[(-1.1,.3,.4),(.85,.26,.4),(.35,.1,.3)]),(.64,'#40282e','#2a161e',[(-.7,.12,.4),(1.1,.16,.4)]))):
        m=b.poly(ridge(b,y,.03,.5,40+i,peaks=pk)); b.shape(m,co,.010); b.hatch(m*st(b.y-y,-.4,.1)*.7,75,hx(sh),.034,.42,1,1)
    b.fr('#1c140c',.85,1.3,.55); return b.c
def xz8(W):   # a blizzard blowing round it
    b=B(W,22,'#2c0a26'); X,Y=b.x,b.y; f=Y+.22*np.sin(X*2.3+.6)+.06*np.sin(X*6+2)+.03*b.n(.2,.6)
    for k in range(9): y=-1.2+k*.30; b.mix(b.soft(.075*(1+.6*np.sin(X*3+k*1.7))-np.abs(f-y)),('#4a1034','#741a40','#4a1034','#a52c4c')[k%4])
    for k in range(16): y=-1.3+k*.17; w=np.clip(np.sin(X*(1.6+.23*(k%4))+k*2.1),0,1)*.011; b.mix(1-st(np.abs(f-y-.03*np.sin(X*4+k)),w,w+.004)*1.0 if False else b.soft(w-np.abs(f-y-.03*np.sin(X*4+k))),'#ffe0e4')
    r=np.random.RandomState(9)
    for k in range(75): x,y=r.rand(2)*2.4-1.2; q=.008+.022*r.rand()**2.4; b.mix(b.soft(q-np.hypot((b.x-x)*.8,(b.y-y)*1.1)),'#ffffff')
    b.fr('#14040f',.8,1.3,.6); return b.c
def xt3(W):   # deep space, ruled like a star chart
    b=B(W,23,'#0a0628'); b.mix(st(b.n(.35),.1,1.6),'#2a1060',.9); b.mix(st(b.n(.25),.7,1.9),'#6a1870',.7); b.mix(st(b.n(.28),.9,2),'#0e4a80',.7); r=np.random.RandomState(9); d_=np.hypot(b.x,b.y+.02)+.03*b.n(.12)
    for q,co in ((1.10,'#2a1470'),(.98,'#5a1fa8'),(.88,'#b42cb0'),(.78,'#ff5a9a'),(.68,'#ffc24a')): b.mix(b.soft(q-d_),co)
    for q in (1.3,1.02,1.18) if 0 else (.86,1.02,1.18): b.mix(b.ring(0,0,q,.006),'#ffd86a',.7)
    for k in range(48): t=np.radians(k*7.5); q=1.05 if k%2 else 1.10; b.mix(b.line([(1.02*np.cos(t),1.02*np.sin(t)),(q*np.cos(t),q*np.sin(t))],.006),'#ffd86a',.7)
    for k in range(120):
        x,y=r.rand(2)*2.5-1.25; q=.010+.03*r.rand()**4; b.mix(b.soft(q*.5-np.sqrt(np.abs(b.x-x)*np.abs(b.y-y))*1.6-np.hypot(b.x-x,b.y-y)*.25),'#fff8dc')
    return b.c
xz9=xt4=xt7=xt8=xt1
def bolt(b,p,q,seed,w=.020,kids=3,amp=.16,co='#ffffff',gl='#8ff4ff',ink=True):
    """forked lightning: a hot core, a glow, a thin inked edge"""
    r=np.random.RandomState(seed); m=np.zeros_like(b.x)
    def go(p,q,w,kids,amp):
        nonlocal m; P=[np.array(p,float),np.array(q,float)]; a=amp*np.hypot(*(P[1]-P[0]))
        for k in range(5):
            N=[P[0]]
            for u,v in zip(P,P[1:]): d=v-u; L=np.hypot(*d)+1e-6; N+=[(u+v)/2+np.array([-d[1],d[0]])/L*r.uniform(-1,1)*a,v]
            P=N; a*=.55
        P=np.array(P); n=len(P); T=np.linspace(1,.12,n)*w; D=np.gradient(P,axis=0); D/=np.hypot(*D.T)[:,None]+1e-6; Q=np.c_[-D[:,1],D[:,0]]*T[:,None]
        for i in range(n-1): m=np.maximum(m,b.poly([P[i]-Q[i],P[i]+Q[i],P[i+1]+Q[i+1],P[i+1]-Q[i+1]]))
        for k in range(kids): i=int(n*r.uniform(.2,.75)); d=(np.array(q)-np.array(p)); t=r.choice((-1,1))*r.uniform(.4,.9); d=np.array([d[0]*np.cos(t)-d[1]*np.sin(t),d[0]*np.sin(t)+d[1]*np.cos(t)])*r.uniform(.25,.45); go(P[i],P[i]+d,w*.55,max(0,kids-2),amp)
    go(p,q,w,kids,amp); s=b.h; g=lambda k:cv2.GaussianBlur(m,(0,0),k*s)
    b.mix(np.clip(g(.05)*1.6,0,.75),gl); b.mix(np.clip(g(.016)*1.3,0,.9),gl)
    if ink: b.mix(np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((max(3,int(.014*s)),)*2)),(0,0),1),0,1),INK,.0)
    b.mix(m,co)
def storm(W,C,cl,c,seed,bolts):
    """a thunderhead torn open behind the head. C: rings of light from the gap outward, cl: cloud shade / body / lit rim"""
    b=B(W,seed,C[-1]); d=np.hypot((b.x-c[0])*.9,b.y-c[1])+.05*b.n(.16,.3)
    for q,co in zip((1.10,.86,.64,.44,.26),C[::-1][1:]): b.mix(b.soft(q-d),co)
    r=np.random.RandomState(seed)
    def cloud(x,y,sz,k):
        m=np.zeros_like(b.x); L=[(x+(r.rand()-.5)*sz*2.2,y+(r.rand()-.5)*sz*.6,sz*(.32+.34*r.rand())) for _ in range(k)]; li=np.zeros_like(b.x)
        for a,e,q in L: h=q-np.hypot(b.x-a,b.y-e)+.006*b.n(.03); m=np.maximum(m,b.soft(h))
        v=np.array([c[0]-x,c[1]-y]); v=v/(np.hypot(*v)+1e-6); b.shape(m,cl[0],.012)
        for a,e,q in L: h=q-np.hypot(b.x-a,b.y-e); f=(b.x-a)*v[0]+(b.y-e)*v[1]; b.mix(m*b.soft(h)*b.soft(f-q*.12),cl[1],.9); b.mix(m*b.soft(h)*b.soft(f-q*.62),cl[2],.95)
        b.hatch(m*st(-((b.x-x)*v[0]+(b.y-y)*v[1]),-.05,.35)*.8,60,INK,.030,.36,.8,1); b.mix(b.edge(m,.010),INK)
    for x,y,sz,k in ((-.85,-.95,.42,8),(.88,-.92,.42,8),(-1.02,-.30,.34,7),(1.04,-.22,.34,7),(-.98,.42,.40,8),(1.0,.50,.40,8),(-.55,.95,.45,8),(.55,.98,.45,8)): cloud(x,y,sz,k)
    for p,q,sd,w in bolts: bolt(b,p,q,sd,w)
    return b.c
GOLD=('#fff6b8','#ffe04a','#f7b21e','#b8761a','#5e3a1e','#2c1c1c'); GC=('#2a1a22','#4e3230','#c88a34')
CORAL=('#fff0c0','#ffc05a','#ff7a3a','#d63c44','#7c1e4a','#360e36'); CC=('#2c0e34','#5a1c4c','#f0604a')
BA=[((.10,-1.15),(.66,.10),4,.030),((-.30,-1.15),(-.80,-.40),9,.018)]; BB=[((.62,-1.1),(.84,.75),14,.022),((-.70,-1.1),(-.84,.7),5,.020)]
def gale(b,seed,cols,n=26,ang=-.30,w=(.006,.020),amp=.10):
    """wind made visible: long tapering strokes that all bend the same way"""
    r=np.random.RandomState(seed)
    for k in range(n):
        x0=r.uniform(-1.4,.9); y0=r.uniform(-1.25,1.25); L=r.uniform(.5,1.5); t=(b.x-x0)/L; y=y0+ang*(b.x-x0)+amp*np.sin(b.x*2.6+y0*2.2)+.02*np.sin(b.x*9+k); wd=r.uniform(*w)*np.clip(np.sin(np.pi*np.clip(t,0,1)),0,1)**.8; b.mix(b.soft(wd-np.abs(b.y-y))*(t>0)*(t<1),cols[k%len(cols)])
def flakes(b,seed,n,co,size=(.008,.030),keep=None):
    """snow driven on the wind: each flake a short smear"""
    r=np.random.RandomState(seed)
    for k in range(n):
        x,y=r.uniform(-1.1,1.1,2)
        if keep and np.hypot((x-keep[0])/keep[2],(y-keep[1])/keep[3])<1: continue
        q=size[0]+(size[1]-size[0])*r.rand()**2.2; dx,dy=b.x-x,b.y-y; u=dx*.95-dy*.30; v=dx*.30+dy*.95; b.mix(b.soft(q-np.hypot(u*.55,v)),co)
def whiteout(W):   # inside the blizzard: everything pale but the totem
    b=B(W,31,'#dcecf6'); f=b.y+.30*b.x+.10*np.sin(b.x*2.6)+.05*b.n(.18,.5)
    for lo,hi,co in ((-1.3,-.62,'#9cc4e0'),(-.62,-.30,'#bcd9ec'),(.18,.46,'#c4deee'),(.46,.82,'#9fc6e2'),(.82,2,'#76a6d0')): b.mix(b.soft(f-lo)*b.soft(hi-f),co)
    for i,(y,co,sh,pk) in enumerate(((.50,'#a9cbe4','#8ab2d4',[(-.95,.5,.4),(.95,.55,.42),(.45,.2,.3)]),(.80,'#7fa9d0','#5f8abb',[(-.8,.3,.4),(.8,.28,.4)]))): m=b.poly(ridge(b,y,.03,.5,60+i,peaks=pk)); b.mix(m,co); b.hatch(m*st(b.y-y,-.5,.1)*.7,70,hx(sh),.034,.42,1,1)
    gale(b,5,('#ffffff','#ffffff','#86b4d8'),34); gale(b,8,('#ffffff',),9,w=(.022,.045)); flakes(b,3,70,'#ffffff'); b.fr('#28508c',.80,1.25,.55); return b.c
def snowdusk(W):   # the last red light with the snow driving across it
    b=B(W,32,'#4a1444'); f=b.y+.30*b.x+.08*np.sin(b.x*2.6)+.05*b.n(.2,.6); d=np.hypot((b.x-.10)*.8,b.y+.10)+.04*b.n(.14,.5)
    for q,co in ((1.08,'#8a2050'),(.86,'#cf3a50'),(.64,'#f4693e'),(.42,'#ffa552'),(.24,'#ffd890')): b.mix(b.soft(q-d),co)
    for i,(y,co,sh,pk) in enumerate(((.52,'#8a2c5c','#651c4c',[(-.95,.45,.4),(.95,.5,.42),(.45,.2,.3)]),(.80,'#4c1746','#320e34',[(-.8,.3,.4),(.8,.28,.4)]))): m=b.poly(ridge(b,y,.03,.5,60+i,peaks=pk)); b.shape(m,co,.009); b.hatch(m*st(b.y-y,-.5,.1)*.7,70,hx(sh),.034,.42,1,1)
    gale(b,5,('#fff2ea','#ffd8c8','#ffffff'),30); flakes(b,3,80,'#ffffff'); b.fr('#1c0620',.80,1.3,.55); return b.c
def parted(b,seed,cols,c=(0,.10),R=.80,n=34,w=(.005,.022),tilt=-.16):
    """the wind splits round something it cannot cross (flow past a cylinder)"""
    r=np.random.RandomState(seed); X=(b.x-c[0])*np.cos(tilt)+(b.y-c[1])*np.sin(tilt); Y=-(b.x-c[0])*np.sin(tilt)+(b.y-c[1])*np.cos(tilt); q=X*X+Y*Y+1e-4; psi=Y*(1-R*R/q); gy,gx=np.gradient(psi); G=np.hypot(gx,gy)*b.h+1e-3; out=(q>(R*1.02)**2)
    for k in range(n):
        p=r.uniform(-1.3,1.3); x0=r.uniform(-1.7,.7); L=r.uniform(.7,2.0); t=(X-x0)/L; wd=r.uniform(*w)*np.clip(np.sin(np.pi*np.clip(t,0,1)),0,1)**.7; b.mix(b.soft(wd-np.abs(psi-p-.012*np.sin(X*7+k))/G)*(t>0)*(t<1)*out,cols[k%len(cols)])
def lee(W,C,glow,wind,snow,seed=31,R=.70):
    b=B(W,seed,C[0]); d=np.hypot(b.x,b.y-.10)+.015*b.n(.12,.4); f=b.y-.16*b.x+.07*np.sin(b.x*2.6)+.05*b.n(.18,.5)
    for lo,hi,co in ((-1.3,-.66,C[1]),(-.66,-.34,C[2]),(.10,.40,C[2]),(.40,.76,C[1]),(.76,2,C[3])): b.mix(b.soft(f-lo)*b.soft(hi-f),co)
    parted(b,5,wind,R=R,n=60,w=(.006,.026)); parted(b,8,wind[:1],R=R,n=16,w=(.022,.05))
    for q,co in zip((R+.025,R-.015,R-.18,R-.34),glow): b.mix(b.soft(q-d),co)
    r=np.random.RandomState(4)
    for k in range(120):
        x,y=r.uniform(-1.1,1.1,2)
        if np.hypot(x,y-.12)<R+.06: continue
        q=.008+.020*r.rand()**2; dx,dy=b.x-x,b.y-y; b.mix(b.soft(q-np.hypot(dx*.55,dy+.16*dx)),snow)
    b.fr(C[4],.85,1.3,.5); return b.c
xt5=xt6=lambda W:lee(W,('#8fbcdc','#6a9cc8','#b2d4ea','#4d7fb4','#123468'),('#ffffff','#fff0c4','#ffe09a','#fff4d0'),('#ffffff','#e6f4ff','#3f74ac'),'#ffffff')
xzp=xzq=lambda W:lee(W,('#1c2a6c','#141e54','#2c3f92','#0e1540','#050820'),('#ffd9a0','#f58a3c','#ffb24e','#ffe2a0'),('#c8dcff','#7f9ce6','#ffffff'),'#ffffff')
def over(rgb,s):   # drifts drawn by hand in front, curling round the dry ground
    if s=='xt9': return heaps(rgb)
    if s not in('xt5','xt6','xzp','xzq'): return rgb
    b=B(rgb.shape[0],41,'#000000'); b.c=rgb.astype(np.float32); from scipy.interpolate import PchipInterpolator as PI
    def drift(P,seed,cols):
        X,Y=zip(*P); xs=np.linspace(X[0],X[-1],160); top=PI(X,Y)(xs); r=np.random.RandomState(seed); m=b.poly(np.r_[np.c_[xs,top],[[X[-1],1.6],[X[0],1.6]]]); b.shape(m,cols[1],.014)
        tp=np.interp(b.x,xs,top); dep=b.y-tp; b.mix(m*b.soft(.085+.05*np.sin(b.x*9+seed)+.02*b.n(.06,.3)-dep),cols[0])
        for k in range(3): c=.17+.12*k; w=.030+.014*k; b.mix(m*b.soft(w*np.clip(np.sin(b.x*5+k*2.2+seed),0,1)-np.abs(dep-c-.03*np.sin(b.x*6+k))),cols[2])
        for k in range(11):   # comb marks of the wind
            x0=r.uniform(X[0],X[-1]-.2); L=r.uniform(.12,.34); c=r.uniform(.05,.42); t=(b.x-x0)/L; b.mix(m*b.soft(.0065*np.sin(np.pi*np.clip(t,0,1))-np.abs(dep-c-.02*np.sin(b.x*8+k)))*(t>0)*(t<1),INK if k%3 else '#ffffff',.9)
        b.mix(b.edge(m,.008,.5),INK)
    C=('#ffffff','#cfe4f4','#8db7da') if s[:2]=='xt' else ('#f4f8ff','#b4c8f0','#6c86cc')
    drift([(-1.4,.30),(-1.0,.36),(-.78,.37),(-.58,.45),(-.42,.62),(-.28,.76),(-.08,.86),(.3,.93),(.8,1.0)],3,C); drift([(-.10,1.05),(.06,.94),(.24,.87),(.42,.78),(.54,.60),(.68,.43),(.86,.38),(1.1,.34),(1.4,.30)],8,C); return b.c
def xt9(W):   # night, and the blizzard going round
    b=B(W,33,'#1a2266'); f=b.y-.16*b.x+.09*np.sin(b.x*2.6)+.05*b.n(.18,.5); d=np.hypot(b.x,b.y-.05)+.02*b.n(.12,.4)
    for lo,hi,co in ((-1.3,-.70,'#10164a'),(-.70,-.38,'#2a3a92'),(.05,.36,'#2a3a92'),(.36,.72,'#10164a'),(.72,2,'#0c103a')): b.mix(b.soft(f-lo)*b.soft(hi-f),co)
    b.dots(st(d,.74,1.25)*.40,'#080b30',.034)
    parted(b,5,('#c8dcff','#6f8ce0','#ffffff'),R=.70,n=60,w=(.006,.026)); parted(b,8,('#ffffff',),R=.70,n=20,w=(.022,.055))
    for q,co in ((.735,'#ffd9a0'),(.695,'#f0762e'),(.54,'#ff9a3c'),(.38,'#ffbe5a')): b.mix(b.soft(q-d),co)
    b.dots(st(d,.30,.80)*(1-st(d,.69,.70))*.42,'#c84e1e',.036)
    b.fr('#050820',.9,1.35,.5); return b.c
def heaps(rgb):
    b=B(rgb.shape[0],41,'#000000'); b.c=rgb.astype(np.float32); from scipy.interpolate import PchipInterpolator as PI; C=('#ffffff','#c4d6f6','#7f9ade'); r=np.random.RandomState(7)
    # snow in the air, some near, some far
    for k in range(150):
        x,y=r.uniform(-1.1,1.1,2); q=.007+.021*r.rand()**2.4
        if np.hypot(x/.36,(y+.10)/.66)<1 or (abs(x)<.72 and -.32<y<.40 and q>.013): continue
        u=(b.x-x)*.96-(b.y-y)*.27; v=(b.x-x)*.27+(b.y-y)*.96; m=q-np.hypot(u*.62,v)
        if q>.016: b.mix(b.soft(m+.007),INK)
        b.mix(b.soft(m),'#ffffff')
    def drift(P,seed,back=0):
        X,Y=zip(*P); xs=np.linspace(X[0],X[-1],200); top=PI(X,Y)(xs)+.012*np.sin(xs*17+seed); m=b.poly(np.r_[np.c_[xs,top],[[X[-1],1.6],[X[0],1.6]]]); b.shape(m,C[1] if not back else C[2],.014); dep=b.y-np.interp(b.x,xs,top)
        b.mix(m*b.soft(.10+.055*np.sin(b.x*8+seed)+.02*b.n(.05,.25)-dep),C[0] if not back else C[1]); b.mix(m*b.soft(dep-.26-.05*np.sin(b.x*7+seed*2)),C[2] if not back else '#5a76c4',.8)
        for k in range(16): x0=r.uniform(X[0],X[-1]-.15); L=r.uniform(.10,.36); c=r.uniform(.05,.40); t=(b.x-x0)/L; b.mix(m*b.soft(.0075*np.sin(np.pi*np.clip(t,0,1))-np.abs(dep-c-.022*np.sin(b.x*9+k)))*(t>0)*(t<1),INK,.92)
        b.hatch(m*st(dep,.12,.42)*.62,-24,INK,.030,.30,.75,1); b.mix(b.edge(m,.0095,.6),INK)
    drift([(-1.4,.18),(-1.0,.24),(-.78,.26),(-.55,.42),(-.36,.62),(-.2,.70),(.2,.74)],3,1); drift([(-.2,.76),(.2,.70),(.36,.58),(.54,.38),(.74,.24),(1.0,.22),(1.4,.16)],5,1)
    drift([(-1.4,.40),(-1.0,.44),(-.74,.48),(-.50,.60),(-.26,.70),(-.02,.67),(.24,.71),(.46,.60),(.70,.46),(.95,.42),(1.4,.38)],8); return b.c
if __name__=='__main__':
    for s in sys.argv[1:] or 'mside twhole msign xdeath xsmoke xr x8 xz6'.split():
        d=np.load(f'cut-{s}.npz'); f=d['b'].astype(np.float32)/65535; a=(d['a'].astype(np.float32)/65535)[...,None]
        if os.environ.get('HALF'): f=cv2.resize(f,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); a=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[...,None]
        g=globals()[s](a.shape[0]); W=a.shape[0]; n_,L_,S_,_c=cv2.connectedComponentsWithStats((a[...,0]<.5).astype(np.uint8)); pin=(S_[L_,4]<1500*(W/1500)**2)&(L_>0); g=np.where(pin[...,None],INK,g); e=cv2.distanceTransform((a[...,0]<.5).astype(np.uint8),cv2.DIST_L2,5)*1500/W; k=((1-st(e,4.6,6.2))*~pin)[...,None]; g=g*(1-k)+k; o=np.clip(over(f+g*(1-a),s),0,1); Image.fromarray((o*255+.5).astype(np.uint8)).save(f'full-new-{s}.png')
