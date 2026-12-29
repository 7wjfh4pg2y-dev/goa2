from bd import *
KEY=(-4,-4.5,6.5)
def go(g):
    R=M.Translation((-.05,0,-.42))@M.Rotation(math.radians(13),4,'Y')@M.Rotation(math.radians(6),4,'X')
    minebody(g,R,orb=False,miss=(1,)); o=lathe('hole',[(.56,.40),(.655,.35)],g['dark'],24); o.matrix_world=R
    # the orb has sprung out and hangs there, cracked
    ax=[(0,0,.55),(-.06,0,.92),(.02,0,1.22),(.26,0,1.44)]; P=spline(ax,90); Q=[]
    for i,p in enumerate(P): t=(P[min(i+1,90)]-P[max(i-1,0)]).normalized(); a=V((0,1,0)); b=t.cross(a).normalized(); w=i/90*2*math.pi*4.5; Q.append(p+(a*math.cos(w)+b*math.sin(w))*.165)
    s=tube('spring',Q,[.052,.052],g['steel'],n=360,seg=8); s.matrix_world=R
    c=R@V((.50,-.05,1.56)); ball('orb',c,(.34,.34,.32),g['dead'])
    for pts in ([(-.20,.20),(-.08,.08),(-.12,-.02),(.02,-.10),(-.02,-.22)],[(-.08,.08),(.06,.12),(.14,.06)],[(.02,-.10),(.14,-.14)]): tube('crack',[(c.x+x,c.y-math.sqrt(max(.0,.36**2-x*x-z*z))-.0,c.z+z) for x,z in pts],[.016,.014,.006],g['dark'],n=30,seg=6)
    T=M.Translation((1.18,-.75,-.95))@M.Rotation(math.radians(-64),4,'X')@M.Rotation(math.radians(24),4,'Y'); panel(g,T,.36,.40)
    blob('mound',[((0,.2,-1.32),(1.9,1.2,.42)),((-.9,-.4,-1.35),(.8,.7,.36)),((.9,-.4,-1.38),(.8,.7,.36))],g['sand'],vox=.05,smooth=5); random.seed(3)
    for p in ((-1.2,-.7,-1.02),(.55,-1.0,-1.10)): tuft(g,p,7,.48)
    # one sorry little puff
    blob('puff',[((-.90,.0,.66),.20),((-1.10,.0,.80),.17),((-.84,.0,.90),.19),((-1.02,.0,1.02),.15)],g['puff'],vox=.03,smooth=4); ball('p2',(-.92,0,1.32),.10,g['puff']); ball('p3',(-.80,0,1.54),.06,g['puff'])
    camera((0,-7.8,3.0),(0,0,.20),(0,0,1),4.55)
