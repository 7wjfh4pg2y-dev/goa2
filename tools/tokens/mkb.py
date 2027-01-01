"""markers: a round picture each, drawing + the place it lives in.  python mkb.py nmp1 ... -> mark-<scene>.png (transparent outside the circle)"""
import sys,numpy as np,cv2; from PIL import Image; from backs import B,ridge,st,hx,INK
P='./'
def bands(b,base,L,f=None):
    b.mix(b.x*0+1,base); f=b.y+.05*b.n(.14,.7) if f is None else f
    for y,co in L: b.mix(b.soft(f-y),co)
    return f
def cloud(b,x,y,s,co,li,seed):
    r=np.random.RandomState(seed); m=np.zeros_like(b.x); l=np.zeros_like(b.x)
    for q in range(10): a=r.rand()*6.28; z=s*(.28+.32*r.rand()); cx,cy=x+np.cos(a)*s*1.0,y+np.sin(a)*s*.28; h=z-np.hypot(b.x-cx,b.y-cy); m=np.maximum(m,b.soft(h)); l=np.maximum(l,b.soft(h)*b.soft(-(b.x-cx)*.5-(b.y-cy)*.85-z*.05))
    b.shape(m,co,.007); b.mix(m*l,li)
def cactus(b,x,y,s,co='#1c4a3a',li='#3f8a50'):
    m=b.line([(x,y),(x,y-1.0*s)],.24*s); m=np.maximum(m,b.line([(x,y-.40*s),(x-.36*s,y-.40*s),(x-.36*s,y-.76*s)],.17*s)); m=np.maximum(m,b.line([(x,y-.28*s),(x+.34*s,y-.28*s),(x+.34*s,y-.60*s)],.17*s)); b.shape(m,co,.009); b.mix(b.line([(x-.05*s,y-.08*s),(x-.05*s,y-.94*s)],.05*s),li)
def bottle(b,x,y,w,h,co,li):
    m=b.poly([(x-w,y),(x-w,y-h*.55),(x-w*.38,y-h*.74),(x-w*.38,y-h),(x+w*.38,y-h),(x+w*.38,y-h*.74),(x+w,y-h*.55),(x+w,y)]); b.shape(m,co,.010); b.mix(m*b.soft(b.y-(y-h*.36)),li); b.mix(m*b.line([(x-w*.6,y-h*.12),(x-w*.6,y-h*.48)],.018),'#ffffff',.7); b.shape(b.poly([(x-w*.44,y-h),(x+w*.44,y-h),(x+w*.38,y-h*1.13),(x-w*.38,y-h*1.13)]),'#8a5a34',.008)
def jar(b,x,y,w,h,gl,li,hi,seed=1,eye=False):   # drawn as carefully as what stands in front
    t=np.linspace(0,1,30); sh=np.interp(t,[0,.05,.55,.72,.80,1],[.88,1,1,.62,.40,.40]); L=[(x-w*s,y-h*q) for q,s in zip(t,sh)]; R=[(x+w*s,y-h*q) for q,s in zip(t,sh)]; m=b.poly(L+R[::-1]); b.shape(m,gl,.012)
    lq=m*b.soft(b.y-(y-h*.44)); b.mix(lq,li); b.mix(lq*b.soft(-(b.x-x)-w*.30),hi,.75); b.mix(m*b.line([(x-w,y-h*.44),(x+w,y-h*.44)],.016),hi); b.hatch(m*np.clip((b.x-x)/w,0,1)*.9,-38,INK,.020,.34,.9,1); b.mix(m*b.line([(x-w*.62,y-h*.12),(x-w*.66,y-h*.50)],.022),'#ffffff',.85); b.mix(b.edge(m,.012,.5),INK)
    if eye: b.shape(b.soft(w*.46-np.hypot(b.x-x,b.y-(y-h*.24))),'#fff4e0',.008); b.shape(b.soft(w*.22-np.hypot(b.x-x+w*.08,b.y-(y-h*.25))),'#d83a2a',.006); b.mix(b.soft(w*.10-np.hypot(b.x-x+w*.08,b.y-(y-h*.25))),INK)
    b.shape(b.poly([(x-w*.46,y-h*.98),(x+w*.46,y-h*.98),(x+w*.40,y-h*1.13),(x-w*.40,y-h*1.13)]),'#b0703c',.009); b.mix(b.line([(x-w*.42,y-h*.90),(x+w*.42,y-h*.90)],.022),'#c8a060')
def plank(b,y,t,co,li):
    m=b.poly([(-1.4,y),(1.4,y-.02),(1.4,y+t),(-1.4,y+t+.02)]); b.shape(m,co,.012); b.mix(m*b.soft(.028-np.abs(b.y-y-.012)),li); b.mix(m*st(b.n(.010,.20),.9,1.4),'#1c0a18',.85); b.hatch(m*st(b.y,y,y+t)*.7,-6,INK,.020,.34,.9,1)
