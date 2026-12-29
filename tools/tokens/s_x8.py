"""version 2: drawn again from nothing: a living hand modelled whole, then dressed with a chisel, seen from the thumb side"""
from hand import *
KEY=(-4.9,-4.3,4.9)
def chain(P,R,n=9):
    E=[]
    for k in range(len(P)-1):
        for i in range(n+(k==len(P)-2)): f=i/n; p=P[k].lerp(P[k+1],f); bulge=1-.10*math.sin(math.pi*f); r=(R[k]*(1-f)+R[k+1]*f)*bulge; E.append((tuple(p),(r,r,r)))
    return E
def go(g):
    ground(g); S=[]; T=place((-.10,.05,.10),(-2,7,-40))@M.Scale(.96,4)
    def H(E,seed,mt='slate',size=.23,amt=1.0,vox=.018,smooth=5,cells=((.60,.003,.014),),flakes=3,strata=0,folds=()):
        o=blob('st',E,g[mt],vox=vox,smooth=smooth); apply_(o); facet(o,size,amt,seed); tidy(o,1); carve(o,None,None,cells,seam=.014,seed=seed,grit=.002,flakes=flakes,fr=(.10,.18),strata=strata); tidy(o,1); o.matrix_world=T; S.append(o); return o
    # the hand itself: palm, heel, back with its tendons, wrist, forearm
    E=[((0,.26,.95),(.80,.26,.62)),((0,.12,.55),(.66,.34,.45)),((-.46,-.06,.46),(.28,.32,.46)),((.44,-.06,.44),(.36,.36,.46),(0,24,0))]
    E+=chain([V((0,.08,.30)),V((0,.08,-.10)),V((-.02,.08,-.55)),V((-.02,.08,-1.0))],[.46,.42,.50,.58],6)
    for i in range(4): E+=chain([V((FX[i]*.72,.44,.45)),V((FX[i],.46,ZM[i]-.05))],[.10,.17],6)
    H(E,1,'slate',.27,flakes=6)
    for i in range(4):
        P=finger(i); s=FS[i]; H(chain([P[0].lerp(P[1],.0)]+P[1:],[.225*s,.225*s,.190*s,.150*s]),10+i,size=.20,folds=[(P[1]+V((0,-.20*s,.02+k)),(P[2]-P[1]).normalized(),.045,.026,.24) for k in (.0,)]+[(P[2]+V((0,-.17*s,.04)),(P[2]-P[1]).normalized(),.045,.026,.24)])
    H(chain(THUMB,[.30,.255,.235,.165])+[((.02,-.90,.91),(.20,.165,.19))],20,size=.19,folds=[(THUMB[2]+V((dx,-.22,.03)),(THUMB[3]-THUMB[2]).normalized(),.045,.028,.26) for dx in (.0,)])
    nail(g,T,(-.09,-1.095,.945),(-.12,-1,.24),(-1,0,0),.092,.118,'slateb')
    cuff(g,T,-.16,.56,.53,cy=.08)
    for k,(a,b,w) in enumerate((((-.04,1.74),(-.08,1.16),.030),((-.36,.78),(-.10,.08),.034),((.72,1.34),(.60,.58),.036),((-.72,1.52),(-.62,1.10),.022))): fissure(g,S,a,b,w,k+3)
    mossy(g,.62,-.42,1.66,.34,3,.34)
    for q,w in (([(-.86,1.44),(-.74,1.40),(-.63,1.45)],.016),([(-.55,1.58),(-.42,1.54),(-.31,1.60)],.018),([(-.14,1.75),(-.02,1.72),(.09,1.77)],.018),([(.20,1.46),(.33,1.42),(.44,1.47)],.018),([(-.10,1.12),(-.06,.98),(-.12,.86)],.018),([(.02,1.12),(.06,1.0),(.02,.88)],.016)): vein(g,S,q,w,mt='dark')
    clods(g,15,7,1.0,.72,s=(.18,.36)); rubble(g,12,3,('slate','slateb'),(.95,1.35),s=(.07,.17))
    flying(g,[(-1.14,1.10,.09),(-1.21,.62,.05),(-1.05,.22,.075),(1.19,.86,.055),(1.10,.44,.095),(1.24,.16,.045)],5,('slate','slateb'))
    tufts(g,[(-1.2,-1.1,1.2),(1.12,-1.1,1.2),(.40,-1.45,.8)],4)
    camera((0,-7.8,1.7),(.02,0,.70),(0,0,1),4.0)
