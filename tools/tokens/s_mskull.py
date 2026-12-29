from mine import *
KEY=(-3.6,-5,6.2)
def go(g):
    O=[]
    sk=[((0,.05,.36),(.66,.70,.58)),((0,-.30,.36),(.52,.40,.40)),((0,-.36,-.24),(.34,.28,.20)),((0,-.30,-.02),(.46,.34,.26))]
    for s in (1,-1): sk+=[((s*.44,-.38,-.10),(.17,.24,.13),(0,s*-20,0)),((s*.28,-.60,.29),(.27,.14,.085),(0,-s*10,0)),((s*.52,.0,.10),(.14,.34,.24))]
    O.append(blob('skull',sk,g['horn'],vox=.026,smooth=5)); B=bake(O[0])
    O.append(blob('in',[((0,-.12,.05),(.50,.30,.32)),((0,-.28,-.42),(.27,.24,.24))],g['dark'],vox=.05))
    for s in (1,-1):   # hollow sockets, slanted into a scowl, an ember burning in each
        bm=bmesh.new(); ell(bm,(s*.275,-.60,.05),(.225,.18,.165),(0,-s*16,0)); O.append(obj('sock',bm,g['dark'])); bm=bmesh.new(); ell(bm,(s*.25,-.80,.035),(.082,.04,.082)); O.append(obj('ember',bm,g['fire']))
        O.append(blob('brow',[((s*.31,-.66,.225),(.29,.13,.085),(0,-s*27,0)),((s*.10,-.71,.115),(.13,.11,.085),(0,-s*27,0))],g['horn'],vox=.026,smooth=3)); bm=bmesh.new(); ell(bm,(s*.055,-.62,-.20),(.05,.13,.10),(0,s*20,0)); O.append(obj('nose',bm,g['dark']))
    R=M.Translation((0,.0,-.3))@M.Rotation(.36,4,'X')@M.Translation((0,.0,.3))
    j=blob('jaw',[((0,-.38,-.62),(.27,.22,.13)),((0,-.48,-.66),(.20,.14,.12))]+[((s*.25,-.16,-.50),(.09,.24,.14),(0,0,0)) for s in (1,-1)],g['horn'],vox=.026,smooth=5); j.matrix_world=R; O.append(j)
    for i in range(6):
        a=(i-2.5)*.27; x=math.sin(a)*.33; y=-.30-math.cos(a)*.30
        O.append(rbox('tu',(x,y,-.42),(.092,.09,.18),g['tooth'],bev=.028,rot=(0,0,math.degrees(a)*.8))); o=rbox('tl',(x*.92,y+.03,-.535),(.085,.085,.16),g['tooth'],bev=.028,rot=(0,0,math.degrees(a)*.8)); o.matrix_world=R@o.matrix_world; O.append(o)
    # a crack down the brow, the bomb's collar and fuse on the crown
    O+=collar(g,(.16,.05,.90),(.24,-.10,1),.24); O+=fuse(g,[(.26,.0,1.26),(.36,-.04,1.50),(.60,-.10,1.46),(.74,-.16,1.22),(.86,-.2,1.05)],.065,5,1.0)
    c=[(-.20,-.80,.62),(-.12,-.86,.50),(-.22,-.90,.42),(-.13,-.92,.32)]; 
    e=bpy.data.objects.new('e',None); link(e); bpy.context.view_layer.update(); parent(O,e); e.rotation_euler=(math.radians(3),math.radians(-7),math.radians(-13))
    flame(g,[(-.05,.75,-.3),(-.15,.85,.4),(-.30,.9,1.0),(-.62,.9,1.5)],[.66,.70,.44,.08],seed=12,licks=30,ln=1.0,curl=.5)
    camera((0,-9,1.0),(.03,0,.20),(.04,0,1),3.95)
