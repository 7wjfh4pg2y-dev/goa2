from kin import *
KEY=(-4,-4.5,6.5)
def go(g):
    ground(g); O=shell(g,clear=True)+badge(g)+collar(g,(0,0,.93),(0,0,1),.34)+fuse(g,[(0,0,1.32),(.05,0,1.50),(.30,-.05,1.60),(.52,-.12,1.42)],.075,5,.9)
    group(O,M.Translation((0,0,.10))@M.Rotation(math.radians(9),4,'Y')@M.Rotation(math.radians(-20),4,'X')@M.Rotation(math.radians(-14),4,'Z')); chunks(g,5,14,lambda i:((-1 if i%2 else 1)*random.uniform(1.15,1.75),random.uniform(-.3,.6),random.uniform(-.2,1.3)),g['dirt'],(.05,.15))
    camera((0,-7.5,4.4),(0,0,.36),(0,0,1),4.2)
