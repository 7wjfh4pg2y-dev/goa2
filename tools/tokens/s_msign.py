from mine import *
KEY=(-4,-5,6)
def go(g):
    O=[]
    for i,(z,w,x,a) in enumerate(((.62,1.72,-.02,1.5),(.20,1.82,.03,-1.2),(-.22,1.66,-.03,2.0))): O.append(rbox('pl',(x,0,z),(w,.13,.40),g['plank' if i%2==0 else 'plank2'],bev=.03,rot=(0,a,0)))
    for x in (-.74,.74):
        for z in (.62,.20,-.22): bm=bmesh.new(); ell(bm,(x,-.08,z),(.042,.03,.042),u=12,v=8); O.append(obj('nail',bm,g['steel']))
    O.append(rbox('post',(0,.15,-.5),(.24,.17,2.6),g['plank2'],bev=.03))
    # Min's warning: the mushroom cloud, in slapped-on paint
    def dab(c,r,rot=0,m='paint',y=-.085): bm=bmesh.new(); ell(bm,(c[0]*1.32,y,(c[1]-.25)*1.22+.23),(r[0]*1.32,.018,r[1]*1.25),(0,rot,0)); O.append(obj('dab',bm,g[m]))
    for c,r in (((0,.60),(.30,.18)),((-.27,.55),(.20,.135)),((.27,.55),(.20,.135)),((-.13,.70),(.18,.12)),((.15,.69),(.17,.12)),((0,.24),(.105,.40)),((0,.06),(.15,.16)),((0,-.10),(.25,.075)),((-.18,-.13),(.16,.06)),((.18,-.13),(.16,.06))): dab(c,r)
    for w,z in ((.56,.36),(.40,.10)): O.append(tube('ring',[(w*math.cos(a),-.09,z+.09*math.sin(a)) for a in [math.radians(118+304*k/24) for k in range(25)]],[.034,.034],g['paint'],n=60,seg=8))
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.rotation_euler=(math.radians(-5),math.radians(-9),math.radians(-15)); e.location=(0,0,.22)
    blob('mound',[((0,.1,-1.25),(1.35,.9,.42)),((-.7,-.2,-1.35),(.8,.7,.38)),((.75,-.1,-1.38),(.8,.7,.40))],g['dirt'],vox=.05,smooth=4)
    random.seed(4)
    for x,y,z in ((-.95,-.45,-1.2),(.92,-.45,-1.2),(.30,-.62,-1.12),(-.36,-.66,-1.2)):
        for k in range(7): a=(k-3)*.30+random.uniform(-.1,.1); cone('gr',(x+(k-3)*.045,y,z),(math.sin(a),-.15,math.cos(a)),random.uniform(.28,.50),.055,g['grass'],bend=(math.sin(a)*.14,0,-.05))
    for x,y,z,r in ((-.62,-.75,-1.12,.13),(.62,-.72,-1.14,.16),(.05,-.8,-1.2,.12)): bm=bmesh.new(); ell(bm,(x,y,z),(r*1.3,r,r)); obj('stone',bm,g['steel'])
    camera((0,-9,.9),(0,0,.06),(0,0,1),3.95)
