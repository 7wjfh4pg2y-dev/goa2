from mine import *
KEY=(-4,-5,6)
def go(g):
    O=[]
    for i,(z,w,x,a) in enumerate(((.62,1.72,-.02,1.5),(.20,1.82,.03,-1.2),(-.22,1.66,-.03,2.0))): O.append(rbox('pl',(x,0,z),(w,.13,.40),g['plank' if i%2==0 else 'plank2'],bev=.03,rot=(0,a,0)))
    for x in (-.74,.74):
        for z in (.62,.20,-.22): bm=bmesh.new(); ell(bm,(x,-.08,z),(.042,.03,.042),u=12,v=8); O.append(obj('nail',bm,g['steel']))
    O.append(rbox('post',(0,.15,-.5),(.24,.17,2.6),g['plank2'],bev=.03))
    # Min's warning: a mushroom cloud that is also a grinning skull, in slapped-on paint
    def dab(x,z,rx,rz,rot=0,m='paint',y=-.085): bm=bmesh.new(); ell(bm,(x,y,z),(rx,.018,rz),(0,rot,0)); O.append(obj('dab',bm,g[m]))
    for x,z,rx,rz in ((0,.60,.50,.33),(-.44,.52,.25,.22),(.44,.52,.25,.22),(-.30,.80,.25,.19),(.30,.80,.25,.19),(0,.90,.25,.17),(-.27,.31,.17,.11),(.27,.31,.17,.11)): dab(x,z,rx,rz)
    O.append(rbox('jaw',(0,-.07,.13),(.44,.05,.30),g['paint'],bev=.02)); dab(0,-.02,.20,.10)
    dab(0,-.12,.14,.24)
    for x,z,rx,rz in ((0,-.33,.40,.085),(-.30,-.31,.17,.075),(.30,-.31,.17,.075)): dab(x,z,rx,rz)
    O.append(tube('ring',[(.40*math.cos(t),-.09,-.12+.075*math.sin(t)) for t in [math.radians(125+290*k/24) for k in range(25)]],[.03,.03],g['paint'],n=60,seg=8))
    for s in (1,-1): dab(s*.225,.53,.165,.135,-s*17,'dark',-.10); dab(s*.045,.345,.034,.062,s*22,'dark',-.10)
    for x in (-.135,-.045,.045,.135): O.append(rbox('gap',(x,-.103,.13),(.026,.02,.21),g['dark'],bev=.006))
    O.append(rbox('gap',(0,-.103,.13),(.37,.02,.026),g['dark'],bev=.006))
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.rotation_euler=(math.radians(-5),math.radians(-9),math.radians(-15)); e.location=(0,0,.22)
    blob('mound',[((0,.1,-1.25),(1.35,.9,.42)),((-.7,-.2,-1.35),(.8,.7,.38)),((.75,-.1,-1.38),(.8,.7,.40))],g['dirt'],vox=.05,smooth=4)
    random.seed(4)
    for x,y,z in ((.30,-.62,-1.12),(-.36,-.66,-1.2)):
        for k in range(7): a=(k-3)*.30+random.uniform(-.1,.1); cone('gr',(x+(k-3)*.045,y,z),(math.sin(a),-.15,math.cos(a)),random.uniform(.28,.50),.055,g['grass'],bend=(math.sin(a)*.14,0,-.05))
    for x,y,z,r in ((-.62,-.75,-1.12,.13),(.62,-.72,-1.14,.16),(.05,-.8,-1.2,.12)): bm=bmesh.new(); ell(bm,(x,y,z),(r*1.3,r,r)); obj('stone',bm,g['steel'])
    camera((0,-9,.9),(0,0,.06),(0,0,1),3.95)
