"""a flat painted picture on the sign: smooth blobs of paint, cut from a raster and laid down as thin faces"""
import cv2,numpy as np; from lib import *
from mathutils.geometry import tessellate_polygon
K=900; W_,H_=int(2.0*K),int(2.0*K); X0,Z1=-1.0,1.35
px=lambda x,z:(int(round((x-X0)*K*16)),int(round((Z1-z)*K*16)))
def new(): return np.zeros((H_,W_),np.uint8)
def ellp(m,x,z,rx,rz,rot=0,v=255): cv2.ellipse(m,px(x,z),(int(rx*K*16),int(rz*K*16)),-rot,0,360,v,-1,cv2.LINE_AA,4); return m
def poly(m,pts,v=255): cv2.fillPoly(m,[np.array([px(x,z) for x,z in pts],np.int32)],v,cv2.LINE_AA,4); return m
def stroke(m,pts,w0,w1=None,v=255):
    w1=w0 if w1 is None else w1; P=spline([(x,0,z) for x,z in pts],60)
    for i,p in enumerate(P): f=i/60; w=(w0+(w1-w0)*f); ellp(m,p.x,p.z,w,w,0,v)
    return m
def melt(m,s=.014): return ((cv2.GaussianBlur(m,(0,0),s*K)>127)*255).astype(np.uint8)
def lay(m,mt,y,name):
    O=[]; cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    for c in cs:
        if cv2.contourArea(c)<60: continue
        c=cv2.approxPolyDP(c,1.0,True)[:,0]; V3=[V(((X0+a/K)*1.05,.235+(Z1-b/K-.235)*.91,0)) for a,b in c]; bm=bmesh.new(); vs=[bm.verts.new((v.x,y,v.y)) for v in V3]
        for t in tessellate_polygon([V3]):
            try: f=bm.faces.new([vs[i] for i in t])
            except ValueError: continue
            f.normal_update()
            if f.normal.y>0: f.normal_flip()
        O.append(obj(name,bm,mt,False))
    return O
def cloud(puffs,extra=None,soft=.014):
    m=new(); l=new()
    for x,z,r,*q in puffs: ellp(m,x,z,r,q[0] if q else r)
    if extra: extra(m)
    m=melt(m,soft)
    for x,z,r,*q in puffs: rz=q[0] if q else r; ellp(l,x-.028,z+.032,r*.93,rz*.93)
    if extra: e=new(); extra(e); M_=np.float32([[1,0,-.030*K],[0,1,-.012*K]]); l=np.maximum(l,cv2.erode(cv2.warpAffine(e,M_,(W_,H_)),np.ones((int(.03*K),)*2,np.uint8)))
    return m,cv2.bitwise_and(melt(l,soft*.7),cv2.erode(m,np.ones((3,3),np.uint8)))
FOOT=[(0,-.35,.30,.075),(-.27,-.32,.13,.095),(.27,-.32,.13,.095),(-.46,-.35,.10,.065),(.46,-.35,.10,.065),(-.10,-.30,.13,.08),(.12,-.30,.13,.08)]
def skull(v):
    d=new()
    if v=='A':      # poison label: notches of dark for teeth, jaw melts into the stem
        head=[(0,.60,.36,.29),(-.36,.56,.24),(.36,.56,.24),(-.22,.73,.19,.17),(.24,.73,.19,.17),(0,.78,.20,.15),(-.47,.42,.15),(.47,.42,.15),(-.24,.33,.15,.12),(.24,.33,.15,.12)]
        def ex(m): poly(m,[(-.235,.36),(-.215,.13),(-.19,.085),(.19,.085),(.215,.13),(.235,.36)]); poly(m,[(-.115,.12),(-.085,-.05),(-.13,-.26),(-.24,-.36),(.24,-.36),(.13,-.26),(.085,-.05),(.115,.12)])
        for q in (1,-1): ellp(d,q*.225,.475,.150,.165,q*14); ellp(d,q*.036,.285,.030,.058,-q*20)
        for x,h in ((-.115,.105),(0,.125),(.115,.105)): poly(d,[(x-.017,.075),(x-.011,.085+h),(x+.011,.085+h),(x+.017,.075)])
        d=melt(d,.007)
    elif v=='B':    # the howl: long hollow eyes, a mouth torn open down the stem
        head=[(0,.62,.36,.27),(-.36,.60,.22),(.36,.60,.22),(-.20,.75,.19,.16),(.22,.75,.19,.16),(0,.79,.19,.13),(-.44,.45,.15),(.44,.45,.15),(-.30,.30,.15),(.30,.30,.15)]
        def ex(m): poly(m,[(-.34,.40),(-.30,.14),(-.22,-.06),(-.14,-.16),(-.15,-.27),(-.24,-.36),(.24,-.36),(.15,-.27),(.14,-.16),(.22,-.06),(.30,.14),(.34,.40)])
        for q in (1,-1): ellp(d,q*.215,.525,.115,.170,q*20); ellp(d,q*.032,.335,.024,.050,-q*18)
        ellp(d,0,.105,.135,.165); poly(d,[(-.135,.10),(-.155,.16),(-.12,.225),(.12,.225),(.155,.16),(.135,.10)]); d=melt(d,.012)
    else:           # the troublemaker: one big eye, one squint, a crescent smirk
        head=[(0,.58,.38,.29),(-.38,.54,.24),(.38,.54,.24),(-.24,.72,.20,.17),(.22,.73,.20,.17),(0,.78,.20,.14),(-.48,.38,.16),(.48,.38,.16),(-.28,.24,.19,.16),(.28,.24,.19,.16),(0,.18,.26,.16)]
        def ex(m): poly(m,[(-.17,.10),(-.095,-.08),(-.13,-.26),(-.24,-.36),(.24,-.36),(.13,-.26),(.095,-.08),(.17,.10)])
        ellp(d,-.215,.500,.165,.175,-10); ellp(d,.235,.505,.135,.120,22); poly(d,[(.02,.60),(.12,.565),(.42,.68),(.42,.80),(.02,.80)],0)
        for q in (1,-1): ellp(d,q*.034,.310,.027,.050,-q*20)
        up=[(x,.185+1.05*x*x+.10*x) for x in [-.33+.66*k/20 for k in range(21)]]; lo=[(x,.045+2.25*x*x+.10*x) for x in [-.33+.66*k/20 for k in range(21)]]; lo=[(x,min(z,.185+1.05*x*x+.10*x)) for x,z in lo]; poly(d,up+lo[::-1]); stroke(d,[(-.345,.34),(-.325,.265),(-.285,.225)],.013,.018); stroke(d,[(.375,.39),(.345,.325),(.295,.29)],.013,.018); d=melt(d,.009)
    m,l=cloud(head+FOOT,ex)
    # smoke: a ring rolling round the stem, curls where the puffs turn over
    r=new(); z0={'A':-.13,'B':-.20,'C':-.13}[v]; w={'A':.34,'B':.36,'C':.34}[v]
    stroke(r,[(w*math.cos(t),z0+.060*math.sin(t)) for t in [math.radians(140+260*k/16) for k in range(17)]],.034)
    c=new()
    for x,z,q in (): 
        s_=.075 if z>0 else .042; stroke(c,[(x+q*s_*math.cos(t)*(1-.45*i/9),z+s_*math.sin(t)*(1-.45*i/9)) for i,t in enumerate([math.radians(110-250*i/9) for i in range(10)])],.0095,.004)
    c=cv2.bitwise_and(c,cv2.erode(m,np.ones((int(.02*K),)*2,np.uint8)))
    return m,l,d,r,c
