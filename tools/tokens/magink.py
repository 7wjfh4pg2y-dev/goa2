"""ink and colour for molten rock: black stone lit from below by what runs between it"""
import sys,numpy as np,cv2; from PIL import Image
import ink; from ink import hx,st,P; from backs import B
from scipy import ndimage as nd
SC=sys.argv[1]; d=ink.go(SC,ret=True); al,C,idx,names,lit,z,H,W=[d[k] for k in 'al C idx names lit z H W'.split()]; S=W/1000; INK=hx('#0c0914'); rs=np.random.RandomState(3); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
blur=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),max(s,.3)); M=lambda *q:np.isin(idx,[i for i,m in names.items() if m in q])
def noise(s,sx=None): n=cv2.GaussianBlur(rs.randn(H//2,W//2).astype(np.float32),(0,0),sigmaX=max(.5,(sx or s)/2),sigmaY=max(.5,s/2)); n=cv2.resize(n,(W,H)); return n/n.std()
def edge(a): e=np.zeros((H,W),bool); e[:,1:]|=a[:,1:]!=a[:,:-1]; e[1:]|=a[1:]!=a[:-1]; return e
def hat(ang,gap,w): a=np.radians(ang); q=(xx*-np.sin(a)+yy*np.cos(a))/(gap*S)+.3*noise(24*S); return 1-st(np.abs(q%1-.5)-w,-.05,.05)
on=al>.5; h_=70/176*W; JM=np.zeros((H,W),bool)
def spl(P,n=40):
    P=np.asarray(P,float); P=np.r_[[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]]; o=[]
    for i in range(1,len(P)-2):
        a,b_,c,e=P[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-e)*t*t+(3*b_-a-3*c+e)*t**3))
    return np.array(o+[P[-2]])
def rope(m,P,R):   # a stream of changing thickness
    Q=spl(P); t=np.linspace(0,1,len(Q)); w=np.interp(t,np.linspace(0,1,len(R)),R)
    for (x,y),q in zip(Q,w): cv2.circle(m,(int((x*h_+W/2)*16),int((y*h_+W/2)*16)),int(max(q,.002)*h_*16),255,-1,cv2.LINE_AA,4)
