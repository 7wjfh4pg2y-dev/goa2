from gr import *; import decal
KEY=(-3.6,-5,6.2)
def go(g):
    fring(g,y=1.05); ball('orb0',(0,.55,0),(1.06,.5,1.06),g['glass']); o=tube('rim',[(1.07*math.cos(a),.15,1.07*math.sin(a)) for a in [2*math.pi*k/48 for k in range(49)]],[.06,.06],g['rimg'],n=120,seg=10,cap=False)
    group(skullhead(g,jaw=.62),M.Translation((0,-.1,.16))@M.Rotation(math.radians(-7),4,'Y')@M.Rotation(math.radians(-10),4,'Z')@M.Rotation(math.radians(5),4,'X')@M.Scale(.93,4))
    flame(g,[(-.06,-.75,-.46),(-.05,-1.0,-.50),(-.05,-1.1,-.42)],[.13,.17,.07],seed=2,licks=12,ln=.20)
    collar(g,(.10,.0,1.02),(.10,-.05,1),.25)
    m=decal.new()
    for k in range(40): f=k/39; a=math.radians(128+52*f); decal.ellp(m,.645*math.cos(a),.645*math.sin(a),.024*math.sin(math.pi*f)+.004,.024*math.sin(math.pi*f)+.004)
    decal.ellp(m,-.635,-.12,.020,.034,12)
    for o in decal.lay(m,g['pearl'],-1.6,'hi'): o.scale=(1.5,1,1.64); o.location=(0,0,-.03*0); o.visible_shadow=False
    camera((0,-9,.9),(0,0,.12),(0,0,1),4.25)
