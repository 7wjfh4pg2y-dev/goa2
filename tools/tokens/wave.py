"""Magma 3: Ignatia's own element drawn as Hokusai's: a great wave of lava with a volcano small behind it"""
import sys,numpy as np,cv2; from PIL import Image; from backs import *
W=int(sys.argv[1]) if len(sys.argv)>1 else 1000; b=B(W,6,'#0f6f7c'); r=np.random.RandomState(12); S=W/1000
Z=.80; b.x=b.x/Z-.03; b.y=b.y/Z-.02; b.h*=Z; b.px/=Z
for k_ in('poly','line'):   # the same little shift for everything drawn from points
    setattr(b,k_,(lambda f:lambda P,*a,**q:f(np.asarray(P,float)+[.03,.02],*a,**q))(getattr(b,k_)))
def spl(P,n=40):
    P=np.asarray(P,float); P=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; o=[]
    for i in range(1,len(P)-2):
        a,b_,c,e=P[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-e)*t*t+(3*b_-a-3*c+e)*t**3))
    return np.array(o+[P[-2]])
def even(Q,n): d=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,Q[:,0]),np.interp(t,d,Q[:,1])]
def sw(P,w,n=30):   # a brush line that swells: polygon
    Q=spl(P,n); g=np.gradient(Q,axis=0); g/=np.maximum(np.hypot(*g.T),1e-6)[:,None]; m=np.c_[-g[:,1],g[:,0]]; t=np.linspace(0,1,len(Q)); ww=np.interp(t,np.linspace(0,1,len(w)),w); return np.r_[Q+m*ww[:,None],(Q-m*ww[:,None])[::-1]]
# ---- sky: teal dusk in flat woodblock bands
f=b.y+.03*b.n(.10,.6)
for y0,co in ((-.62,'#1c8e94'),(-.34,'#46b3a8'),(-.08,'#8ad4b8'),(.16,'#d4efc4')): b.mix(b.soft(f-y0),co)
for k in range(150): y=-1.32+k*.0135; b.mix((1-st(np.abs(b.y-y-.006*np.sin(b.x*5+k))-.0022*np.clip(1.6-(y+1.3),.2,1.6)*(1+.6*np.sin(b.x*3+k*1.7)),-.001,.001)),'#0a4a5c',.55)
def cloud(x0,x1,y,h,co):
    n=7; P=[(x0,y)]+[(x0+(x1-x0)*(i+.5)/n,y-h*(.5+.5*np.sin(i*2.1+x0*5))) for i in range(n)]+[(x1,y)]; m=b.poly(np.r_[spl(P,16),[[x1,y+h*.3],[x0,y+h*.3]]]); b.shape(m,co,.007); b.hatch(m*.5,0,gap=.022,o=.5,only=1)
