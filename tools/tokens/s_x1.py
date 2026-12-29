"""a hand of living stone, closed, up through the ground; Mrak's gold still on the wrist"""
from carve import *
KEY=(-5.2,-3.4,4.4)
def go(g):
    ground(g); S=[]; T=place((.04,.05,.12),(3,8,-11))
    def F(c,s,rot,seed,mt,ax=2,cham=.42,cells=((.42,.010,.0),(.16,.003,.0)),strata=0):
        bm=joint(s,seed,ax,cham); fine(bm); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=obj('st',bm,g[mt],False); carve(o,None,None,cells,seed=seed,strata=strata,grit=.002); o.matrix_world=T@place(c,rot); S.append(o)
    # back of the hand, palm
    F((.0,.26,1.12),(.74,.26,.44),(0,0,0),1,'slateb'); F((-.02,.02,.60),(.62,.36,.34),(0,0,0),2,'slateb')
    # fingers: the knuckle stands up, the bone hangs from it, the tip folds back under
    for i,(x,h,l,w,tw) in enumerate(((-.70,-.10,.29,.190,8),(-.245,.05,.35,.222,3),(.235,.08,.36,.226,-3),(.70,-.05,.32,.215,-8))):
        F((x,-.20,1.56+h),(w*1.03,.30,.21),(26,tw,0),10+i,'slate',1,.5); F((x*.97,-.52,1.18+h),(w,.18,l),(-4,tw,0),20+i,'slate'); F((x*.92,-.40,.74+h),(w*.9,.24,.15),(24,tw,0),30+i,'slateb',1)
    # thumb: up from the heel, over the first two fingers
    F((.60,-.44,.40),(.26,.26,.36),(0,-28,0),41,'slate'); F((.26,-.80,.74),(.40,.22,.215),(0,22,8),42,'slate',0); F((-.30,-.86,.91),(.29,.18,.185),(0,10,-4),43,'slate',0)
    # wrist, forearm
    F((0,.05,.14),(.46,.38,.28),(0,0,0),44,'slateb'); F((-.02,.05,-.42),(.60,.48,.46),(0,0,0),45,'slate',cham=.5,strata=.16)
    # the cuff
    c=[(math.cos(t)*.63,.05+math.sin(t)*.52,0) for t in [2*math.pi*i/36 for i in range(37)]]
    for z,r in ((.0,.075),(-.20,.075)): b=tube('cuff',[(x,y,z) for x,y,_ in c],[r]*37,g['au'],n=90,seg=10); b.matrix_world=T
    b=tube('cuff',[(x*.985,y*.985,-.10) for x,y,_ in c],[.085]*37,g['aud'],n=90,seg=8); b.matrix_world=T
    for k in range(9): t=math.radians(-172+k*20.5); bm=bmesh.new(); ell(bm,(math.cos(t)*.70,.05+math.sin(t)*.59,-.10),(.055,.055,.055)); b=obj('stud',bm,g['au']); b.matrix_world=T
    clods(g,15,7,1.02,.72,s=(.18,.36)); rubble(g,9,3,('slate','slateb'),(1.1,1.6),s=(.09,.19))
    flying(g,[(-1.27,.92,.10),(-1.30,.50,.07),(1.30,.98,.10),(1.27,.55,.07),(-1.02,1.86,.07),(-1.24,1.30,.055)],5,('slate','slateb'))
    for q,w in (([(-.36,1.08),(-.20,1.26),(-.32,1.44),(-.16,1.60)],.044),([(-.20,1.26),(-.06,1.20)],.028),([(.50,.62),(.36,.72),(.42,.86),(.28,.94)],.036),([(.86,1.02),(.76,1.20),(.88,1.36)],.034),([(-.46,.34),(-.32,.52),(-.42,.66)],.034)): vein(g,S,q,w)
    mossy(g,-.66,-.55,1.72,.24,3,.34); mossy(g,.62,-.80,.06,.24,8,.24)
    tufts(g,[(-1.2,-1.1,1.2),(1.12,-1.1,1.2),(.40,-1.45,.8)],4)
    camera((0,-7.8,1.7),(.02,0,.74),(0,0,1),4.0)