def nmp1(b):   # the poisoner's shelf by lamplight
    lx,ly=.66,-.50; R=np.hypot(b.x-lx,b.y-ly); b.mix(b.x*0+1,'#180b30'); w=.035*b.n(.10)
    for q,co in((1.55,'#2c1248'),(1.12,'#521c5c'),(.78,'#8e2c5c'),(.50,'#d85a3c'),(.30,'#ffb04a')): b.mix(b.soft(q+w-R),co)
    an=np.arctan2(b.y-ly,b.x-lx); b.hatch(np.clip(R-.62,0,.7)*.9,-38,'#0a0418',.024,.36,.95); b.hatch(np.clip(R-1.15,0,.6)*1.0,46,'#0a0418',.026,.34,.9)
    plank(b,-.10,.10,'#6a3430','#e08a50'); plank(b,.86,.2,'#4a2430','#c0704a')
    jar(b,-.44,-.11,.10,.30,'#3a2a5a','#e88a28','#ffd060',1); jar(b,-.78,-.10,.15,.46,'#234a6a','#22a8d0','#8af0ff',2); jar(b,.955,-.10,.12,.40,'#3a2450','#e03a4a','#ff9a80',3); jar(b,-.93,.87,.17,.52,'#234a5a','#d0e8c8','#ffffff',4,True); jar(b,.93,.87,.15,.50,'#2a2450','#9a3ae0','#e0a0ff',5)
    # the lamp, hung from the beam
    b.mix(b.line([(lx,-1.3),(lx,ly-.17)],.018),INK); m=b.soft(.125-np.hypot(b.x-lx,(b.y-ly)*.90)); b.shape(m,'#fff6c0',.012); b.mix(m*b.soft(.062-np.hypot(b.x-lx,(b.y-ly-.02)*.7)),'#ffffff'); b.shape(b.poly([(lx-.13,ly-.09),(lx+.13,ly-.09),(lx+.06,ly-.19),(lx-.06,ly-.19)]),'#c88a30',.010); b.shape(b.poly([(lx-.10,ly+.10),(lx+.10,ly+.10),(lx+.08,ly+.15),(lx-.08,ly+.15)]),'#c88a30',.010)
def nmp2(b):   # his desert, last light
    f=bands(b,'#3a1458',((-.70,'#6a1c62'),(-.42,'#b02c58'),(-.12,'#ec5a34'),(.12,'#ffa030'))); R=np.hypot(b.x+.34,b.y-.02); b.mix(b.soft(.44-R),'#ffe88a'); b.mix(b.edge((R<.44).astype(np.float32),.010),'#c83a28'); b.hatch(np.clip(-.34-f,0,.6)*1.1,-14,'#1c0838',.026,.34,.9)
    for x,y,w in((.62,-.40,.36),(.30,-.62,.22),(.80,-.14,.26),(-.80,-.30,.2)): m=b.soft(.030*(1-((b.x-x)/w)**2)*(1+.35*np.sin(b.x*22+x*9))-np.abs(b.y-y-.02*np.sin(b.x*6))); b.mix(m,'#ffb050'); b.mix(m*b.soft(b.y-y-.006),'#8a2050')
    for y,a,co,dk,seed in((.26,.07,'#e07a34','#8a2c34',5),(.52,.08,'#a8443c','#4a1240',8),(.78,.07,'#5a1a4a','#24082e',3)):
        m=b.poly(ridge(b,y,a,.6,seed)); b.shape(m,co,.011); g_=(b.y-y)/.055+1.5*np.sin(b.x*3+seed)+.7*b.n(.10,.3); b.mix((1-st(np.abs(g_%1-.5),.05,.13))*m*st(b.n(.1,.2),-.6,.2),dk,.95)
def nmp3(b):   # over the rooftops, the moon behind its ears
    f=bands(b,'#0c1640',((-.60,'#14306a'),(-.20,'#1c5a8a'),(.20,'#2c94a0'),(.52,'#7ad8b0'))); R=np.hypot(b.x,b.y+.18); b.mix(b.soft(.86-R),'#1f4f94',.7); b.mix(b.soft(.74-R),'#ffe9a0'); b.mix(b.soft(.74-R)*st(b.n(.09),.7,.8),'#f0c468'); b.mix(b.edge((R<.74).astype(np.float32),.011),INK); b.hatch(np.clip(-.1-f,0,.7)*st(R,.80,.84),-14,'#060a24',.026,.34,.9)
    r=np.random.RandomState(4)
    for x,w,h in((-.98,.17,.30),(-.70,.13,.12),(.72,.14,.16),(.98,.17,.34)):
        m=np.maximum(b.poly([(x-w,1.2),(x-w,.34-h),(x+w,.34-h),(x+w,1.2)]),b.soft(w*.86-np.hypot(b.x-x,(b.y-(.34-h))*.85))); b.shape(m,'#1a1040',.011); [b.mix(b.poly([(x+dx-.026,.46-h+dy),(x+dx+.026,.46-h+dy),(x+dx+.026,.56-h+dy),(x+dx-.026,.56-h+dy)]),'#ffc84a') for dx,dy in((-.05,0),(.06,.18),(-.04,.34))]
    for k,(x,y,s) in enumerate(((-.8,.86,.36),(.0,.98,.40),(.8,.88,.36))): cloud(b,x,y,s,'#1e7a50','#74e85a',k+2)
