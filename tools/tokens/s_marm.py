from bd import *
KEY=(-4,-4.5,6.5)
def go(g):
    minebody(g,M.Translation((0,0,.02))@M.Rotation(math.radians(-9),4,'Y')@M.Rotation(math.radians(8),4,'X')@M.Rotation(math.radians(8),4,'Z'))
    blob('dirt',[((math.cos(a)*1.22,math.sin(a)*1.1,-.62+.06*math.sin(a*5)),(.42,.36,.30)) for a in [2*math.pi*k/13 for k in range(13)]]+[((0,0,-.95),(1.7,1.5,.35))],g['dirt'],vox=.05,smooth=3)
    chunks(g,5,16,lambda i:((-1 if i%2 else 1)*random.uniform(1.05,1.75),random.uniform(-.3,.6),random.uniform(-.2,1.45)),g['dirt'],(.05,.16)); random.seed(2)
    for p in ((-1.25,-.75,-.60),(1.2,-.8,-.60)): tuft(g,p,6,.42)
    for i,p in enumerate(([(-.05,-.2,1.0),(-.45,-.3,1.35),(-.62,-.3,1.72)],[(.2,-.2,1.0),(.55,-.3,1.28),(.98,-.3,1.42)],[(.06,-.2,1.05),(.16,-.3,1.45),(.08,-.3,1.85)],[(-.3,-.35,.80),(-.72,-.6,.78),(-1.12,-.6,1.0)])): zap(g,p,.045,i+3)
    camera((0,-7.5,4.4),(0,0,.34),(0,0,1),4.25)