if SC=='mg1':
    m=np.zeros((H,W),np.uint8)
    for P_,R_ in (([(0,.66),(-.06,.22),(.05,-.16),(-.07,-.48),(.06,-.74),(.03,-.97)],[.21,.17,.145,.105,.055,0]),([(-.08,.60),(-.17,.16),(-.10,-.16),(-.22,-.42),(-.15,-.66)],[.14,.105,.085,.052,0]),([(.08,.62),(.18,.26),(.13,.02),(.25,-.22),(.20,-.45)],[.13,.10,.082,.052,0]),
        ([(-.10,.60),(-.25,.32),(-.22,.12),(-.34,-.06),(-.31,-.26)],[.11,.075,.058,.036,0]),([(.10,.62),(.27,.40),(.26,.24),(.36,.08),(.345,-.08)],[.11,.07,.05,.032,0])): rope(m,P_,R_)
    m=nd.binary_fill_holes(blur(m/255.,6*S)>.5); JM=m&((z>np.median(z[H//2-9:H//2+9])*0+7.95)|~on)
    rd=np.random.RandomState(4); m=np.zeros((H,W),np.uint8)
    for x,y,q in ((-.74,-.42,.034),(.66,-.50,.030),(-.58,-.90,.020),(-.34,-.80,.032),(.42,-.72,.030),(.16,-.98,.016),(-.16,-.95,.018),(-.90,-.50,.020),(.88,-.52,.022),(.74,.22,.022),(-.74,.24,.020),(.52,-.86,.017)): rope(m,[(x,y+q),(x*.985,y-q*1.2),(x*.97,y-q*3)],[q,q*.75,0])
    JM|=m>127; idx=np.where(JM,9999,idx); names[9999]='jet'; C=np.where(JM[...,None],np.array([0,0,1],np.float32),C); on=on|JM; al=np.maximum(al,JM)
J=M('jet')&on; LV=M('lava')&on
if SC=='mg1': J=J|LV; LV=LV&False
RK=M('slate','slateb')&on; hot=(J|LV)
tone=blur(np.clip(lit,0,1),1.2*S); G2=SC=='mg2'
if G2: tone=np.where(np.abs(tone-.78)<.10,.70,tone).astype(np.float32); tone=np.where((tone>.80),.92,tone)
col=np.zeros((H,W,3),np.float32)
R4=[hx(c) for c in ('#0c0716','#251632','#513654','#a07c92' if SC!='mg2' else '#a9a0c4')]
for i,l in enumerate((0,.13,.42,.78)): q=st(tone+(0 if G2 else .02)*noise(9*S),l-.025,l+.025)[...,None] if i else np.ones((H,W,1),np.float32); col=np.where(RK[...,None],col*(1-q)+R4[i]*q,col)
# underlight: the way to the nearest fire, felt on every facet
G=blur(hot,16*S)*.6+blur(hot,48*S)*.8+blur(hot,120*S)*.6; gy,gx=np.gradient(blur(G,20*S)); m=np.hypot(gx,gy)+1e-6; face=(C[...,0]*gx/m-C[...,1]*gy/m); near=np.clip(G*1.15,0,1); u=face*near+(.004 if G2 else .015)*noise(9*S)
if G2: u=u*(1-.80*st(tone,.50,.62)*st(C[...,2]+C[...,1]*.5,.75,.95))
for lv,co,o in ((.16,'#7a1420',.9),(.30,'#d83a12',.95),(.46,'#ff8a1e',1),(.62,'#ffd24a',1)): q=(st(u,lv-.012,lv+.012)*RK*o)[...,None]; col=col*(1-q)+hx(co)*q
# lava: hottest where it is deepest, skin on it at the shore
def bands(mask,ws,cs,wob):
    dt=cv2.distanceTransform(mask.astype(np.uint8),cv2.DIST_L2,5)/S+wob; c=np.zeros((H,W,3),np.float32)+hx(cs[0])
    for w,co in zip(ws,cs[1:]): q=st(dt,w-.8,w+.8)[...,None]; c=c*(1-q)+hx(co)*q
    return c,dt
hc=['#a80f12','#ec3a0c','#ff8412','#ffc628','#fff08a','#ffffff']; k=1 if SC=='mg1' else .8
shade=JM&(al>-1)&~(cv2.warpAffine(JM.astype(np.uint8),np.float32([[1,0,-13*S],[0,1,-7*S]]),(W,H))>0)
L0,n0=nd.label(J); a0=np.bincount(L0.ravel()); small=(a0[L0]<9000*S*S)&J
cl,dl=bands(LV,[5*k,12*k,22*k,36*k,58*k],hc,3.5*noise(12*S)+4*noise(30*S)); cj,dj=bands(J,[5,13,25,43,64] if SC=='mg1' else [3,8,15,26,60],hc,1.6*noise(9*S)); cs_,_=bands(small,[2.5,5.5,9.5,13,99],hc,0); cj=np.where(small[...,None],cs_,cj); col=np.where(LV[...,None],cl,col); col=np.where(J[...,None],cj,col)
q=(st(C[...,0]*.6-C[...,1]*.55-C[...,2]*.35,.18,.26)*J)[...,None]; col=col*(1-q)+hx('#e8380c')*q; q=(st(C[...,0]*.75-C[...,1]*.55-C[...,2]*.35,.52,.58)*J)[...,None]; col=col*(1-q)+hx('#9c0e14')*q; q=(st(-C[...,0]*.5+C[...,1]*.62+C[...,2]*.5,.93,.96)*J)[...,None]; col=col*(1-q)+q
pen=np.zeros((H,W),np.float32); q=(shade&~small)[...,None]*.9; col=col*(1-q)+hx('#e2340c')*q
if SC=='mg2':
    bl=np.array([-.5,.55,.67]); q=st(C@bl/np.linalg.norm(bl),.955,.965)*J; col=col*(1-q[...,None])+q[...,None]
fl=np.abs(noise(9*S,16*S)+.4*noise(26*S)); q=((1-st(fl,.05,.10))*hot*(np.where(J,dj,dl)>7)*.85)[...,None]; col=col*(1-q)+hx('#d8300c')*q; fl2=np.abs(noise(13*S)); q=((1-st(fl2,.03,.06))*hot*(np.where(J,dj,dl)>16)*.8)[...,None]; col=col*(1-q)+hx('#fffbe0')*q
# floes of skin on the lava
sk=st(noise(9*S,14*S)+.5*noise(3*S),1.55,1.62)*LV*(dl>6)*(dl<34); q=sk[...,None]; col=col*(1-q)+hx('#5a0c18')*q
# the pen
sid=cv2.medianBlur(np.where(on,idx,0).astype(np.uint16),3).astype(np.int32); sid[LV]=1; sid[J&(SC=='mg1')]=2; od=cv2.distanceTransform((~edge(sid)).astype(np.uint8),cv2.DIST_L2,5)/S; wv=np.clip(1+.45*noise(24*S),.4,1.9); pen=np.maximum(pen,(1-st(od,1.9*wv,1.9*wv+1))*on)
Cb=blur(C,.8*S); dn=np.maximum(np.abs(Cb-np.roll(Cb,int(2*S)+1,0)).max(-1),np.abs(Cb-np.roll(Cb,int(2*S)+1,1)).max(-1))>.30; n_,L_,q_,_=cv2.connectedComponentsWithStats((dn&RK).astype(np.uint8),connectivity=8); ok=np.hypot(q_[:,2],q_[:,3])>26*S; ok[0]=False; pen=np.maximum(pen,st(blur(ok[L_],.8*S),.28,.55)*.95*RK)
ts=blur(tone,3*S)+np.clip(u,0,.5)*1.2; pen=np.maximum(pen,hat(-56,5.8,np.clip(.36-.70*ts,0,.26))*RK*.95); pen=np.maximum(pen,hat(34,5.6,np.clip(.24-1.5*ts,0,.2))*RK*.95)
pen=np.maximum(pen,st(noise(1.9*S),2.1,2.5)*st(noise(24*S),-.2,.7)*RK*.9); pen=np.maximum(pen,st(noise(1.2*S,14*S),2.5,2.9)*RK*.8)
ck=np.abs(noise(15*S)+.3*noise(3.2*S)); gate=st(noise(38*S),-.1,.35); cm=(1-st(ck,.03,.055))*gate*RK
if G2: ck=np.abs(noise(34*S)+.20*noise(7*S)+.05*noise(2.5*S)); gate=st(noise(60*S),-.25,.05); cm=(1-st(ck,.028,.045))*gate*RK; near=near*0
glow=st(near,.30,.60)      # cracks: black far off, lit near the fire
q=(np.clip(blur(cm*glow,3.5*S)*1.6,0,.8)*RK)[...,None]; col=col*(1-q)+hx('#ff5a10')*q; pen=np.maximum(pen,cm*(1-glow)); q=((1-st(ck,.055,.075))*gate*RK*glow)[...,None]; col=col*(1-q)+hx('#ff7a14')*q; q=(cm*glow)[...,None]; col=col*(1-q)+hx('#ffe07a')*q; pen=pen*(1-q[...,0])
if G2: q=(st(ck,.050,.062)*(1-st(ck,.085,.10))*gate*RK*(tone>.3)*.8)[...,None]; col=col*(1-q)+hx('#e6e2f6')*q
q=((od>2.6)*(od<4.6+1.4*noise(5*S))*RK*(tone>.42)*.75)[...,None]; col=col*(1-q)+hx('#ecd4d8')*q
col=col*(1-pen[...,None])+INK*pen[...,None]
# ---- behind
b=B(W,17,'#3a1078')
if SC=='mg1':   # violet night of the Ultimate card, torn open
    R=np.hypot(b.x,b.y*.9+.25); th=np.arctan2(b.x,-(b.y-.9)); b.mix(1-st(R,.1,1.35),'#8a2ad0',.95); b.mix(1-st(R+.05*b.n(.10),.62,.66),'#c040d8',.55); b.mix(1-st(R+.05*b.n(.10),.40,.44),'#ff6ab8',.55)
    r=np.random.RandomState(5); kk=64; ai=(th+np.pi)/(2*np.pi)*kk; ii=np.floor(ai).astype(int)%kk; b.mix((np.abs(ai%1-.5)<(.08+.38*r.rand(kk))[ii]*np.clip((np.hypot(b.x,b.y-.9)-.6)/1.3,0,1))*(r.rand(kk)[ii]<.55)*1.,'#24085a',.62)
    b.hatch(np.clip(R-.55,0,.8),-52,gap=.024,o=.75); b.dots(np.clip(.5-np.abs(R-.62)*1.3,0,.42),'#ffb0ea',.034)
    for k in range(70): x,y=r.uniform(-1.1,1.1),r.uniform(-1.1,.6); q=.006+.018*r.rand()**2; b.mix(b.soft(q+.006-np.hypot(b.x-x,(b.y-y)*.7)),INK); b.mix(b.soft(q-np.hypot(b.x-x,(b.y-y)*.7)),('#ffd23a','#ff7a1a')[k%2])
    b.fr('#12042e',.9,1.35,.65)
bg=b.c
if SC=='mg1':
    sol=on.astype(np.uint8); dd=blur(cv2.distanceTransform(1-sol,cv2.DIST_L2,5)/S,1*S); q=(1-st(dd,10,11.5))[...,None]; bg=bg*(1-q)+hx('#fff4ea')*q; q=(1-st(dd,5,6.2))[...,None]; bg=bg*(1-q)+INK*q
o=bg*(1-al[...,None])+col*al[...,None]
if SC=='mg2': q=st(np.hypot(b.x,b.y),.80,1.3)[...,None]*.62; o=o*(1-q)+o*hx('#5a2a6a')*q
h=np.clip(blur(hot*(np.where(J,dj,dl)>14),22*S),0,1)[...,None]*.28; o=1-(1-o)*(1-h*hx('#ff8a2a'))
Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(P+f'full-new-{SC}.png')