def nmb1(b):   # nailed to a plank wall, evening light coming down it
    b.mix(b.x*0+1,'#3c3f66'); r=np.random.RandomState(3); Y=[-1.2,-.80,-.44,-.02,.36,.74,1.2]; g=st(b.n(.012,.22)+.3*b.n(.03,.5),1.0,1.5)
    for i,(y0,y1) in enumerate(zip(Y,Y[1:])):
        m=((b.y>y0+.02*b.x*(-1)**i)&(b.y<=y1+.02*b.x*(-1)**(i+1))).astype(np.float32); b.mix(m,('#4a4a78','#3c3c66','#565688')[i%3]); lt=m*b.soft(.30-(b.x*.8+b.y*.6)+.0*b.x); b.mix(lt,('#c87858','#b0644e','#d88a62')[i%3])
    b.mix(g,'#1c1430',.9); [b.mix(b.line([(-1.4,y-.028*(-1)**i),(1.4,y+.028*(-1)**i)],.030),INK) or b.mix(b.line([(-1.4,y+.024-.028*(-1)**i),(1.4,y+.024+.028*(-1)**i)],.010),'#f0b080',.7) for i,y in enumerate(Y)]
    for x,y in((-.90,-.62),(.92,-.60),(-.93,.18),(.94,.20),(-.84,.58),(.84,.58)): b.shape(b.soft(.030-np.hypot(b.x-x,b.y-y)),'#a8b4cc',.008); b.mix(b.soft(.010-np.hypot(b.x-x+.008,b.y-y+.010)),'#ffffff')
def nmb2(b):   # main street after closing
    f=bands(b,'#0f2a52',((-.60,'#17487a'),(-.24,'#1f7f9c'),(.06,'#52bcb0'),(.26,'#c8ecb8'))); b.hatch(np.clip(-.24-f,0,.6)*1.1,-14,'#081430',.026,.34,.9); r=np.random.RandomState(5)
    for k in range(26): b.mix(b.soft(.004+.010*r.rand()**2-np.abs(b.x-r.uniform(-1,1))-np.abs(b.y-r.uniform(-1,-.3))),'#ffffff')
    for x0,x1,y,co in((-1.4,-.72,-.36,'#4a2456'),(-.74,-.40,-.06,'#38204e'),(.42,.76,-.10,'#38204e'),(.74,1.4,-.42,'#4a2456')):
        m=b.poly([(x0,1),(x0,y+.10),(x0+.08,y+.10),(x0+.08,y),(x1-.08,y),(x1-.08,y+.10),(x1,y+.10),(x1,1)]); b.shape(m,co,.012); g=((b.x-x0)/.055)%1; b.mix(m*(1-st(np.abs(g-.5),.03,.09))*st(b.n(.2,.03),-.4,.2),INK,.8); c=np.clip((x0+x1)/2,-.90,.90); b.shape(b.poly([(c-.07,y+.20),(c+.07,y+.20),(c+.07,y+.42),(c-.07,y+.42)]),'#ffc83c',.010); b.mix(b.line([(c,y+.20),(c,y+.42)],.014),INK)
    m=b.poly(ridge(b,.52,.02,.5,4)); b.shape(m,'#7a4a6a',.011); b.hatch(m*st(b.y,.4,1.2),-8,'#2a1038',.024,.34,.9,1)
def nmb3(b):   # high noon, someone waiting on the rise
    f=bands(b,'#e87a18',((-.62,'#f8a020'),(-.28,'#ffc83c'),(.04,'#ffe884'))); an=np.arctan2(b.y+.62,b.x+.58); R=np.hypot(b.x+.58,b.y+.62); b.mix((np.abs((an/6.2832*30)%1-.5)<.17)*st(R,.34,.40)*b.soft(.2-b.y),'#fff2b0',.75); b.shape(b.soft(.26-R),'#fffbe0',.011)
    m=b.poly(ridge(b,.24,.05,.5,5,peaks=[(-.8,.30,.22)])); b.shape(m,'#c8642c',.011); b.hatch(m*.55,-14,'#6a2420',.024,.32,.9,1); cactus(b,.86,.42,.50); cactus(b,-.94,.46,.36)
    m=b.poly(ridge(b,.42,.03,.5,9)); b.shape(m,'#f0b050',.011); g_=(b.y-.42)/.05+1.4*np.sin(b.x*3); b.mix((1-st(np.abs(g_%1-.5),.04,.11))*m*st(b.n(.1,.2),-.5,.2),'#a85a24',.95)
def nmb4(b):   # the canyon behind him, sky gone red
    f=bands(b,'#7a0c22',((-.66,'#b01a22'),(-.36,'#e8401c'),(-.08,'#ff8a24'),(.14,'#ffd45a'))); b.hatch(np.clip(-.3-f,0,.6)*1.1,-14,'#30041c',.026,.34,.9)
    for x,y,w in((.62,-.52,.40),(-.55,-.70,.34),(-.75,-.28,.30),(.82,-.22,.24)): m=b.soft(.034*(1-((b.x-x)/w)**2)*(1+.35*np.sin(b.x*22+x*9))-np.abs(b.y-y-.02*np.sin(b.x*6))); b.mix(m,'#ffb040'); b.mix(m*b.soft(b.y-y-.006),'#5a0a24')
    for P_ in([(-1.4,-.40),(-.86,-.36),(-.80,-.16),(-.70,-.12),(-.66,.14),(-.52,.20),(-.46,.6),(-1.4,.6)],[(1.4,-.50),(.90,-.44),(.84,-.20),(.74,-.14),(.68,.12),(.56,.22),(.48,.6),(1.4,.6)]): m=b.poly(P_); b.shape(m,'#a83a24',.012); g=(b.y+.03*b.n(.2,.05))/.09; b.mix(m*(1-st(np.abs(g%1-.5),.05,.13)),'#4a0e24',.9); b.hatch(m*.6,58,INK,.024,.32,.9,1)
    m=b.poly(ridge(b,.44,.02,.5,4)); b.shape(m,'#d8763a',.011); b.hatch(m*.6,-8,'#5a1a24',.026,.32,.9,1)
