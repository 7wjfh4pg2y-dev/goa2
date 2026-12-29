"""hand-drawn 2D layers for the token pictures: flames, smoke, cracks. Units: 1000 across, y down."""
import cv2,numpy as np,math,random
def hx(c): c=c.lstrip('#'); return np.array([int(c[i:i+2],16)/255 for i in (0,2,4)],np.float32)
INK='#0c0914'
class P2:
    def __init__(s,W,k=1,ox=0,oy=0,rot=0): s.W=W; s.S=W/1000; s.k=k; s.o=np.array([ox,oy],float); s.rot=rot; a=math.radians(rot); s.R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
    def at(s,q): return (np.array(q,float)@s.R.T)*s.k+s.o
    def new(s): return np.zeros((s.W,s.W),np.float32)
    def poly(s,pts): m=np.zeros((s.W,s.W),np.uint8); cv2.fillPoly(m,[np.round(s.at(pts)*s.S*16).astype(np.int32)],255,cv2.LINE_AA,4); return m.astype(np.float32)/255
    def disc(s,x,y,r,ry=None,rot=0): x,y=s.at((x,y)); ry=(ry or r)*s.k; r=r*s.k; rot=rot+s.rot; m=np.zeros((s.W,s.W),np.uint8); cv2.ellipse(m,(int(x*s.S*16),int(y*s.S*16)),(int(r*s.S*16),int((ry or r)*s.S*16)),rot,0,360,255,-1,cv2.LINE_AA,4); return m.astype(np.float32)/255
    def grow(s,m,r):
        k=max(1,int(abs(r)*s.S))*2+1; e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)); return (cv2.dilate if r>0 else cv2.erode)(m,e)
    def shift(s,m,dx,dy): return cv2.warpAffine(m,np.float32([[1,0,dx*s.S],[0,1,dy*s.S]]),(s.W,s.W))
    def blur(s,m,r): return cv2.GaussianBlur(m,(0,0),r*s.S)
    def melt(s,m,r): b=s.blur(m,r); return np.clip((b-.5)*r*s.S*.9+.5,0,1)
    def on(s,col,m,c,a=1.0): c=hx(c) if isinstance(c,str) else c; q=(m*a)[...,None]; return col*(1-q)+c*q
    def cel(s,col,m,base,dark,light=None,d=(16,18),ow=8,l=(9,10),ink=INK):
        if ow: col=s.on(col,s.grow(m,ow),ink)
        col=s.on(col,m,base); col=s.on(col,m*(1-s.shift(m,-d[0],-d[1])),dark)
        if light: i=s.grow(m,-7); col=s.on(col,i*(1-s.shift(i,l[0],l[1])),light)
        return col
    def stroke(s,pts,w):
        """a pen line: w = widths along it"""
        P=curve(pts,90); m=np.zeros((s.W,s.W),np.uint8)
        for i,(x,y) in enumerate(P): f=i/(len(P)-1)*(len(w)-1); x,y=s.at((x,y)); j=min(int(f),len(w)-2); r=(w[j]+(w[j+1]-w[j])*(f-j))*max(s.k,.9); cv2.circle(m,(int(x*s.S*16),int(y*s.S*16)),max(1,int(r*s.S*16)),255,-1,cv2.LINE_AA,4)
        return m.astype(np.float32)/255
def curve(pts,n=60,closed=False):
    P=[np.array(p,float) for p in pts]; P=[P[-1]]+P+P[:2] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; k=len(P)-3; out=[]
    for i in range(n+(0 if closed else 1)):
        t=i/n*k; j=min(int(t),k-1); f=t-j; a,b,c,d=P[j:j+4]; out.append(tuple(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)))
    return out
