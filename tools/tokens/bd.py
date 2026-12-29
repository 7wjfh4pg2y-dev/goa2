from mine import *
import decal
def bm_():
    g=mm(); g['hull']=mat('hull','#4f9a52',col2='#1f5a3c',axis=2,a0=-.5,a1=.5); g['trim']=mat('trim','#e6e56a'); g['panel']=mat('panel','#7f93b8'); g['grid']=mat('grid','#1a2038'); g['orb']=mat('orb','#7fe6ff',col2='#2f8fe0',axis=2,a0=-.3,a1=.3); g['dead']=mat('dead','#9fb0b8',col2='#5b6b78',axis=2,a0=-.3,a1=.3)
    g['petal']=mat('petal','#fffdf4'); g['yolk']=mat('yolk','#ffc52e',col2='#f08a14',axis=2,a0=-.25,a1=.25); g['leaf']=mat('leaf','#63c23c'); g['grass2']=mat('grass2','#3f9a34'); g['sand']=mat('sand','#c98f58',col2='#8f5a34',axis=2,a0=-.5,a1=.3); g['wing1']=mat('wing1','#ff7ab8'); g['puff']=mat('puff','#eef2f2')
    g['bolt']=mat('bolt','#eaffff')
    for i,c in enumerate(('#5e0b2e','#cf1626','#ff5310','#ff9d16','#ffdf5c')): g[f'b{i}']=mat(f'b{i}',c)
    return g
def panel(g,mtx,w,h,nx=3,ny=4):
    O=[rbox('pan',(0,0,0),(w,.10,h),g['panel'],bev=.025)]
    for i in range(1,nx): O.append(rbox('gr',(-w/2+w*i/nx,-.055,0),(.022,.02,h*.86),g['grid'],bev=.003))
    for i in range(1,ny): O.append(rbox('gr',(0,-.055,-h/2+h*i/ny),(w*.86,.02,.022),g['grid'],bev=.003))
    for o in O: o.matrix_world=mtx@o.matrix_world
    return O
def minebody(g,mtx,orb=True,miss=()):
    """Min's mine: a bowl, a dome, six gridded plates above and below, pale fins between, the orb on top"""
    O=[lathe('bowl',[(-.55,.50),(-.42,.72),(-.18,.96),(-.02,1.0),(.02,.95)],g['hull'],40),lathe('seam',[(-.03,.90),(.09,.90)],g['iron'],40),lathe('dome',[(.06,.95),(.10,.98),(.24,.90),(.42,.70),(.53,.48),(.56,.42)],g['hull'],40),lathe('neck',[(.50,.44),(.60,.44),(.64,.36)],g['trim'],24)]
    if orb: O.append(ball('orb',(0,0,.68),(.36,.36,.33),g['orb']))
    for k in range(6):
        a=math.radians(-90+60*k); R=M.Rotation(a+math.pi/2,4,'Z')
        if k not in miss: O+=panel(g,R@M.Translation((0,-.76,.40))@M.Rotation(math.radians(-52),4,'X'),.36,.40)
        O+=panel(g,R@M.Translation((0,-.90,-.24))@M.Rotation(math.radians(24),4,'X'),.36,.46)
        F=M.Rotation(a+math.pi/2+math.radians(30),4,'Z'); t=tube('fin',[(0,-.42,.60),(0,-.72,.52),(0,-.98,.28),(0,-1.08,.04),(0,-1.0,-.20),(0,-.80,-.44)],[.05,.075,.085,.09,.075,.03],g['trim'],n=30,seg=10); t.matrix_world=F; O.append(t)
    for o in O: o.matrix_world=mtx@o.matrix_world
    return O
def chunks(g,seed,n,f,mt,r=(.08,.18)):
    O=[]
    random.seed(seed)
    for i in range(n):
        c=f(i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1,matrix=M.Translation(c)@Q((random.random(),random.random(),random.random(),random.random())).normalized().to_matrix().to_4x4()@M.Diagonal((random.uniform(*r),random.uniform(*r)*.8,random.uniform(*r)*1.25,1)))
        for v in bm.verts: v.co+=V((random.uniform(-.02,.02),)*3)
        o=obj('chunk',bm,mt,False); o.visible_shadow=False
def tuft(g,p,n=8,h=.7,spread=1.0,mt='grass',r=.085):
    for k in range(n): a=((k+.5)/n-.5)*2.1*spread+random.uniform(-.1,.1); cone('gr',(p[0]+math.sin(a)*.12,p[1]+random.uniform(-.08,.08),p[2]),(math.sin(a),-.12,math.cos(a)),h*random.uniform(.7,1.1),r,g[mt],bend=(math.sin(a)*h*.35,0,-h*.12*abs(math.sin(a))),n=14)
def zap(g,pts,r=.03,seed=1):
    random.seed(seed); P=[V(p) for p in pts]; Q=[P[0]]
    for a,b in zip(P,P[1:]):
        for f in (.34,.67): Q.append(a.lerp(b,f)+V((random.uniform(-.09,.09),0,random.uniform(-.09,.09))))
        Q.append(b)
    for i,(a,b) in enumerate(zip(Q,Q[1:])): w=r*(1-.75*i/len(Q)); o=tube('zap',[a,a.lerp(b,.5),b],[w,w*.9,w*.8],g['bolt'],n=4,seg=8); o.visible_shadow=False