def nmb5(b):   # bleached under a hard sky
    f=bands(b,'#0e4a6a',((-.60,'#14708a'),(-.26,'#28a4a8'),(.06,'#8adcc0'),(.28,'#f4f0b8'))); b.hatch(np.clip(-.2-f,0,.6)*1.1,-14,'#062a44',.026,.34,.9)
    m=b.poly(ridge(b,.34,.04,.5,5,peaks=[(-.85,.34,.2),(.9,.26,.2)])); b.shape(m,'#c85a34',.011); b.hatch(m*.6,-14,'#5a1a24',.024,.32,.9,1); cactus(b,.84,.62,.52); cactus(b,-.86,.66,.40)
    m=b.poly(ridge(b,.58,.03,.5,9)); b.shape(m,'#f0b458',.011); g_=(b.y-.58)/.05+1.4*np.sin(b.x*3); b.mix((1-st(np.abs(g_%1-.5),.04,.11))*m*st(b.n(.1,.2),-.5,.2),'#a85a24',.95)
def nmb6(b):   # the back table, one lamp over it
    b.mix(b.x*0+1,'#0a2c38'); R=np.hypot(b.x+.10,b.y+.16)+.025*b.n(.10)
    for q,co in((1.12,'#0e444a'),(.86,'#166658'),(.58,'#2e9468')): b.mix(b.soft(q-R),co)
    b.hatch(np.clip(R-.48,0,.6)*1.0,-38,'#031a22',.024,.36,.95); b.hatch(np.clip(R-.78,0,.5)*1.2,44,'#031a22',.024,.36,.95); b.mix(st(b.n(.006),2.0,2.4)*b.soft(.86-np.hypot(b.x,b.y)),'#8ae0a8',.6)
    RR=np.hypot(b.x,b.y); an=np.arctan2(b.y,b.x); m=b.soft(RR-.875); b.shape(m,'#8a4426',.013); b.mix(m*b.soft(RR-.945),'#5a2418'); b.mix(b.ring(0,0,.905,.012),'#f0a860'); gr=st(np.interp(((an+np.pi)/(2*np.pi)*140)%1,[0,.5,1],[1,0,1])*.0+b.n(.02,.02),1.3,1.7); b.mix(m*gr,'#2c0e10',.8)
    for k in range(28): t=2*np.pi*k/28; q=np.hypot(b.x-.955*np.cos(t),b.y-.955*np.sin(t)); b.shape(b.soft(.022-q),'#ffce5a',.007); 
    # chips left lying
    for x,y,r_,co,li in((-.70,-.44,.13,'#d83a34','#ff9a80'),(-.63,-.30,.13,'#2f62d8','#90c0ff')):
        b.mix(b.soft(r_*1.05-np.hypot(b.x-x-.03,b.y-y-.04)),INK,.7); q=np.hypot(b.x-x,b.y-y); a=np.arctan2(b.y-y,b.x-x); m=b.soft(r_-q); b.shape(m,co,.011); b.mix(m*(np.abs((a/(2*np.pi)*6)%1-.5)<.16)*b.soft(q-r_*.66),'#fff4dc'); b.mix(b.edge((q<r_*.62).astype(np.float32),.007),INK); b.mix(b.soft(r_*.40-q),li); b.mix(b.edge(m,.011),INK)
def nmb7(b):   # laid in dry grass, evening
    f=bands(b,'#24124a',((-.62,'#4a1c66'),(-.30,'#8a2c74'),(.0,'#d8506a'),(.24,'#ff9a58'))); b.hatch(np.clip(-.24-f,0,.6)*1.1,-14,'#100626',.026,.34,.9)
    m=b.poly(ridge(b,.22,.04,.5,5)); b.shape(m,'#6a2a5a',.011); b.hatch(m*.6,-14,'#240a30',.024,.32,.9,1); r=np.random.RandomState(4)
    for y,co,li in((.44,'#a8602c','#e8a84a'),(.72,'#5a3a24','#c88838')):
        m=np.zeros_like(b.x)
        for k in range(70): x=r.uniform(-1.1,1.1); l=r.uniform(.12,.30); q=r.uniform(-.09,.09); m=np.maximum(m,b.poly([(x-.018,y+.05),(x+.018,y+.05),(x+q,y-l)]))
        m=np.maximum(m,b.soft(b.y-y-.02)); b.shape(m,co,.009); b.mix(m*b.soft(b.y*0+.35-np.abs(b.n(.2,.012))),li,.6)
    