def tongue(x,y,ang,L,w,curl,k=1.0,n=26):
    """one lick of flame: a fat root, an S-bend, a whipped tip"""
    a=math.radians(ang); l=[];r=[]; px,py=x,y; L*=.55+.45*k
    for i in range(n+1):
        f=i/n; b=a+curl*(math.sin(f*math.pi*1.25)*.9-.25*f); px+=math.cos(b)*L/n; py+=math.sin(b)*L/n; q=w*k*(1-f)**.85*(1+.35*math.sin(f*math.pi)); l.append((px-math.sin(b)*q,py+math.cos(b)*q)); r.append((px+math.sin(b)*q,py-math.cos(b)*q))
    return l+r[::-1]
def flames(p,col,T,cols,core=None,ow=9,ink='#1a0410'):
    """T = tongues; cols = outside -> inside"""
    ks=[1,.80,.60,.40,.22]
    for i,c in enumerate(cols):
        m=core[i].copy() if core else p.new()
        for t in T: m=np.maximum(m,p.poly(tongue(*t,k=ks[i])))
        m=p.melt(m,5)
        if i==0 and ow: col=p.on(col,p.grow(m,ow),ink)
        col=p.on(col,m,c)
    return col
def smoke(p,col,C,pal=('#dfe9f7','#9db2dc','#ffffff'),ow=8,iw=4.2,curls=(),ink=INK,under=True):
    """billows back to front: (x,y,r). The outline runs round them all; inside, only each puff's upper edge is drawn"""
    if under:
        u=p.new()
        for x,y,r in C: u=np.maximum(u,p.disc(x,y,r))
        col=p.on(col,p.grow(u,ow),ink)
    for i,(x,y,r) in enumerate(C):
        d=p.disc(x,y,r); q=p.new()
        for X,Y,R in C[:i]: q=np.maximum(q,p.disc(X,Y,R))
        ed=np.clip(p.disc(x,y,r+iw)-d,0,1); yy,xx=np.mgrid[0:p.W,0:p.W]; an=np.arctan2(yy/p.S-y,xx/p.S-x); fade=np.clip((np.cos(an+math.radians(100))+.30)*4,0,1)
        col=p.on(col,ed*q*fade,ink); base=hx(pal[0]); col=p.on(col,d,base)
        sh=d*(1-p.disc(x-r*.20,y-r*.26,r*1.02)); col=p.on(col,sh,pal[1]); hi=p.disc(x-r*.10,y-r*.12,r*.80)*(1-p.disc(x+r*.02,y+r*.04,r*.80)); col=p.on(col,hi,pal[2])
    for c in curls: col=p.on(col,curl(p,*c),ink)
    return col
def curl(p,x,y,r,a0,tw,w=5):
    P=[(x+r*(1-.80*k/20)*math.cos(math.radians(a0+tw*k/20)),y+r*(1-.80*k/20)*math.sin(math.radians(a0+tw*k/20))) for k in range(21)]; return p.stroke(P,[w*.3,w,w,w*.7])
def rays(p,cx,cy,c0,c1,n=22,seed=1,r0=0):
    yy,xx=np.mgrid[0:p.W,0:p.W]/p.S; a=np.arctan2(yy-cy,xx-cx); rs=np.random.RandomState(seed); ph=(a+np.pi)/(2*np.pi)*n; i=np.floor(ph).astype(int)%n; w=.16+.22*rs.rand(n); m=np.clip((w[i]-np.abs(ph%1-.5))*np.hypot(xx-cx,yy-cy)*2*np.pi/n*.8+.5,0,1); return hx(c0)*(1-m[...,None])+hx(c1)*m[...,None]
def dots(p,col,c,f,size=9):
    yy,xx=np.mgrid[0:p.W,0:p.W]/p.S; u,v=(xx+yy)/size*.7071,(xx-yy)/size*.7071; d=np.hypot(u%1-.5,v%1-.5); m=np.clip((np.clip(f,0,.62)-d)*size*p.S*.8+.5,0,1)*(f>.02); return p.on(col,m,c)
