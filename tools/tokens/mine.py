from tur import *
from model import mats,flame,cone
def mm():
    g=mats(); t=tmats(); g.update({k:v for k,v in t.items() if k not in g}); g['lacq']=mat('lacq','#d3222b'); g['rope']=mat('rope','#c79a5e'); g['gold']=mat('gold','#f0b23c',col2='#c47a1c',axis=2,a0=-.8,a1=.8); g['bronze']=mat('bronze','#6fae98',col2='#c08a34',axis=1,a0=-.05,a1=.62); g['grass']=mat('grass','#4fae3a'); g['dirt']=mat('dirt','#7a4a2c'); g['shade']=mat('shade','#d8b98c'); g['paint']=mat('paint','#fff1d6'); g['plank']=mat('plank','#b5673a'); g['plank2']=mat('plank2','#9a5230'); g['shell']=mat('shell','#4a5168'); return g
def fuse(g,pts,r=.075,seed=3,big=1.0):
    """a twisted rope with a spitting end"""
    P=spline(pts,60); O=[]
    for ph in (0,2.1,4.2):
        Q=[]; 
        for i,p in enumerate(P[::2]): t=(P[min(2*i+2,60)]-P[max(2*i-2,0)]).normalized(); a=t.orthogonal().normalized(); b=t.cross(a); w=ph+i*.62; Q.append(p+(a*math.cos(w)+b*math.sin(w))*r*.55)
        O.append(tube('rope',Q,[r*.62]*2,g['rope'],n=90,seg=10))
    e=P[-1]; d=(P[-1]-P[-6]).normalized(); O.append(flame(g,[e-d*.05,e+d*.12*big,e+d*.26*big],[.10*big,.13*big,.04*big],seed=seed,licks=16,ln=.34*big,curl=.4)); return O
def collar(g,p,d,r=.26):
    T=along(p,d); O=[lathe('nk',[(-.05,r*1.15),(.10,r*1.15),(.10,r*.8),(.30,r*.72),(.30,r*.95),(.40,r*.95),(.42,r*.6)],g['iron'],8,.5,T),lathe('rd',[(-.03,r*1.42),(.13,r*1.42),(.15,r*1.2)],g['lacq'],8,.5,T)]
    for k in range(8):   # square fretwork
        a=2*math.pi*k/8
        for (u,v,w,h) in ((0,.105,.11,.022),(-.05,.055,.022,.11),(.0,.02,.10,.022),(.025,.065,.055,.02)): o=rbox('fret',(0,0,0),(.03,w,h),g['gold'],bev=.006); o.matrix_world=T@M.Rotation(a,4,'Z')@M.Translation((r*1.33,u,v-.01)); O.append(o)
    return O