def swirl(b,cx,cy,cols,arms=3,tw=3.2):
    R=np.hypot(b.x-cx,b.y-cy)+1e-3; a=np.arctan2(b.y-cy,b.x-cx)+tw*np.log(R+.25)+.10*b.n(.12); v=np.sin(a*arms)+.55*np.sin(a*(arms*2+1)+1.3)
    for lv,co in cols: b.mix(st(v,lv,lv+.07),co)
def nr1(b):   # light welling up round the stone
    R=np.hypot(b.x,b.y); b.mix(b.x*0+1,'#06122c'); swirl(b,0,0,((-.5,'#0c3a7a'),(.2,'#1484d0'),(.85,'#6ae4ff'),(1.25,'#f0ffff')),4,2.4)
def nr2(b):   # the golden ring he turns them on
    R=np.hypot(b.x,b.y); b.mix(b.x*0+1,'#1a0c34')
    for q,co in((1.0,'#331356'),(.80,'#5a1e6c')): b.mix(b.soft(q+.03*b.n(.12)-R),co)
    b.hatch(np.clip(R-.35,0,.7)*.9,-38,'#0a0420',.024,.36,.95)
    for q,w,co in((.86,.120,'#8a3410'),(.86,.078,'#f0901c'),(.86,.030,'#fff0a0')): b.mix(b.soft(w*(.62+.38*np.sin(np.arctan2(b.y,b.x)*2+.6))*.5-np.abs(R-q-.018*np.sin(np.arctan2(b.y,b.x)*7))),co)
    r=np.random.RandomState(4)
    for k in range(26): a=r.uniform(0,6.28); q=r.uniform(.62,1.0); s=.006+.012*r.rand()**2; b.mix(b.soft(s-np.abs(b.x-q*np.cos(a))-np.abs(b.y-q*np.sin(a))*.6),'#ffd870')
def nr3(b): b.mix(b.x*0+1,'#141c2c')
def nr4(b):   # the fells at night
    f=bands(b,'#060a20',((-.62,'#0c1838'),(-.26,'#122a54'),(.06,'#1a4470'),(.30,'#2a6a8c'))); b.hatch(np.clip(.0-f,0,.7)*.8,-14,'#030614',.026,.34,.9); r=np.random.RandomState(5)
    for k in range(34): b.mix(b.soft(.004+.009*r.rand()**2-np.abs(b.x-r.uniform(-1,1))-np.abs(b.y-r.uniform(-1,.1))),'#d8f4ff')
    for y,pk,co,li,sd in((.40,[(-.62,.42,.30),(.10,.24,.22),(.72,.50,.30)],'#10284a','#4a88b0',3),(.66,[(-.9,.20,.3),(.4,.16,.3)],'#0a1630','#244a72',8)):
        m=b.poly(ridge(b,y,.05,.6,sd,peaks=pk)); b.shape(m,co,.010); b.hatch(m*.5,52,'#030614',.024,.32,.9,1); b.mix(m*st(b.n(.03,.02)-3.2*(b.y-y+.22),.6,1.0),li)
def nr5(b):   # the hall of the fathers, the red light behind them
    R=np.hypot(b.x,b.y+.10); b.mix(b.x*0+1,'#1c0830')
    for q,co in((1.10,'#4a0c4c'),(.86,'#8c1258'),(.62,'#e02468'),(.40,'#ff6a80')): b.mix(b.soft(q+.03*b.n(.10)-R),co)
    an=np.arctan2(b.y+.10,b.x)/(2*np.pi)*26; r=np.random.RandomState(4); i_=np.floor(an).astype(int)%26; b.mix((np.abs(an%1-.5)<(.08+.20*r.rand(26))[i_])*st(R,.46,.60)*1.,'#ff3a74',.45)
    for s in(-1,1): m=b.poly([(s*1.3,-1.2),(s*.80,-1.2),(s*.72,-.55),(s*.80,-.1),(s*.70,.4),(s*.78,1.2),(s*1.3,1.2)]); b.shape(m,'#241248',.012); b.hatch(m*.7,52*s,'#0a0420',.026,.34,.9,1)
def nr6(b):   # the high fells after snow; what the giants left
    f=bands(b,'#2a4a9c',((-.60,'#4a78c8'),(-.26,'#86b4e4'),(.04,'#f8c8b0'),(.24,'#ffe8b8'))); b.hatch(np.clip(-.30-f,0,.6)*1.0,-14,'#142a6c',.026,.34,.9)
    for x,y,s,k in((-.62,-.44,.17,1),(.66,-.30,.20,5)): cloud(b,x,y,s,'#a8c0e8','#ffffff',k)
    for y,pk,co,li,sd in((.30,[(-.70,.40,.26),(.05,.22,.20),(.74,.46,.28)],'#5a78b8','#e8f4ff',3),(.52,[(-.95,.24,.3),(.62,.20,.3)],'#34508c','#c8dcf8',8)):
        m=b.poly(ridge(b,y,.05,.6,sd,peaks=pk)); b.shape(m,co,.011); b.hatch(m*.45,52,'#14204c',.024,.32,.9,1); b.mix(m*st(b.n(.03,.02)-3.4*(b.y-y+.20),.4,.7),li)