def grid(p): yy,xx=np.mgrid[0:p.W,0:p.W]/p.S; return xx,yy
# ---------------------------------------------------------------- the four pictures
SM=('#e6eefb','#a3b6e2','#ffffff')
def back(SC,W,ctx):
    p=P2(W); xx,yy=grid(p); al=ctx['al']
    if SC=='ncomet':
        col=rays(p,760,190,'#1a1030','#2c1746',30,3); g=np.clip(1-np.hypot(xx-640,yy-330)/560,0,1)[...,None]; col=col*(1-g*.75)+hx('#c22a16')*g*.75; col=dots(p,col,'#0f0920',np.clip(np.hypot(xx-600,yy-380)/900-.18,0,.5))
        random.seed(8); T=[]; bx,by,R=466,448,226
        for k in range(17): a=math.radians(-190+k*262/16); T.append((bx+math.cos(a)*R*.70+20,by+math.sin(a)*R*.70-20,-50+16*math.sin(k*2.1)+(k-8)*2.4,random.uniform(300,560)*(1.15 if 4<k<13 else .72),random.uniform(44,74),random.choice((-1,1))*random.uniform(.35,.8)))
        cr=[np.maximum(p.disc(bx+6,by-14,R*q),p.disc(bx-48,by+140,R*(q-.32))) for q in (1.13,1.07,1.01,.95,.89)]; return flames(p,col,T,('#8c1020','#e02a12','#ff7a12','#ffc52a','#fff3b0'),cr)
    if SC=='niron':
        col=rays(p,500,520,'#4d0f30','#861c34',26,5); g=np.clip(1-np.hypot(xx-500,yy-520)/500,0,1)[...,None]**.8; col=col*(1-g)+hx('#ff7a1e')*g; return dots(p,col,'#260a1c',np.clip(np.hypot(xx-500,yy-520)/800-.18,0,.55))
    col=rays(p,470,560,'#0d3b4a','#125064',24,7) if SC=='nserp' else rays(p,500,420,'#3a2a78','#4a389a',24,9); g=np.clip(1-np.hypot(xx-500,yy-480)/480,0,1)[...,None]; col=col*(1-g*.65)+(hx('#2f9c98') if SC=='nserp' else hx('#8a70e0'))*g*.65; col=dots(p,col,'#072733' if SC=='nserp' else '#251a58',np.clip(np.hypot(xx-500,yy-480)/850-.16,0,.5))
    if SC=='nserp': col=serp(p,col,0)
    else: col=shh(P2(W,.84,80,92),col)
    return col
def front(SC,W,col,ctx):
    p=P2(W)
    if SC=='ncomet': return comet(p,col,ctx)
    if SC=='niron': return iron(p,col,ctx)
    return serp(p,col,1) if SC=='nserp' else shhf(P2(W,.84,80,92),col)
