from mine import *
KEY=(-4,-5,6)
def go(g):
    O=[]
    for i,(z,w,x,a) in enumerate(((.69,1.86,-.02,1.2),(.20,1.96,.03,-1.0),(-.29,1.82,-.03,1.5))): O.append(rbox('pl',(x,0,z),(w,.13,.50),g['plank' if i%2==0 else 'plank2'],bev=.03,rot=(0,a,0)))
    for x in (-.82,.82):
        for z in (.69,.20,-.29): bm=bmesh.new(); ell(bm,(x,-.08,z),(.042,.03,.042),u=12,v=8); O.append(obj('nail',bm,g['steel']))
    O.append(rbox('post',(0,.15,-.5),(.24,.17,2.6),g['plank2'],bev=.03))
    # Min's warning: a mushroom cloud that is also a grinning skull, in slapped-on paint
    def dab(x,z,rx,rz,rot=0,m='paint',y=-.085): bm=bmesh.new(); ell(bm,(x,y,z),(rx,.018,rz),(0,rot,0)); O.append(obj('dab',bm,g[m]))
    for x,z,rx,rz in ((0,.54,.50,.28),(-.45,.50,.23,.20),(.45,.50,.23,.20),(-.33,.69,.22,.165),(.33,.69,.22,.165),(0,.74,.27,.155),(-.31,.30,.17,.115),(.31,.30,.17,.115)): dab(x,z,rx,rz)
    O.append(rbox('jaw',(0,-.075,.10),(.56,.05,.30),g['paint'],bev=.024)); dab(0,-.03,.24,.07); dab(0,-.12,.15,.20)
    for x,z,rx,rz in ((0,-.36,.38,.085),(-.32,-.33,.17,.09),(.32,-.33,.17,.09),(-.52,-.37,.12,.06),(.52,-.37,.12,.06)): dab(x,z,rx,rz)
    O.append(tube('ring',[(.38*math.cos(t),-.09,-.165+.055*math.sin(t)) for t in [math.radians(125+290*k/24) for k in range(25)]],[.028,.028],g['paint'],n=60,seg=8))
    # deep round sockets, the outer corners flicked up; an upside-down heart of a nose
    for q in (1,-1): dab(q*.235,.485,.165,.150,-q*20,'dark',-.112); dab(q*.255,.545,.135,.105,-q*30,'dark',-.112); dab(q*.040,.300,.034,.060,q*24,'dark',-.112)
    # the grin: a dark mouth turned up at both ends, big square teeth
    up=lambda x:.195+.75*x*x; lo=lambda x:.010+.95*x*x; X=[-.265+.53*k/16 for k in range(17)]
    bm=bmesh.new(); bm.faces.new([bm.verts.new((x,-.114,lo(x))) for x in X]+[bm.verts.new((x,-.114,up(x))) for x in X[::-1]]); O.append(obj('mouth',bm,g['dark'],False))
    for x,w,h in ((-.198,.070,.070),(-.108,.084,.086),(0,.106,.100),(.108,.084,.080),(.198,.070,.070)): O.append(rbox('tu',(x,-.126,up(x)-.012-h/2),(w,.02,h),g['paint'],bev=.009))
    for x,w,h in ((-.150,.074,.052),(-.054,.086,.060),(.054,.086,.052),(.150,.074,.056)): O.append(rbox('tl',(x,-.126,lo(x)+.012+h/2),(w,.02,h),g['paint'],bev=.009))
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.rotation_euler=(math.radians(-5),math.radians(-9),math.radians(-15)); e.location=(0,0,.22)
    blob('mound',[((0,.1,-1.25),(1.35,.9,.42)),((-.7,-.2,-1.35),(.8,.7,.38)),((.75,-.1,-1.38),(.8,.7,.40))],g['dirt'],vox=.05,smooth=4)
    random.seed(4)
    for x,y,z in ((.30,-.62,-1.12),(-.36,-.66,-1.2)):
        for k in range(7): a=(k-3)*.30+random.uniform(-.1,.1); cone('gr',(x+(k-3)*.045,y,z),(math.sin(a),-.15,math.cos(a)),random.uniform(.28,.50),.055,g['grass'],bend=(math.sin(a)*.14,0,-.05))
    for x,y,z,r in ((-.62,-.75,-1.12,.13),(.62,-.72,-1.14,.16),(.05,-.8,-1.2,.12)): bm=bmesh.new(); ell(bm,(x,y,z),(r*1.3,r,r)); obj('stone',bm,g['steel'])
    camera((0,-9,.9),(0,0,.10),(0,0,1),4.18)