FRONT=dict()
def front6(b):   # snow lying over its foot, and pines to say how big it is
    r=np.random.RandomState(7); top=.50+.05*np.sin(b.x*5+1)+.10*np.exp(-(b.x*2.4)**2)*-1+.02*b.n(.08,.3); m=b.soft(b.y-top); b.shape(m,'#f4faff',.012); b.mix(m*b.soft(b.y-top-.10-.03*np.sin(b.x*8)),'#b4cdec'); b.hatch(m*st(b.y,.66,1.0)*.8,-10,'#3a5a9c',.026,.32,.9,1)
    for x,y,s in((-.80,.70,.17),(-.62,.76,.13),(.80,.68,.18),(.62,.77,.12),(.48,.70,.09)):
        for k in range(3): z=y-s*(.25+.42*k); w=s*(.52-.13*k); b.shape(b.poly([(x-w,z),(x+w,z),(x,z-s*.62)]),'#1c4a4c',.008); b.mix(b.poly([(x-w*.5,z-s*.24),(x+w*.12,z-s*.24),(x,z-s*.60)]),'#e8f6ff')
AG={'1':('#2a0610','#7a1020','#d8283a','#ff8a6a','#fff0d8'),'2':('#061640','#123c90','#2a86e0','#8ad4ff','#f4ffff'),'3':('#042a20','#0c6048','#22a870','#9cf0a0','#fcffe0'),'4':('#3a1404','#8c3c08','#f08c18','#ffd050','#fffbe0')}
def agate(b,k):   # a split stone: every ring grew round the shape at its heart
    z=np.load(P+f'lay-nr9{k}.npz')['a'].astype(np.float32); H=z.shape[0]; s=.80; A=np.float32([[s,0,H/2*(1-s)],[0,s,H/2*(1-s)]]); z=cv2.warpAffine(z,A,(H,H),flags=cv2.INTER_AREA); z=cv2.resize(z,(b.W,b.W),interpolation=cv2.INTER_AREA) if H!=b.W else z
    q=(z>.5).astype(np.uint8); kk=max(3,int(.018*b.h))|1; q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kk,kk))); d=cv2.distanceTransform(1-q,cv2.DIST_L2,5)/b.h; di=cv2.distanceTransform(q,cv2.DIST_L2,5)/b.h; R=np.hypot(b.x,b.y); C=AG[k]; w=.10*b.n(.22)+.035*b.n(.07); rim=.90+.020*b.n(.06); t=np.clip(d/(np.maximum(rim-R,0)+d+1e-3),0,1); u=t+w*np.clip(d/.12,0,1)*.32
    b.mix(b.x*0+1,C[0]); E=np.array([.0,.07,.12,.20,.25,.36,.42,.47,.58,.64,.70,.80,.86,.93]); cs=[C[4],C[2],C[1],C[3],C[2],C[1],C[4],C[2],C[1],C[3],C[2],C[0],C[1],C[0]]
    for e,co in zip(E,cs): b.mix(st(u,e-.004,e+.004),co)
    fine=np.abs((u*46)%1-.5); b.mix((1-st(fine,.05,.16))*st(b.n(.16),-.3,.3)*.9,INK,.55); jag=np.zeros_like(b.x)
    for e in E[1:]: jag=np.maximum(jag,1-st(np.abs(u-e)/np.maximum(np.hypot(*np.gradient(u))*b.h,1e-3)*1.0,.004,.0075))
    b.mix(jag,INK,.95)
    # the heart: clear crystal, cut in facets
    r=np.random.RandomState(int(k)+3); pts=r.uniform(-1,1,(90,2)); D=np.full(b.x.shape,9.,np.float32); I=np.zeros(b.x.shape,int); D2=D.copy()
    for i,(px,py) in enumerate(pts): e=np.hypot((b.x-px)*1.0,(b.y-py)*1.0); c=e<D; D2=np.where(c,D,np.minimum(D2,e)); D=np.where(c,e,D); I=np.where(c,i,I)
    v=r.rand(90)[I]; cc=np.zeros(b.c.shape,np.float32)
    for lo,co in((-1,C[3]),(.30,C[4]),(.72,'#ffffff')): m_=(v>lo)[...,None]; cc=np.where(m_,hx(co),cc)
    qm=st(cv2.GaussianBlur(q.astype(np.float32),(0,0),1.2),.4,.6); b.mix(qm,cc); b.mix(qm*(1-st(D2-D,.006,.014)),C[2]); b.hatch(qm*st(b.x*.6+b.y,-.2,.7)*.6,-38,C[1],.022,.32,.9,1); b.mix(np.clip(b.edge(q.astype(np.float32),.013,.4),0,1),INK); 
    m=b.soft(R-rim); b.shape(m,'#4a4656',.013); b.mix(m*b.soft(-(b.x*.6+b.y*.8)-.45),'#8a86a0'); b.hatch(m*.8,38,INK,.022,.34,.9,1)