BONE=('#f6e6c0','#c08a5a','#fffaf0')
def comet(p0,col,ctx):
    W=p0.W; p=P2(W,.79,468,452,20); I='#1a0a12'; mir=lambda q:q+[(-x,y) for x,y in q[::-1] if abs(x)>.5]; sm=lambda q,n=170:p.poly(curve(q,n,True))
    # the jaw, dropped wide in a scream
    jaw=sm(mir([(0,404),(72,396),(126,352),(156,276),(176,176),(222,120),(206,196),(192,300),(160,392),(98,446),(0,456)][::-1])[:],200); jo=[(0,456),(98,446),(160,392),(192,300),(214,170),(196,120),(160,150),(146,270),(116,346),(66,384),(0,392)]
    jaw=np.maximum(p.poly(curve(jo,120)),p.poly(curve([(-x,y) for x,y in jo],120))); jaw=p.melt(jaw,2)
    hole=sm(mir([(0,190),(96,186),(158,170),(162,270),(126,352),(72,398),(0,408)])); col=p.on(col,p.grow(hole,6),I); col=p.on(col,hole,'#4a0a14')
    T=[(-54,392,-96,190,38,.45),(0,400,-88,230,48,-.35),(56,390,-82,180,36,.5)]; col=flames(p,col,T,('#c81e10','#ff6a10','#ffb81e','#fff0a0','#ffffff'),[p.disc(0,372,q*92,q*42)*hole for q in (1.1,.95,.78,.58,.4)],ow=0)
    col=p.cel(col,jaw,BONE[0],BONE[1],BONE[2],d=(20,14),ow=11,l=(8,10),ink=I)
    def fang(x,y,w,h,a,sg): t=math.radians(a); q=[(-w,-sg*8),(-w*.92,sg*h*.45),(-w*.30,sg*h*.93),(w*.12,sg*h),(w*.62,sg*h*.72),(w,sg*h*.30),(w,-sg*8)]; return sm([(x+u*math.cos(t)-v*math.sin(t),y+u*math.sin(t)+v*math.cos(t)) for u,v in q],50)
    for i,x in enumerate((-104,-74,-40,0,40,74,104)): h=(44,64,46,40,46,64,44)[i]; m=fang(x,398-abs(x)**2*.0042,(13,16,17,19,17,16,13)[i],h,x*.10,-1); col=p.cel(col,m,'#fffdf2','#d8b48a',None,d=(6,4),ow=6,ink=I)
    # head
    hd=[(0,-262),(92,-254),(176,-212),(232,-136),(246,-44),(226,30),(206,58),(232,84),(226,128),(186,160),(150,172),(132,214),(66,232),(0,236)]; sk=sm(mir(hd),260); col=p.on(col,p.grow(sk,12),I); col=p.on(col,sk,BONE[0])
    # form: fire lights the back of the head, the face falls to a warm dusk
    side=sk*(1-p.shift(sk,-34,24)); col=p.on(col,side,'#ff9a3a'); col=p.on(col,sk*(1-p.shift(sk,-14,10)),'#ffe07a')
    for sg in (1,-1):
        for q in ([(214,-60),(186,-18),(196,28),(214,56),(232,20),(240,-30)],[(212,136),(170,140),(120,152),(96,176),(100,226),(134,214),(152,172),(190,160)],[(46,64),(74,92),(58,140),(40,176),(34,130),(36,90)]): m=sm([(sg*x,y) for x,y in q],60)*sk; col=p.on(col,m,BONE[1])
    hi=sm([(-150,-196),(-70,-236),(20,-240),(-20,-216),(-110,-176),(-170,-110),(-196,-60),(-190,-130)],70); col=p.on(col,hi*sk,BONE[2])
    for sg in (1,-1):    # brow ridge, then the socket under it, furious
        e=sm([(sg*x,y) for x,y in [(30,62),(58,38),(120,2),(186,-34),(212,-12),(202,42),(154,84),(82,92)]],90); br=sm([(sg*x,y) for x,y in [(12,52),(30,8),(96,-44),(178,-88),(226,-84),(224,-46),(186,-34),(120,2),(58,38),(26,68)]],90)
        col=p.on(col,p.grow(e,9),I); col=p.on(col,e,'#2a0812'); g=np.clip(p.blur(p.disc(sg*122,46,32),20)*1.8,0,1)*e; col=p.on(col,g,'#e2300f')
        a=-50-20; T=[(sg*122-10,62,a+14*k-20*(sg<0),150-26*abs(k),30-5*abs(k),(.5,-.45,.4)[k+1]) for k in (-1,0,1)]; col=flames(p,col,T,('#d8260e','#ff7a12','#ffc52a','#fff3b0','#ffffff'),[p.disc(sg*122,54,q*32,q*26) for q in (1.15,1,.8,.58,.36)],ow=0)
        col=p.on(col,br*(1-e*.0),BONE[0]); col=p.on(col,br*(1-p.shift(br,-6,-12)),BONE[1])
        col=p.on(col,p.stroke([(sg*14,30),(sg*36,0),(sg*98,-46),(sg*176,-88),(sg*224,-92)],[4,9,10,7,2]),I); col=p.on(col,p.stroke([(sg*20,74),(sg*58,38),(sg*120,2),(sg*186,-34),(sg*218,-40)],[4,12,12,10,3]),I)
        n=sm([(sg*x,y) for x,y in [(7,74),(26,104),(36,136),(22,148),(9,130)]],40); col=p.on(col,p.grow(n,3),I); col=p.on(col,p.stroke([(sg*214,96),(sg*176,118),(sg*130,122)],[2,6,2]),I)
    for i,x in enumerate((-112,-80,-46,-15,15,46,80,112)): h=(46,84,58,50,50,58,84,46)[i]; m=fang(x,222-abs(x)**2*.0022,(14,18,17,16,16,17,18,14)[i],h,-x*.09,1); col=p.cel(col,m,'#fffdf2','#d8b48a',None,d=(7,-5),ow=6,ink=I)
    for i,(q,w) in enumerate((([(-30,-262),(-44,-216),(-20,-186),(-52,-146),(-34,-112)],7),([(-20,-186),(18,-166),(24,-138)],5),([(150,-226),(132,-184),(156,-160),(140,-130)],5),([(-52,-146),(-86,-134),(-98,-112)],4))): col=p.on(col,p.poly(crackline(q,w,i+2)),I)
    for k,x in enumerate((-58,0,58)): col=p.on(col,p.stroke([(x,184),(x*1.02,210)],[1.5,4]),I)
    random.seed(4)
    for k in range(26):
        x,y=random.uniform(170,860),random.uniform(120,860); r=random.uniform(3,9)
        if math.hypot(x-440,y-520)>310: q=[(x-r*2.6,y+r*2.6),(x-r*.5,y-r*.7),(x+r*1.2,y-r*1.2),(x+r*.7,y+r*.5)]; m=p0.poly(q); col=p.on(col,p.grow(m,3),'#5a0a14'); col=p.on(col,m,'#ffd23a')
    return col
