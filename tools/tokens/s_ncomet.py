from gr import *
KEY=(-4,-5,5.5)
def go(g):   # only the bomb's cap and fuse: the skull is drawn by hand (paint2d.comet)
    a=math.radians(20); d=V((math.sin(a),0,math.cos(a))); p=V((-.14,0,.21))+d*.87; O=collar(g,p,(d.x,-.12,d.z),.31)
    q=p+d*.38; fuse(g,[q,q+d*.10+V((.03,0,.02)),q+V((.26,-.1,.16)),q+V((.46,-.1,.02))],.075,5,.9); camera((0,-9,0),(0,0,0),(0,0,1),4.4)