def nrg1(b): b.mix(b.x*0+1,'#141020')
nrg2=nrg3=nrg4=nrg1
def pen(b,k):   # what the pen adds over the painted stone: growth lines in every ring, light struck off the crystal
    z=np.load(P+f'geo-{k}.npz'); W=b.W; h=b.h; n=z['u'].shape[0]; f=h*2/n; A=np.float32([[f,0,W/2-h+f/2],[0,f,W/2-h+f/2]]); g=lambda a,i=cv2.INTER_CUBIC:cv2.warpAffine(a.astype(np.float32),A,(W,W),flags=i,borderMode=cv2.BORDER_REPLICATE)
    u=g(z['u']); q=g(z['q'],1); lip=g(z['lip'],1); bi=g(np.where(z['bi']==99,-5,z['bi']),0); di=g(z['di']); on=(bi>=0)*(1-lip); E=np.array([0,.055,.115,.20,.255,.345,.41,.445,.52,.60,.665,.70,.78,.855,.90,.955,1.01]); j=np.clip(np.round(bi).astype(int),0,15); t=np.clip((u-E[j])/(E[j+1]-E[j]),0,1); wd=E[j+1]-E[j]; N1=b.n(.09); N2=b.n(.20)
    gu=np.maximum(np.hypot(*np.gradient(cv2.GaussianBlur(u,(0,0),1.5)))*h,.2)   # u per unit, so lines keep one weight
    lines=np.zeros_like(u)
    for c in(.16,.33,.52,.70,.86): dd=np.abs(t-c-.05*N1)*wd/gu; lines=np.maximum(lines,(1-st(dd,.0016+.0014*np.clip(N2,-.8,1.5),.0042+.0014*np.clip(N2,-.8,1.5)))*st(b.n(.05)+.6*b.n(.14),-.5+.5*abs(c-.5),.2)*(wd/gu>.018))
    b.mix(lines*on,INK,.88); dd=np.abs(t-.08)*wd/gu; b.mix((1-st(dd,.002,.0045))*on*st(N1,-.2,.4)*st(-(b.x*.6+b.y*.8),-.35,.25),'#ffffff',.75)
    b.mix(st(b.n(.004),2.15,2.6)*on*st(N2,-.2,.8),INK,.8); sh=st(b.x*.55+b.y*.83,.25,.95)*on; b.hatch(sh*.8,-52,INK,.017,.34,.8,1)
    glow=cv2.GaussianBlur(q,(0,0),.045*h); b.c=1-(1-b.c)*(1-(np.clip(glow-.0,0,1)*on*.42)[...,None]*hx({'1':'#ff4a40','2':'#30b0ff','3':'#40f0a0','4':'#ffa820'}[k]))
    r=np.random.RandomState(int(k)+2); ys,xs=np.nonzero((di>.045)&(q>.9)); 
    for i in r.choice(len(xs),7,replace=False):
        x,y=(xs[i]-W/2)/h,(ys[i]-W/2)/h; s=r.uniform(.022,.052); X,Y=np.abs(b.x-x),np.abs(b.y-y); st_=np.maximum(b.soft(.0045*(1-X/s/1.0)-Y)*(X<s),b.soft(.0045*(1-Y/s/1.3)-X)*(Y<s*1.3)); st_=np.maximum(st_,b.soft(.0085-np.hypot(b.x-x,b.y-y))); b.mix(st_,'#ffffff')
nr9=nr1
for _k in(1,2,3,4,5,6,9):
    for _i in(1,2,3,4): globals()[f'nr{_k}{_i}']=globals()[f'nr{_k}']
RMP=[hx(c) for c in ('#04204c','#0b4c9c','#1a8ce0','#62d4ff','#e4fcff')]
def holo(c): v=np.clip((c*np.float32([.30,.50,.35])).sum(-1)*1.02-.06,0,1)*4; i=np.clip(v.astype(int),0,3); f=st((v-i)[...,None],.3,.7); R_=np.stack(RMP).astype(np.float32); return R_[i]*(1-f)+R_[i+1]*f
def nr8(b):   # firelight on a hall's painted boards
    R=np.hypot(b.x,b.y); b.mix(b.x*0+1,'#3c0c1c'); 
    for q,co in((1.02,'#7a1424'),(.78,'#b8282c'),(.52,'#e0482c')): b.mix(b.soft(q+.03*b.n(.12)-R),co)
    b.hatch(np.clip(R-.35,0,.7)*.8,-38,'#1c0410',.024,.36,.95); a=np.arctan2(b.y,b.x)
    for q,w in((.93,.012),(.80,.010)): b.mix(b.soft(w-np.abs(R-q)),'#ffb838')
    z=np.abs(((a/(2*np.pi))*36)%1-.5)*2; b.mix(b.soft(.014-np.abs(R-.835-.06*z)),'#ffb838')
for _i in(1,2,3,4): globals()[f'nr8{_i}']=nr8
nmp6=nmp1; nmp4=nmp1; nmp5=nmp1
ICO=['attack','defense_silver','initiative']; IC='../../src/lib/cards/images/'
def sink(b,x,y,r,i,a=0):   # a plaque that is itself a downward arrow, dripping, with the game's own symbol on it
    c,q=np.cos(a),np.sin(a); G=lambda P:[(x+r*(u*c-v*q),y+r*(u*q+v*c)) for u,v in P]
    P_=[(-.70,-1.0),(.70,-1.0),(.70,.12),(1.10,.12),(0,1.12),(-1.10,.12),(-.70,.12)]; m=b.poly(G(P_)); d=cv2.distanceTransform((m<.5).astype(np.uint8),cv2.DIST_L2,5)/b.h; b.mix(b.soft(.050-d),'#fffaf0'); b.mix(b.soft(.030-d),INK); b.mix(m,'#2fc824')
    b.mix(m*b.soft(-(b.x-x)*.8-(b.y-y)*.25-r*.42),'#b4ff60'); m2=b.poly(G([(-.53,-.83),(.53,-.83),(.53,.10),(-.53,.10)])); b.shape(m2,'#0a3020',.007)
    o=Image.open(IC+ICO[i]+'.png').convert('RGBA'); k=(1.14 if i==0 else .98)*r*b.h/max(o.size); o=o.resize((max(1,round(o.width*k)),max(1,round(o.height*k))),Image.LANCZOS); o=np.asarray(o).astype(np.float32)/255; X,Y=round(b.W/2+x*b.h-o.shape[1]/2),round(b.W/2+(y-r*.37)*b.h-o.shape[0]/2)
    rgb=np.clip(o[...,:3]*1.25+(.06 if i!=2 else .30),0,1); z=b.c[Y:Y+o.shape[0],X:X+o.shape[1]]; al=o[...,3:]; b.c[Y:Y+o.shape[0],X:X+o.shape[1]]=z*(1-al)+rgb*al