def crackline(pts,w,seed):
    random.seed(seed); L=[];R=[]; n=len(pts)
    for i,(x,y) in enumerate(pts):
        a,b=pts[max(i-1,0)],pts[min(i+1,n-1)]; dx,dy=b[0]-a[0],b[1]-a[1]; h=math.hypot(dx,dy) or 1; q=w*(1-i/(n-1))**.8; j=random.uniform(.7,1.3); L.append((x-dy/h*q*j,y+dx/h*q*j)); R.append((x+dy/h*q*(2-j),y-dx/h*q*(2-j)))
    return L+R[::-1]
def iron(p,col,ctx):
    cx,cy=ctx['c']; R=ctx['r']; t=math.radians(-7); tr=lambda q:[(cx+(x*math.cos(t)-y*math.sin(t))*R,cy+(x*math.sin(t)+y*math.cos(t))*R) for x,y in q]
    eyeL=curve([(-.66,-.16),(-.56,-.34),(-.36,-.33),(-.14,-.12),(-.11,.06),(-.22,.19),(-.42,.21),(-.59,.09)],60,True); eyeR=curve([(.64,-.20),(.53,-.37),(.34,-.34),(.14,-.12),(.12,.05),(.24,.17),(.44,.18),(.60,.05)],60,True)
    nose=[(0,.17),(.055,.26),(.105,.37),(.075,.415),(.03,.375),(0,.35),(-.03,.38),(-.075,.42),(-.105,.375),(-.055,.265)]
    X=[-.52,-.39,-.26,-.13,0,.13,.26,.39,.52]; yc=lambda x:.665-.42*x*x; sl=[]
    for i,x in enumerate(X): h=(.10,.135,.155,.17,.175,.17,.155,.135,.10)[i]; w=.024+.010*(4-abs(i-4))/4; sl.append([(x-x*.10,yc(x)-h),(x+w,yc(x)-h*.25),(x+w*.8,yc(x)+h*.35),(x+x*.10,yc(x)+h*.95),(x-w*.8,yc(x)+h*.35),(x-w,yc(x)-h*.25)])
    g0=[(x,yc(x)+.012*(-1)**i) for i,x in enumerate([-.66+1.32*k/16 for k in range(17)])]; g0=[(-.76,.33)]+g0+[(.77,.31)]
    lip_=[(x,y-.021*(1-abs(x)/.8)-.004) for x,y in g0]+[(x,y+.021*(1-abs(x)/.8)+.004) for x,y in g0[::-1]]
    cr=[[(.50,-.34),(.56,-.50),(.48,-.62),(.55,-.76)],[(-.50,-.31),(-.60,-.44),(-.55,-.56),(-.68,-.66)],[(-.13,-.06),(-.06,-.20),(-.12,-.34),(.0,-.50),(-.05,-.64)],[(.62,-.05),(.75,-.02),(.82,.10),(.93,.12)],[(-.62,.0),(-.76,.06),(-.80,.18),(-.92,.20)],[(-.76,.33),(-.84,.38),(-.86,.48)],[(.77,.31),(.86,.33),(.90,.42)],[(-.06,-.20),(.06,-.26),(.12,-.36)],[(.75,-.02),(.80,-.14),(.90,-.18)]]
    m=p.new()
    for q in (eyeL,eyeR,nose): m=np.maximum(m,p.poly(tr(q)))
    m=np.maximum(m,p.poly(tr(lip_)))
    for q in sl: m=np.maximum(m,p.poly(tr(q)))
    for i,c in enumerate(cr): m=np.maximum(m,p.poly(tr(crackline(c,.034,i))))
    m=np.minimum(m,p.grow(ctx['ball'],-1)); xx,yy=grid(p)
    glow=np.clip(p.blur(m,34)*1.7+p.blur(m,12)*.7,0,.92)*ctx['ball']; col=col*(1-glow[...,None])+(1-(1-col)*(1-hx('#ff5a12')))*glow[...,None]
    col=p.on(col,p.grow(m,9),INK); lip=np.maximum(p.shift(p.grow(m,4),-5,-6)*0,p.grow(m,5)); col=p.on(col,lip,'#ffb45a'); col=p.on(col,m,'#7a1408')          # lit lip of the shell, then its thickness
    i1=m*p.shift(m,6,8); col=p.on(col,i1,'#ff5a10'); i2=p.grow(i1,-5); col=p.on(col,i2,'#ffb01e'); i3=p.grow(i1,-11); col=p.on(col,i3,'#fff0a0')
    col=col*(1-(i3*np.clip(1-np.hypot(xx-cx,yy-cy)/(R*.7),0,1))[...,None])+(i3*np.clip(1-np.hypot(xx-cx,yy-cy)/(R*.7),0,1))[...,None]
    random.seed(3)          # sparks thrown out of the cracks
    for k in range(22):
        a=random.uniform(0,6.28); q=R*random.uniform(1.0,1.28); x,y=cx+math.cos(a)*q,cy+math.sin(a)*q; L=random.uniform(14,34); w=random.uniform(3,6); b=[(x-math.sin(a)*w,y+math.cos(a)*w),(x+math.cos(a)*L,y+math.sin(a)*L),(x+math.sin(a)*w,y-math.cos(a)*w),(x-math.cos(a)*w*1.6,y-math.sin(a)*w*1.6)]; z=p.poly(b); col=p.on(col,p.grow(z,4),INK); col=p.on(col,z,'#ffd23a')
    return col
