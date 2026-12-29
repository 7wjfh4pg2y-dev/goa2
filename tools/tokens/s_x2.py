"""an old boulder with a sword left in it, like the one in Mrak's back"""
from rocks import *
KEY=(-4.2,-4.2,6)
def go(g):
    ground(g); S=[boulder(g,(-.05,.1,.24),(1.34,.95,.86),7,'warm',(0,-6,10),15,(.70,.98),22,(.05,.16))]
    boulder(g,(-1.05,-.30,-.22),(.52,.45,.40),9,'warm'); boulder(g,(1.08,-.35,-.25),(.48,.42,.36),12,'warm',(0,20,0))
    T=place((.10,-.05,.88),(8,13,-14)); O=[]
    bm=bmesh.new(); q=[(-.13,0),(0,-.045),(.13,0),(0,.045)]; a=[bm.verts.new((x,y,-.3)) for x,y in q]; b=[bm.verts.new((x*.96,y,.74)) for x,y in q]; [bm.faces.new((a[i],a[(i+1)%4],b[(i+1)%4],b[i])) for i in range(4)]; bm.faces.new(a); bm.faces.new(b); O.append(obj('blade',bm,g['steel'],False))
    for s in (1,-1): O.append(tube('gd',[(0,0,.76),(s*.20,0,.77),(s*.36,0,.88)],[.075,.06,.075],g['brass'],n=16))
    O.append(tube('grip',[(0,0,.78),(0,0,.98),(0,0,1.16)],[.06,.07,.055],g['wood'],n=16)); bm=bmesh.new(); ell(bm,(0,0,1.22),(.105,.09,.105)); O.append(obj('pom',bm,g['brass'])); group(O,T@M.Scale(1.10,4))
    vein(g,S,[(.16,1.02),(.06,.78),(.22,.58),(.10,.34),(.26,.12),(.16,-.10)],.036,mt='dark'); vein(g,S,[(.22,.58),(.44,.46),(.50,.26)],.024,mt='dark'); vein(g,S,[(.10,.34),(-.16,.22),(-.22,.02)],.024,mt='dark')
    mossy(g,-.62,-.48,.98,.62,3,.42); mossy(g,-1.05,-.36,.62,.34,5,.34); mossy(g,.82,-.42,.78,.34,8,.36)
    tufts(g,[(-1.2,-1.1,1.2),(-.35,-1.35,1.0),(.75,-1.2,1.2),(1.35,-1.0,1.0)],4); rubble(g,7,8,('warm',),(1.1,1.5))
    camera((0,-7.8,2.2),(.02,0,.80),(0,0,1),4.5)