OVER=dict(nmp4=[(-.50,.46,.26,0,0),(0,.63,.27,1,0),(.50,.46,.26,2,0)],nmp5=[(-.44,-.52,.24,0,0),(-.62,.01,.24,1,0),(-.44,.54,.24,2,0)])
FIT=dict(nr51=(.90,0,.02),nr52=(.96,0,.02),nr53=(.94,0,.03),nr54=(.95,0,.02),nr61=(1.02,0,.16),nr62=(1.0,0,.10),nr63=(1.02,-.02,.20),nr64=(1.02,0,.18),nmp6=(.93,.02,.0),nmp4=(.80,-.02,-.20),nmp5=(.88,.23,-.03),nmb4=(1,0,0),nmb5=(1.18,.02,-.06),nmb6=(.96,-.02,.01),nmb7=(.98,0,0),nmp1=(.93,.02,.0),nmp2=(.86,-.03,.0),nmp3=(.98,0,0),nmb1=(.98,0,.02),nmb2=(.93,.0,-.02),nmb3=(.95,.02,-.01))
if __name__=='__main__':
    for s in sys.argv[1:]:
        if s[:3]=='nr7': b=B(int(sys.argv[-1]) if sys.argv[-1].isdigit() and len(sys.argv[-1])>2 else 1000,31,'#000000'); agate(b,s[3]); b.fr('#0a0618',.90,1.12,.4); W=b.W; o=b.c; ed=st(np.hypot(b.x,b.y),.972,.985)[...,None]; o=o*(1-ed)+INK*ed; al=1-st(np.hypot(b.x,b.y),.992,1.0); h=int(b.h)+1; Image.fromarray((np.dstack([np.clip(o,0,1),al])[W//2-h:W//2+h,W//2-h:W//2+h]*255+.5).astype(np.uint8)).save(P+f'mark-{s}.png'); continue
        if s.isdigit(): continue
        z=np.load(P+f'lay-{dict(nmp5="nmp4").get(s,s)}.npz'); c,a=z['c'],z['a']; H,W=a.shape; S=W/1000; h=70/176*W; sp=s[:3]=='nr4'; c=holo(c) if sp else c; KL,IN=(hx('#7ae0ff'),hx('#04142e')) if sp else (hx('#dff6ff'),INK) if s[:3]=='nr1' else (hx('#fffaf0'),INK); k,dx,dy=FIT.get(s,(1,0,0)); A=np.float32([[k,0,W/2*(1-k)+dx*h],[0,k,H/2*(1-k)+dy*h]]); c,a=[cv2.warpAffine(q,A,(W,H),flags=cv2.INTER_AREA) for q in(c,a)]
        d=cv2.GaussianBlur(cv2.distanceTransform((a<.5).astype(np.uint8),cv2.DIST_L2,5)/S,(0,0),max(.3,S)); q1=1-st(d,9,10.5); q2=1-st(d,5,6.2); o=np.zeros_like(c)+KL; o=o*(1-q2[...,None])+IN*q2[...,None]; o=o*(1-a[...,None])+c*a[...,None]; q1=np.maximum(q1,a)
        b=B(W,31,'#000000'); globals()[s](b); b.fr('#0a0618',.82,1.12,.55); g=b.c
        if sp: gl=cv2.GaussianBlur(a.astype(np.float32),(0,0),34*S)[...,None]*.75; g=1-(1-g)*(1-gl*hx('#2a9cff'))
        y=np.arange(H)
        o=g*(1-q1[...,None])+o*q1[...,None]; 
        if s[:3]=='nrg': b.c=o; pen(b,s[3]); o=b.c
        if s[:3]=='nr6': b.c=o; front6(b); o=b.c
        if s in OVER: b.c=o; [sink(b,*q[:4],q[4]) for q in OVER[s]]; o=b.c
        ed=st(np.hypot(b.x,b.y),.972,.985)[...,None]; o=o*(1-ed)+INK*ed; al=1-st(np.hypot(b.x,b.y),.992,1.0); h=int(h)+1; m=np.dstack([np.clip(o,0,1),al])[H//2-h:H//2+h,W//2-h:W//2+h]
        Image.fromarray((m*255+.5).astype(np.uint8)).save(P+f'mark-{s}.png'); Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).save(P+f'mfull-{s}.png')