def along(path,r,n):
    P=curve(path,n); return [(x,y,r[0]+0) for x,y in P] if len(r)==1 else [(x,y,np.interp(i/(len(P)-1),np.linspace(0,1,len(r)),r)) for i,(x,y) in enumerate(P)]
def rope(p,path,r,n=46,wob=.16,seed=2):
    """a column of smoke with a scalloped edge"""
    P=along(path,r,n); m=p.new(); random.seed(seed)
    for i,(x,y,q) in enumerate(P): m=np.maximum(m,p.disc(x,y,q))
    out=[]
    for i in range(0,len(P),4):
        x,y,q=P[i]; x2,y2,_=P[min(i+1,len(P)-1)]; x1,y1,_=P[max(i-1,0)]; dx,dy=x2-x1,y2-y1; h=math.hypot(dx,dy) or 1
        for s in (1,-1): out.append((x-s*dy/h*q*.78,y+s*dx/h*q*.78,q*random.uniform(.42,.56)))
    return m,out
def body(p,col,path,r,curls=(),pal=SM,seed=2,ow=9):
    m,o=rope(p,path,r,seed=seed)
    for x,y,q in o: m=np.maximum(m,p.disc(x,y,q))
    m=p.melt(m,4); col=p.on(col,p.grow(m,ow),INK); col=p.on(col,m,pal[0]); col=p.on(col,m*(1-p.shift(m,-22,-24)),pal[1]); i=p.grow(m,-9); col=p.on(col,i*(1-p.shift(i,10,12)),pal[2])
    for c in curls: col=p.on(col,curl(p,*c),INK)
    return col
