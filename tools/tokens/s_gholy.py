from gr import *
KEY=(-4,-5,6)
def go(g):
    O=[ball('orb0',(0,0,0),(1,1,1),g['au'])]
    band=lambda ax,r=1.0:tube('band',[ax(a) for a in [2*math.pi*k/60 for k in range(61)]],[.085,.085],g['aud'],n=140,seg=10,flat=.55,cap=False)
    O.append(band(lambda a:(1.0*math.cos(a)*.93,1.0*math.sin(a)*.93,.40))); 
    for k in range(9): a=math.radians(-90+(k-4)*21); O.append(ball('pr',(1.0*math.cos(a),1.0*math.sin(a),.40),(.075,.075,.075),g['pearl']))
    # the skull pressed into the gold: slanted sockets with an ember, a nose, a stitched grin
    def on(x,z,k=1.0): return (x,-math.sqrt(max(.02,1-x*x-z*z))*k,z)
    for s in (1,-1):
        c=on(s*.35,.07,.95); bm=bmesh.new(); ell(bm,c,(.27,.14,.19),(0,-s*24,0)); O.append(obj('sock',bm,g['dark'])); c=on(s*.31,.03,1.09); bm=bmesh.new(); ell(bm,c,(.095,.04,.095)); O.append(obj('ember',bm,g['fire'])); c=on(s*.062,-.21,1.0); bm=bmesh.new(); ell(bm,c,(.05,.06,.085),(0,s*22,0)); O.append(obj('nose',bm,g['dark']))
        O.append(tube('brow',[on(s*x,z,1.05) for x,z in ((.10,.13),(.30,.235),(.50,.33),(.64,.35))],[.045,.085,.075,.02],g['au'],n=30,seg=12))
    # a wide crescent grin, fire showing in the depths of it
    N=24; X=[-.60+1.2*k/N for k in range(N+1)]; up=lambda x:-.40+.72*x*x; lo=lambda x:-.70+1.50*x*x+.04*0
    def cres(sc,k,mt):
        for i in range(N):
            q=[(X[i]*sc,up(X[i])),(X[i+1]*sc,up(X[i+1])),(X[i+1]*sc,min(lo(X[i+1]),up(X[i+1])-.004)),(X[i]*sc,min(lo(X[i]),up(X[i])-.004))]; mz=[(a+b)/2 for a,b in ((up(X[i]),min(lo(X[i]),up(X[i]))),(up(X[i+1]),min(lo(X[i+1]),up(X[i+1]))))]
            if sc<1: q=[(x,m+(z-m)*.42-.03) for (x,z),m in zip(q,(mz[0],mz[1],mz[1],mz[0]))]
            bm=bmesh.new(); vs=[bm.verts.new(on(x,z,k)) for x,z in q]
            try: bm.faces.new(vs[::-1])
            except ValueError: pass
            yield obj('grin',bm,g[mt],False)
    O+=list(cres(1,1.02,'dark'))
    T=M.Identity(4); O.append(lathe('cap',[(.86,.52),(.98,.52),(1.02,.42),(1.12,.24),(1.20,.20)],g['aud'],24)); 
    for a in range(4):   # a flared cross with a gem at its heart
        bm=bmesh.new(); vs=[bm.verts.new((x,y,z)) for y in (-.07,.07) for x,z in ((-.06,.05),(.06,.05),(.19,.36),(.0,.31),(-.19,.36))]
        for f in ((0,1,2,3,4),(9,8,7,6,5)): bm.faces.new([vs[i] for i in f])
        for i in range(5): j=(i+1)%5; bm.faces.new((vs[i],vs[i+5],vs[j+5],vs[j]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=obj('cross',bm,g['au'],False); o.matrix_world=M.Translation((0,0,1.55))@M.Rotation(a*math.pi/2,4,'Y'); O.append(o)
    O.append(ball('gem',(0,-.08,1.55),(.115,.09,.115),g['gem']))
    group(O,M.Rotation(math.radians(10),4,'Y')@M.Rotation(math.radians(-10),4,'Z')@M.Rotation(math.radians(6),4,'X'))
    puffs(g,[(-1.05,-.2,-1.0,.40),(1.05,-.2,-1.02,.42),(-.45,-.6,-1.22,.40),(.45,-.6,-1.22,.40)],mt='puff')
    camera((0,-9,1.0),(.10,0,.42),(0,0,1),4.75)
