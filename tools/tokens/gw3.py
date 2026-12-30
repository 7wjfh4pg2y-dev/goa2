"""the pocket watch as a solid thing: thick milled case, turned and leaning, half sunk in the ground. old=True: three hundred years on"""
from gwatch import *
import json
YAW,LEAN,ROLL=-30,-13,-4
TW=M.Translation(V((.13,.10,.05)))@Rm(YAW,'Z')@Rm(LEAN,'X')@Rm(ROLL,'Y')@M.Scale(1.20,4)
SCL=5.45; CAM=((0,-8,1.47),(0,0,.24))
def body(g):
    n=96; bm=bmesh.new(); pr=[(1.30,-.02),(1.37,.02),(1.385,.10),(1.385,.44),(1.36,.52),(1.24,.62),(.9,.70),(0.02,.73)]
    R=[[bm.verts.new(C(TAU*i/n,r,y)) for i in range(n)] for r,y in pr]
    for a,b in zip(R,R[1:]): [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for i in range(n)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('body',bm,g['goldd'])
    ringt(g,1.385,.052,'goldz',.05); ringt(g,1.385,.052,'goldz',.47)
    for i in range(56): a=TAU*(i+.5)/56; quad(g,'ribz',a-.030,a+.030,1.37,1.445,.115,.29,n=1)
def bezel(g):
    n=96; bm=bmesh.new(); R=[[bm.verts.new(C(TAU*i/n,r,y)) for i in range(n)] for r,y in((1.32,-.06),(1.07,-.10))]; [bm.faces.new((R[0][i],R[0][(i+1)%n],R[1][(i+1)%n],R[1][i])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); obj('band',bm,g['goldd'])
    ringt(g,1.330,.085,'goldz',-.04); ringt(g,1.075,.062,'goldz',-.10); ringt(g,1.250,.008,'inkz',-.088,seg=6)
    for i in range(12):
        a=TAU*i/12; c=C(a,1.193,-.09); hullp(g,[c+V((.050*math.cos(t),0,.050*math.sin(t))) for t in [TAU*k/10 for k in range(10)]]+[c+V((0,-.06,0))],'tealz' if i%3 else 'lapis','pl')
        for s in(-1,1):
            f=lambda da,r:C(a+s*da,r-.007,-.100); tube('ik',[f(.065,1.20),f(.13,1.240),f(.20,1.20),f(.165,1.165),f(.14,1.195)],[.013,.013,.011,.009,.005],g['inkz'],n=20,seg=6)
def wounds(g):   # what three hundred years do
    r=random.Random(11)
    for a0,r0,r1 in((.75,1.05,1.375),(2.2,1.05,1.375),(4.05,1.05,1.375),(5.35,1.05,1.375),(3.3,1.15,1.375)):
        P=[]; a=a0; n=7
        for i in range(n): q=r0+(r1-r0)*i/(n-1); P.append(C(a,q,-.115-.02*math.sin(math.pi*i/(n-1)))); a+=r.uniform(-.075,.075)
        tube('ik',P,[.006,.026,.016],g['inkz'],n=26,seg=6); b=P[3]; tube('ik',[b,b+C(a0+1.0,.09),b+C(a0+.6,.20)],[.018,.012,.003],g['inkz'],n=10,seg=6)
def scene(g,old=False):
    gm(g); g['glassz']=mat('glassz','#c0f0ff')
    def w():
        body(g); bezel(g); crown(g); n=48; P=[C(TAU*i/n,1.05,-.02) for i in range(n)]; hullp(g,P+[p+V((0,.05,0)) for p in P],'dialz','pl')
        if old: wounds(g)
    moved(TW,w); ground_(g,z=-1.42,rx=1.30)
    P0=TW@V((.26,.06,1.98)); chain3(g,[P0+V((-.40,-.06,.02)),P0+V((.02,-.10,.10)),P0+V((.42,-.2,-.14)),V((1.10,-.32,1.42)),V((1.62,-.40,.75)),V((1.80,-.55,0)),V((1.70,-.85,-.86)),V((1.46,-1.05,-1.34)),V((1.08,-1.25,-1.60))],18)
    for x,y,z,r in((-1.30,-1.35,-1.86,.30),(-.35,-1.55,-2.02,.20),(.62,-1.45,-1.98,.26),(-1.95,-.95,-1.86,.17),(1.75,-1.1,-2.05,.22)):   # craters: a raised lip round a dark bowl
        n=22; f=lambda a,q,h:V((x+q*r*1.25*math.cos(a),y+.30*q*r*math.sin(a)-.10,z+q*r*.62*math.sin(a)+h)); tube('cr',[f(TAU*k/n,1,0) for k in range(n+1)],[.026,.018,.026]*1,g['dirt'],n=60,seg=8); hullp(g,[f(TAU*k/n,.95,0) for k in range(n)],'darkz','pl')
    camera(CAM[0],CAM[1],(0,0,1),SCL)
    c=bpy.context.scene.camera.matrix_world; I=c.inverted(); pj=lambda p:[(I@(TW@V(p)))[k]/SCL for k in(0,1)]; json.dump({k:pj(p) for k,p in dict(o=(0,0,0),x=(1,0,0),y=(0,1,0),z=(0,0,1)).items()},open('./gw3.json','w'))
def chain3(g,P,n,r=.135,mt='steelz'):
    S=spline(P,n*8); L=[0]
    for a,b in zip(S,S[1:]): L.append(L[-1]+(b-a).length)
    at=lambda d:next((S[i-1].lerp(S[i],(d-L[i-1])/max(1e-6,L[i]-L[i-1])) for i in range(1,len(L)) if L[i]>=d),S[-1]); st_=L[-1]/n
    for i in range(n):
        c=at((i+.5)*st_); u=(at((i+.8)*st_)-at((i+.2)*st_)).normalized(); q=u.cross(V((0,-1,0))).normalized(); f=u.cross(q)
        w=q if i%2==0 else (q*.28+f*.96); h=st_*.72
        tube('ln',[c+u*h*math.cos(t)+w*h*.62*math.sin(t) for t in [TAU*k/20 for k in range(21)]],[.040]*3,g[mt],n=40,seg=8)