def serp(p,col,fr):
    if not fr: return body(p,col,[(690,650),(770,690),(760,770),(660,830)],[30,46,50,40],[(742,716,26,-40,320)],seed=3)
    col=body(p,col,[(604,560),(545,522),(440,566),(330,560),(246,470),(262,362),(376,336)],[24,42,58,66,66,60,52],[(276,496,34,60,-300),(300,392,28,200,300),(436,574,28,150,-300)],seed=4)
    col=body(p,col,[(690,800),(560,842),(420,820),(310,745)],[46,54,42,8],[(560,836,28,180,320)],seed=7)
    return head(p,col)
def head(p,col):
    ox,oy=416,352; k=.92; T=lambda q:[(ox+x*k,oy+y*k) for x,y in q]
    # mane of smoke blown back
    for t in ((-30,-30,205,190,34,.5),(-20,10,175,200,36,-.5),(0,-50,235,170,30,.6),(10,40,150,150,30,-.6)): m=p.melt(p.poly(tongue(ox+t[0],oy+t[1],t[2],t[3],t[4],t[5])),3); col=p.cel(col,m,SM[0],SM[1],None,ow=8)
    jaw=p.poly(curve(T([(10,30),(70,88),(150,128),(230,150),(262,146),(256,122),(190,92),(120,46),(60,10)]),120,True)); col=p.cel(col,jaw,SM[0],SM[1],None,d=(8,14),ow=9)
    mouth=p.poly(curve(T([(40,14),(110,60),(190,102),(240,122),(262,60),(200,30),(100,8)]),90,True)); col=p.on(col,mouth,'#5a1838'); tg=p.stroke(T([(80,42),(150,72),(215,74),(262,96)]),[13,14,9,3]); col=p.on(col,p.grow(tg,5),INK); col=p.on(col,tg,'#ff5a6e')
    sk=p.poly(curve(T([(-60,-10),(-40,-78),(30,-112),(96,-92),(150,-58),(220,-44),(276,-18),(290,22),(266,44),(196,36),(120,22),(50,34),(-20,44)]),160,True)); 
    for x,y,a,l,w in ((196,36,96,44,12),(244,40,98,58,13),(150,28,95,30,10)): t=p.poly(tongue(*T([(x,y)])[0],a,l,w,.12)); col=p.on(col,p.grow(t,6),INK); col=p.on(col,t,'#fffdf2')
    for t in ((20,-60,212,190,26,.6),(84,-70,216,190,24,.6)): m=p.poly(tongue(*T([t[:2]])[0],*t[2:])); col=p.cel(col,m,'#7fe3d4','#2f9c98',None,d=(6,7),ow=7)     # horns of cold light
    col=p.cel(col,sk,SM[0],SM[1],SM[2],d=(14,20),ow=10)
    for x,y,a,l,w in ((178,104,-86,34,10),(226,126,-84,40,11)): t=p.poly(tongue(*T([(x,y)])[0],a,l,w,-.12)); col=p.on(col,p.grow(t,5),INK); col=p.on(col,t,'#fffdf2')
    eye=p.poly(T([(52,-40),(84,-58),(134,-34),(104,-18),(70,-20)])); g=np.clip(p.blur(eye,16)*1.6,0,.8)*sk; col=col*(1-g[...,None])+hx('#39d8c0')*g[...,None]; col=p.on(col,p.grow(eye,6),INK); col=p.on(col,eye,'#fff27a'); col=p.on(col,p.disc(*T([(94,-38)])[0],5,17,-8),INK); col=p.on(col,p.stroke(T([(36,-62),(84,-70),(146,-40)]),[4,11,4]),INK)
    col=p.on(col,p.disc(*T([(254,-8)])[0],10,6,30),INK); col=p.on(col,p.stroke(T([(190,-22),(214,-12),(236,-14)]),[2,4,2]),INK); col=p.on(col,curl(p,*T([(-6,-30)])[0],30,20,-320),INK)
    for q in ([(262,-20),(320,-60),(330,-120),(292,-140)],[(268,8),(330,10),(352,56),(330,86)]): w=p.stroke(T(q),[9,7,5,2]); col=p.on(col,p.grow(w,6),INK); col=p.on(col,w,SM[0])
    return col
