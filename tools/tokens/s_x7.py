"""version 1: the blocky fist, put right: true joints, a palm, a thumb with muscle behind it"""
from hand import *
KEY=(-4.3,-4.8,4.7)
def go(g):
    ground(g); S=[]; T=place((.02,.05,.10),(2,5,-14))@M.Scale(1.02,4)
    def F(m,s,seed,mt,ax=2,cham=.42,cells=((.40,.010,.013),),strata=0,ch=10,flakes=4,fr=(.12,.22)):
        bm=joint(s,seed,ax,cham,ch); fine(bm,.028); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=obj('st',bm,g[mt],False); carve(o,None,None,cells,seam=.014,seed=seed,strata=strata,grit=.002,flakes=flakes,fr=fr); tidy(o,1); o.matrix_world=T@m; S.append(o); return o
    def bone(a,b,w,d,seed,mt,over=.06,**k): return F(frame(a,b),(w,d,(b-a).length/2+over),seed,mt,**k)
    # palm, and the two pads at its heel
    F(place((0,.24,.92)),(.78,.24,.50),1,'slateb'); F(place((.0,.06,.62)),(.60,.28,.36),2,'slateb'); F(place((-.46,-.10,.42),(6,8,0)),(.27,.28,.36),3,'slate',cham=.6); 
    for i in range(4):
        P=finger(i); w=.198*FS[i]; mid=P[0].lerp(P[1],.30)
        bone(mid,P[1],w*1.02,.19,10+i,'slate',.10,cham=.5); bone(P[1]+V((0,-.02,-.05)),P[2],w,.185,20+i,'slate',.05,cham=.5); bone(P[2]+V((0,.03,-.02)),P[3],w*.92,.155,30+i,'slateb',.04,cham=.55)
    F(frame(THUMB[0],THUMB[1],(.6,-.8,0)),(.30,.27,.42),40,'slate',cham=.55); F(frame(THUMB[1]+V((.02,.0,.0)),THUMB[2],(0,0,1)),(.225,.235,.34),41,'slate',cham=.5); F(frame(THUMB[2],THUMB[3],(0,0,1)),(.205,.19,.36),42,'slate',cham=.55)
    nail(g,T,(-.03,-1.075,.925),(0,-1,.10),(-1,0,0),.115,.135,'slateb')
    F(place((0,.08,.10)),(.44,.34,.26),44,'slateb'); F(place((-.02,.08,-.48)),(.54,.42,.48),45,'slate',cham=.5,strata=.15)
    cuff(g,T,-.10,.57,.46)
    for k,(a,b,w) in enumerate((((-.14,1.58),(-.24,1.02),.030),((.02,.66),(.10,.06),.034),((.70,.92),(.56,.24),.034),((.62,1.52),(.56,1.08),.026))): fissure(g,S,a,b,w,k+3)
    clods(g,15,7,1.0,.72,s=(.18,.36)); rubble(g,12,3,('slate','slateb'),(.95,1.35),s=(.07,.17))
    flying(g,[(-1.17,1.02,.08),(-1.20,.48,.07),(1.20,.98,.08),(1.19,.42,.07),(-1.16,.76,.045),(1.20,.70,.045)],5,('slate','slateb'))
    mossy(g,-.44,-.66,.70,.24,3,.26); tufts(g,[(-1.2,-1.1,1.2),(1.12,-1.1,1.2),(.40,-1.45,.8)],4)
    camera((0,-7.8,1.7),(.02,0,.70),(0,0,1),4.0)