cloud(.30,1.35,-.56,.16,'#e8f6dc'); cloud(-.1,.72,-.86,.12,'#bfe6d0')
# the little volcano
v=b.poly(np.r_[spl([(.12,.52),(.36,.34),(.52,.10),(.56,.06)],20),spl([(.70,.06),(.75,.12),(.92,.34),(1.25,.54)],20)]); b.shape(v,'#3a2450',.010); b.mix(v*(b.x>.66+.12*np.sin(b.y*30)*.3),'#20123a'); b.hatch(v*st(b.x,.55,.9)*.7,62,gap=.020,only=1)
cap=b.poly([(.52,.10),(.56,.06),(.70,.06),(.75,.12),(.72,.20),(.69,.15),(.66,.27),(.62,.16),(.59,.22),(.56,.15)]); b.shape(cap,'#ff8a1e',.006); b.mix(b.poly([(.58,.075),(.68,.075),(.655,.17),(.635,.12),(.61,.15)]),'#fff0a0')
for i,(x,y,q) in enumerate(((.64,.0,.055),(.69,-.07,.07),(.78,-.13,.085),(.90,-.17,.10),(1.03,-.20,.11))): m=b.soft(q-np.hypot(b.x-x,b.y-y)-.008*b.n(.03)); b.shape(m,'#5c4a72',.007); b.mix(b.soft(q*.55-np.hypot(b.x-x+q*.28,b.y-y+q*.28)),'#9a86aa')
# ---- the wave: strands running from the trough up the face and over
O=even(spl([(-1.6,.55),(-1.22,.02),(-.84,-.46),(-.32,-.82),(.20,-.88),(.55,-.66),(.72,-.27)]),160); I=even(spl([(1.5,1.02),(.86,.92),(.30,.72),(-.08,.36),(-.17,-.04),(.02,-.36),(.34,-.46),(.60,-.38),(.72,-.27)]),160)
t=np.linspace(0,1,160)[:,None]; at=lambda s:I*(1-s)+O*s
hm=np.zeros_like(b.x)
# ---- claws along the lip
def claw(p,a,L,w,cl,depth=0,cu=1):
    """a finger of lava that hooks at the end and throws smaller ones"""
    d=lambda q:np.array([np.cos(q),np.sin(q)]); N=26; Q=[p]; q=a
    for i in range(N): Q.append(Q[-1]+d(q)*L/N); q+=cu*(.030+.115*(i/N)**1.6)
    Q=np.array(Q); g=np.gradient(Q,axis=0); g/=np.hypot(*g.T)[:,None]; m_=np.c_[-g[:,1],g[:,0]]*cu; u=np.linspace(0,1,N+1)[:,None]; ww=w*(1-u**1.5)**.9*(.55+.45*np.minimum(1,u/.22))
    if depth:
        for i,k_ in ((7,.50),(13,.44),(18,.34)): claw(Q[i]+m_[i]*w*.35,np.arctan2(g[i,1],g[i,0])+cu*.75,L*k_,w*.52,cl,depth-1,cu)
    m=b.poly(np.r_[Q+m_*ww,(Q-m_*ww)[::-1]]); b.mix(b.line(np.r_[Q+m_*ww,(Q-m_*ww)[::-1]],.013,True),INK); b.mix(m,cl[0]); b.mix(b.poly(np.r_[Q+m_*ww*.35,(Q-m_*ww*.95)[::-1]]),cl[1]); b.mix(b.poly(np.r_[Q-m_*ww*.30,(Q-m_*ww*.85)[::-1]][:]),cl[2])
CL=('#f2500e','#ffb020','#fff3a8'); CB=('#c42412','#ff7a14','#ffd45a'); CR=[]
for i in np.linspace(58,156,15).astype(int): CR.append((O[i],np.arctan2(*(O[min(i+2,159)]-O[i-2])[::-1])))
for k,(p,a) in enumerate(CR): claw(p-np.array([np.cos(a-.55),np.sin(a-.55)])*.05,a-.55+r.normal()*.10,.28+.13*(k/14)+.05*r.rand(),.030+.008*k/14,CB,1)
for k,(s,an,L) in enumerate(((.02,2.35,.26),(.98,.35,.40),(.20,1.95,.30),(.80,.70,.44),(.38,1.55,.36),(.60,1.10,.44))): claw(at(s)[150],an,L*1.12,.050,CL,1)
for k,i in enumerate(np.linspace(100,150,7).astype(int)): claw(I[i]-[.04,0],np.arctan2(*(I[i]-I[i-3])[::-1])+1.0+.1*r.normal(),.19+.06*r.rand(),.024,CL,1)
full=b.poly(np.r_[at(0),at(1)[::-1],[[-1.6,1.6],[1.5,1.6]]]); b.shape(full,'#7a0f18',.02)
COL=['#fffbe0','#ffe27a','#ffc028','#ff9414','#fb6a10','#e8420e','#c42412','#93131a','#6e0e20','#4a0c26','#2c0a20']
n=30; ed=np.r_[0,np.sort(np.cumsum(r.uniform(.5,1.5,n)))]; ed/=ed[-1]
for k in range(n):
    s0,s1=ed[k],ed[k+1]; wob=lambda s,ph:s+.012*np.sin(t*9+ph)*np.sin(np.pi*s); A,B_=at(wob(s0,k)),at(wob(s1,k+1)); m=b.poly(np.r_[A,B_[::-1]]); c=hx(COL[min(10,int(((s0+s1)/2)**.85*11))]); c=np.clip(c*(1+r.normal()*.10*(k%2*2-1)),0,1); b.mix(m,c)
    for q in range(3): a0=r.uniform(0,.75); a1=a0+r.uniform(.12,.4); T=(t[:,0]>a0)&(t[:,0]<a1); L=at(s0+(s1-s0)*r.uniform(.2,.8))[T]; 
        # lights and darks travelling with the flow
    w_=b.line(A,.0065 if k%3 else .012); b.mix(w_,INK,.95 if k else 0)
