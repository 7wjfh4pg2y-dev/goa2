"""the aged watch, flat on, to be wound into the pit"""
from gwatch import *
KEY=(-2.6,-7.4,3.4)
def go(g):
    gm(g); case_(g); dial(g,skip=(2,7)); r=random.Random(5)
    roman(g,'II',TAU*(2.25/12),.70,.255,-.05)
    for a0 in(.4,1.5,2.5,3.6,4.4,5.5):
        P=[]; a=a0; q=.45
        while q<1.02: P.append(C(a,q,-.05)); q+=.09; a+=r.uniform(-.13,.13)
        tube('ik',P,[.004,.018,.014],g['inkz'],n=30,seg=6)
        if len(P)>4: b=P[3]; tube('ik',[b,b+C(a0+1.2,.10),b+C(a0+.8,.22)],[.012,.009,.003],g['inkz'],n=10,seg=6)
    crown(g); camera((0,-8,0),(0,0,0),(0,0,1),5.35)