def shh(p,col):
    # the spirit: a tail winding up from the pot into a great soft head
    col=body(p,col,[(500,800),(610,735),(560,660),(430,640),(440,560)],[34,60,84,104,130],seed=5)
    H=[(270,300,92),(730,300,92),(355,200,100),(645,200,100),(500,165,112),(235,420,90),(765,420,90),(300,520,96),(700,520,96),(500,560,130),(500,360,236)]
    u=p.new()
    for x,y,r in H: u=np.maximum(u,p.disc(x,y,r))
    u=p.melt(u,7); col=p.on(col,p.grow(u,10),INK); col=p.on(col,u,SM[0]); col=p.on(col,u*(1-p.shift(u,-34,-38)),SM[1]); i=p.grow(u,-12); col=p.on(col,i*(1-p.shift(i,14,16)),SM[2])
    for c in ((228,262,40,20,-330),(772,262,40,160,330),(420,170,40,30,-320),(604,176,36,150,320),(236,440,36,-30,-320),(764,440,36,210,320)): col=p.on(col,curl(p,*c,w=6),INK)
    return col
def shhf(p,col):
    I=INK
    for s in (1,-1):    # sly half-shut eyes
        e=p.poly(curve([(500+s*62,352),(500+s*120,318),(500+s*196,322),(500+s*214,360),(500+s*160,402),(500+s*92,392)],70,True)); col=p.on(col,p.grow(e,7),I); col=p.on(col,e,'#ffe04a'); q=e*p.poly([(500+s*40,300),(500+s*230,290),(500+s*230,346),(500+s*40,358)]); 
        ir=e*p.disc(500+s*128+22,372,25,30); col=p.on(col,ir,I); col=p.on(col,p.disc(500+s*128+14,362,8),'#ffffff'); col=p.on(col,q,SM[1]); col=p.on(col,p.stroke([(500+s*52,356),(500+s*130,346),(500+s*222,338)],[5,8,5]),I); br=p.stroke([(500+s*60,300),(500+s*128,262),(500+s*214,274)],[6,15,5]); col=p.on(col,br,I)
    col=p.on(col,p.stroke([(392,470),(440,496),(500,500),(560,496),(618,458)],[3,8,9,8,3]),I); col=p.on(col,p.stroke([(612,446),(626,456),(630,474)],[3,5,3]),I)
    # hand: a fist of smoke, one finger up
    F=[(560,660,50),(610,628,50),(622,680,50),(548,706,52),(500,652,46)]; u=p.new()
    for x,y,r in F: u=np.maximum(u,p.disc(x,y,r))
    u=p.melt(u,4); fg=p.stroke([(506,640),(503,560),(500,470),(500,420)],[31,29,27,24]); m=np.maximum(u,fg); col=p.on(col,p.grow(m,10),I); col=p.on(col,m,SM[0]); col=p.on(col,m*(1-p.shift(m,-14,-16)),SM[1]); i=p.grow(m,-8); col=p.on(col,i*(1-p.shift(i,8,9)),SM[2])
    for q in ([(536,618),(560,640),(598,640)],[(546,660),(572,682),(612,682)],[(538,704),(562,722),(598,720)]): col=p.on(col,p.stroke(q,[2,6,3]),I)
    return col
