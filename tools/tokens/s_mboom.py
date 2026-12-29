from bd import *; import cv2,numpy as np
KEY=(-4,-5,6.5)
def sh_(O):
    for o in O: o.visible_shadow=False
def go(g):
    m,l,d,r,c=decal.skull('A'); K=decal.K; er=lambda a,s:cv2.erode(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(s*K)|1,)*2)); sh=lambda a,x,z:cv2.warpAffine(a,np.float32([[1,0,x*K],[0,1,-z*K]]),(a.shape[1],a.shape[0]))
    fat=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(.15*K)|1,)*2)); random.seed(4)
    for x,z,q in ((-.62,.50,.16),(-.50,.78,.16),(-.18,.95,.15),(.20,.97,.15),(.52,.78,.17),(.64,.48,.15),(.56,.24,.12),(-.55,.24,.12)): decal.ellp(fat,x,z,q,q)
    fat=decal.melt(fat,.016); O=[]
    O+=decal.lay(fat,g['b0'],-.05,'f0')+decal.lay(decal.melt(sh(er(fat,.075),-.012,.012),.01),g['b1'],-.06,'f1')+decal.lay(decal.melt(cv2.dilate(m,np.ones((int(.035*K),)*2,np.uint8)),.01),g['b2'],-.07,'f2')+decal.lay(m,g['b3'],-.08,'f3')+decal.lay(l,g['b4'],-.09,'f4')+decal.lay(cv2.dilate(r,np.ones((9,9),np.uint8)),g['b2'],-.094,'r1')+decal.lay(er(r,.02),g['b4'],-.098,'r2')+decal.lay(d,g['dark'],-.105,'dk')
    e=bpy.data.objects.new('e',None); link(e); parent(O,e); e.scale=(1.30,1.30,1.30); e.location=(0,0,-.12); bpy.context.view_layer.update()
    # the mine's shell blown apart at its foot, plates flying
    for s in (1,-1): R=M.Translation((s*.66,-.35,-1.0))@M.Rotation(math.radians(s*30),4,'Y')@M.Rotation(math.radians(s*20),4,'Z'); o=lathe('shell',[(-.30,.20),(-.20,.40),(.02,.55),(.06,.52)],g['hull'],24,0,R); t=lathe('lip',[(.03,.57),(.10,.57),(.10,.46)],g['trim'],24,0,R)
    for (x,z,a) in ((-1.16,.02,30),(1.18,-.06,-40)): sh_(panel(g,M.Translation((x,-.4,z))@M.Rotation(math.radians(a),4,'Y')@M.Rotation(math.radians(20),4,'X'),.30,.34))
    blob('dirt',[((0,.2,-1.32),(1.6,.8,.50)),((-.8,-.1,-1.38),(.6,.5,.34)),((.8,-.1,-1.38),(.6,.5,.34))],g['dirt'],vox=.05,smooth=3)
    chunks(g,8,12,lambda i:((-1 if i%2 else 1)*random.uniform(.95,1.4),-.45,random.uniform(-.75,1.2)),g['dirt'],(.04,.10))
    camera((0,-9,.8),(0,0,.0),(0,0,1),3.95)
