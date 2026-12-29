from xin import *
KEY=(-4.5,-3.6,6.2)
def go(g):
    O=shell(g,R=.80)+straps(g,3,.80)+collar(g,(0,0,.74),(0,0,1),.34)
    for a in (-150,-90,-30):   # slots in the shell, hissing
        t=math.radians(a); d=V((math.cos(t),math.sin(t),.50)).normalized(); T=along(d*.77,d); O+=[lathe('v',[(0,.15),(.07,.15),(.09,.10)],g['brass'],8,.5,T),lathe('vh',[(.05,.10),(.092,.10)],g['shadow'],8,.5,T)]
    group(O,M.Translation((.05,-.1,.0))@M.Rotation(math.radians(13),4,'Y')@M.Rotation(math.radians(8),4,'X'))
    for i,b in enumerate(((-1.22,1.1,.55,.50),(1.25,1.1,.50,.50),(-.92,1.3,1.22,.46),(1.05,1.3,1.16,.48),(-.55,1.4,1.75,.44),(.95,1.4,1.72,.42))): billow(g,*b,seed=20+i,mt='fog2',n=26)
    # out of the neck, swelling as it climbs
    for i,b in enumerate(((.20,-.12,1.06,.17),(.28,-.12,1.32,.27),(.10,-.05,1.68,.40),(-.30,.0,2.02,.42),(.50,.1,2.0,.38))): billow(g,*b,seed=40+i,n=20)
    # rolling round the pot and over the ground
    for i,b in enumerate(((-1.22,-.3,.06,.42),(1.28,-.3,.02,.42),(-.98,-.8,-.36,.46),(1.08,-.8,-.38,.46),(-.50,-1.15,-.60,.40),(.64,-1.15,-.60,.40),(.07,-1.35,-.66,.38),(-1.2,-1.2,-.90,.48),(1.25,-1.2,-.90,.48),(-.4,-1.5,-1.08,.46),(.48,-1.5,-1.08,.46))): billow(g,*b,seed=60+i,n=24)
    # hissing out of the slots, each jet swelling as it goes
    for i,b in enumerate(((-.62,-.72,.36,.10),(-.80,-.80,.46,.15),(-1.05,-.85,.62,.22),(-1.36,-.85,.86,.32),(.82,-.66,.30,.10),(1.02,-.72,.40,.15),(1.26,-.78,.56,.22),(1.52,-.8,.80,.30),(.16,-1.0,.20,.10),(.24,-1.12,.12,.15),(.38,-1.25,.0,.21))): billow(g,*b,seed=90+i,n=14)
    camera((0,-7.6,3.0),(0,0,.46),(0,0,1),4.0)