for k in range(70):
    s=r.rand()**.8; a0=r.uniform(0,.8); T=(t[:,0]>a0)&(t[:,0]<a0+r.uniform(.08,.28)); L=at(s)[T]
    if len(L)<6: continue
    P=sw(L[::max(1,len(L)//6)],[0,.006+.008*r.rand(),0],8); b.mix(b.poly(P),('#fff4b0' if s<.45 else '#ff9a2a') if k%2 else INK,.95)
# crust breaking up on its back
SEEN=[]
for k in range(150):
    s=r.uniform(.66,.95); i=r.randint(4,138); p=at(s)[i]
    if len(SEEN)>32 or any(np.hypot(*(p-q))<.125 for q in SEEN): continue
    SEEN.append(p); g=at(s)[i+3]-at(s)[i]; g/=np.hypot(*g); nn=np.array([-g[1],g[0]]); a,c_=r.uniform(.035,.085),r.uniform(.018,.034); P=[p+g*a*np.cos(q)*r.uniform(.8,1.1)+nn*c_*np.sin(q)*r.uniform(.75,1.1) for q in np.linspace(0,6.28,8)[:-1]]
    m=b.poly(P)*full; b.mix(b.line(P,.016,True)*full,'#ff6a10'); b.shape(m,'#2a1430',.006); b.mix(b.poly(np.array(P)*.0+np.array([p+(q-p)*.55-nn*c_*.25*np.sign(nn[1]) for q in P]))*full,'#6a4660')
# spray
for k in range(46):
    x,y=(r.uniform(.15,1.05),r.uniform(-.62,.42)) if k%3 else (r.uniform(-.9,.6),r.uniform(-1.05,-.75)); q=.008+.026*r.rand()**2
    if k%3==0 and np.min(np.hypot(*(O-[x,y]).T))<.05: continue
    m=b.soft(q-np.hypot(b.x-x,b.y-y)); b.mix(b.soft(q+.009-np.hypot(b.x-x,b.y-y)),INK); b.mix(m,'#ff8414'); b.mix(b.soft(q*.55-np.hypot(b.x-x+q*.25,b.y-y+q*.25)),'#fff0a0')
# ---- the swell in front: black crust, fire in the seams
def swell(P,cs,seed):
    rr=np.random.RandomState(seed); T_=spl(P,40); m=b.poly(np.r_[T_,[[1.6,1.6],[-1.6,1.6]]]); b.shape(m,cs[0],.018); X=T_[:,0]
    for j in range(9):
        off=.030+.052*j; L=T_+np.c_[np.zeros(len(T_)),off+.016*np.sin(X*7+j*1.3+seed)]; b.mix(b.line(L,.010+.012*rr.rand())*m,cs[1+j%3],1); b.mix(b.line(L+[0,.013],.006)*m,INK)
    for k in range(16):
        i=rr.randint(6,len(T_)-6); p=T_[i]+[0,rr.uniform(.05,.42)]; a,c_=rr.uniform(.05,.12),rr.uniform(.018,.04); P_=[p+np.array([a*np.cos(q)*rr.uniform(.8,1.1),c_*np.sin(q)*rr.uniform(.75,1.1)]) for q in np.linspace(0,6.28,9)[:-1]]; b.mix(b.line(P_,.020,True)*m,'#ffd24a'); b.shape(b.poly(P_)*m,'#26122e',.008); b.mix(b.poly([p+(q-p)*[.7,.5]-[0,c_*.3] for q in P_])*m,'#6e4a64')
    b.mix(b.line(T_,.022),INK); b.mix(b.line(T_+[0,.020],.012),'#ffe88a')
swell([(-1.5,.52),(-1.05,.50),(-.62,.66),(-.2,.78),(.3,.82),(.75,.74),(1.05,.62),(1.5,.70)],('#d6300e','#ff8a18','#ffc42e','#8e1216'),3)
b.fr('#081c30',1.2,1.7,.5); Image.fromarray((np.clip(b.c,0,1)*255+.5).astype(np.uint8)).save('full-new-mg3.png')
