from six import *
KEY=(-3.8,-4.4,7)
def go(g):   # the printed token, redrawn: from above, a great round crown over roots like arms
    blob('turf',[((x,y,-1.0),(1.0,1.0,.42)) for x in (-1.6,-.6,.4,1.4) for y in (-1.6,-.6,.4,1.4)],g['clay'],vox=.06,smooth=4); grass(g,130,3,x=(-2.2,2.2),y=(-2.4,.4),z=lambda x,y:-.58,h=(.14,.30),lean=.1,w0=.036)
    L=bundle([(0,-.1,-.6),(.04,-.05,.1),(0,.1,.8)],[.50,.40,.36],6,.62,1); roots(L,(0,-.2,0),((-172,1.75,.20),(-140,1.8,.26),(-112,1.75,.24),(-82,1.85,.28),(-52,1.75,.24),(-22,1.8,.22),(6,1.6,.2)),.21,11); wood(g,L,'barkr',vox=.018,ridges=9,deep=.40,twist=1.6,lum=1.2)
    for i,(c,r,m) in enumerate((((-.86,.55,1.15),.62,'leafb'),((.86,.55,1.15),.62,'leafb'),((0,.95,1.45),.72,'leafb'),((-.98,-.05,.98),.50,'leafa'),((.98,-.05,.98),.50,'leafa'),((-.46,-.05,1.42),.60,'leafa'),((.48,-.05,1.42),.60,'leafa'),((0,-.42,1.12),.50,'leafa'),((-.05,.4,1.78),.56,'leafa'))): leaves(g,[(c,r)],i+2,m,ll=.20,den=200,droop=.35)
    random.seed(5)
    for k in range(9): t=math.radians(random.uniform(180,360)); shard(g,(math.cos(t)*1.75,math.sin(t)*1.5-.5,-.62),(.2,-.2,1),random.uniform(.16,.30),random.uniform(.12,.20),k+3,'stone',6,.8,.5,.2)
    camera((0,-6.4,5.2),(0,-.1,.42),(0,0,1),4.25)
