from mine import *
KEY=(-4,-5,6)
def cv2_shift(r):
    import cv2,numpy as np; e=cv2.erode(r,np.ones((17,17),np.uint8)); return cv2.warpAffine(e,np.float32([[1,0,-5],[0,1,-7]]),(r.shape[1],r.shape[0]))
def go(g):
    O=[]
    for i,(z,w,x,a) in enumerate(((.69,1.86,-.02,1.2),(.20,1.96,.03,-1.0),(-.29,1.82,-.03,1.5))): O.append(rbox('pl',(x,0,z),(w,.13,.50),g['plank' if i%2==0 else 'plank2'],bev=.03,rot=(0,a,0)))
    for x in (-.82,.82):
        for z in (.69,.20,-.29): bm=bmesh.new(); ell(bm,(x,-.08,z),(.042,.03,.042),u=12,v=8); O.append(obj('nail',bm,g['steel']))
    O.append(rbox('post',(0,.15,-.5),(.24,.17,2.6),g['plank2'],bev=.03))
    # Min's warning: a mushroom cloud that is a skull, painted flat on the boards (decal.py)
    import os,decal; m,l,d,r,c=decal.skull(os.environ.get('SKULL','A'))
    O+=decal.lay(m,g['shade'],-.084,'sm')+decal.lay(l,g['paint'],-.088,'lit')+decal.lay(r,g['shade'],-.092,'rs')+decal.lay(cv2_shift(r),g['paint'],-.095,'rl')+decal.lay(c,g['dark'],-.099,'cu')+decal.lay(d,g['dark'],-.103,'dk')
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.rotation_euler=(math.radians(-5),math.radians(-9),math.radians(-15)); e.location=(0,0,.22)
    blob('mound',[((0,.1,-1.25),(1.35,.9,.42)),((-.7,-.2,-1.35),(.8,.7,.38)),((.75,-.1,-1.38),(.8,.7,.40))],g['dirt'],vox=.05,smooth=4)
    random.seed(4)
    for x,y,z in ((.30,-.62,-1.12),(-.36,-.66,-1.2)):
        for k in range(7): a=(k-3)*.30+random.uniform(-.1,.1); cone('gr',(x+(k-3)*.045,y,z),(math.sin(a),-.15,math.cos(a)),random.uniform(.28,.50),.055,g['grass'],bend=(math.sin(a)*.14,0,-.05))
    for x,y,z,r in ((-.62,-.75,-1.12,.13),(.62,-.72,-1.14,.16),(.05,-.8,-1.2,.12)): bm=bmesh.new(); ell(bm,(x,y,z),(r*1.3,r,r)); obj('stone',bm,g['steel'])
    camera((0,-9,.9),(0,0,.10),(0,0,1),4.18)
