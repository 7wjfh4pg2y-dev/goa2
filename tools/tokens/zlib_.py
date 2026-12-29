from bastion import *
def zm(g):
    yard(g)
    for n,c in dict(flesh='#6fae5a',flesh2='#5a94a0',claw='#d8c890',bonez='#e8dcb8',tomb='#a89cb8',cuffz='#c02030',studz='#b8c0d0',maw='#401020',gum='#b04060',eyew='#f4f0e0',eyer='#e03020',glowz='#90ff50',hairz='#e83a9a',cloth='#3a2a5a',cwood='#6a3a5a',cwood2='#4a2848',cone='#2a2a3a',ringz='#8a8aa0',ironz='#6a7088',darkz='#0a0812',tong='#d05070',grassz='#3a8a3a',vinyl='#1c1c28',labelz='#d02030',vest='#28304a',trimz='#e8d8a8',torn='#4a4a60').items(): g[n]=mat(n,c)
def B_(g,E,mt,vox=.022,sm=3,T=None,name='bl'):
    o=blob(name,E,g[mt],vox=vox,smooth=sm); bpy.context.view_layer.update(); bake(o)
    if T is not None: o.matrix_world=T
    return o
def chainE(P,R,n=14,sq=(1,1,1)):
    S=spline(P,n*(len(P)-1)); return [(p,tuple(lerp1(R,i/(len(S)-1))*q for q in sq)) for i,p in enumerate(S)]
def knuck(P,R):   # a wasted finger: bone shows at the joints
    E=chainE(P,R)
    for i in range(1,len(P)-1): r=lerp1(R,i/(len(P)-1)); E.append((V(P[i]),(r*1.20,r*1.15,r*1.05)))
    return E
def spikez(g,p,d,L,r,mt='studz'): cone('sp',V(p),V(d),L,r,g[mt],n=8,seg=10)
def stitch(g,P,w,n,mt='darkz',r=.018):
    S=spline([V(p) for p in P],60); tube('st',S[::6],[r*.8]*3,g[mt],n=40,seg=6)
    for k in range(n): i=int((k+.5)/n*59); u=(S[min(i+1,60)]-S[max(i-1,0)]).normalized(); s=V((-u.z,0,u.x)); tube('st',[S[i]-s*w+V((0,.01,0)),S[i]+V((0,-.03,0)),S[i]+s*w+V((0,.01,0))],[r*1.1]*3,g[mt],n=6,seg=6)
def ground_(g,z=-1.35,seed=7,rx=1.3): 
    r_=random.Random(seed); E=[((x,y,z-.55),(r,.8,.60)) for x,y,r in((0,.2,1.5),(-1.3,.1,1.1),(1.3,.1,1.1),(-.5,-.5,1.0),(.6,-.5,1.0))]
    for k in range(60): x=r_.uniform(-2.3,2.3); q=r_.uniform(.10,.26); y=r_.uniform(-1.25,-.3); E.append(((x,y,z-.05-.22*abs(x)**1.5-.55*max(0,-y-.35)+r_.uniform(-.10,.02)),(q*1.4,q,q*.7)))
    B_(g,E,'dirt',vox=.035,sm=2)
    clods(g,13,seed,rx,.62,z=z+.02,s=(.14,.32)); clods(g,9,seed+3,rx*.62,.55,z=z+.06,s=(.12,.24))
def band(g,c,r,h,mt,n=30,ry=.92):
    bm=bmesh.new(); R=[[bm.verts.new((c[0]+(r+o)*math.cos(2*math.pi*i/n),c[1]+(r+o)*ry*math.sin(2*math.pi*i/n),c[2]+z)) for i in range(n)] for z,o in((-h,-.01),(-h*.8,.025),(h*.8,.025),(h,-.01))]
    for a,b in zip(R,R[1:]): [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for i in range(n)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return obj('band',bm,g[mt])
def bladez(g,P,seed):
    random.seed(seed)
    for x,y,z,s in P:
        for k in range(6): a=(k-2.5)*.26+random.uniform(-.1,.1); L=.36*s*random.uniform(.75,1.2); b=V((x+(k-2.5)*.03,y-.01*k,z)); d=V((math.sin(a),-.1,math.cos(a))); w=.032*s; hullp(g,[b-V((w,0,0)),b+V((w,0,0)),b+d*L*.55+V((w*.9,-.02,0)),b+d*L*.55-V((w*.7,-.02,0)),b+d*L+V((math.sin(a)*.08,0,-.03))],'grassz','pl')

def moved(T,fn):
    a=set(bpy.data.objects); fn()
    for o in set(bpy.data.objects)-a: o.matrix_world=T@o.matrix_world
def zface(g,skin,gape=.30,eyes='pop',seed=5,twist=.0):
    """a skull with the skin shrunk onto it, roaring; faces -Y, chin about z -.9"""
    m2=lambda E:E+[((-c[0],)+tuple(c[1:]),r)+(((q[0][0],-q[0][1],-q[0][2]),) if q else ()) for c,r,*q in E]
    B_(g,[((0,.12,.40),(.60,.66,.54)),((0,-.10,.10),(.44,.50,.34)),((0,-.46,.335),(.20,.13,.07)),((0,-.50,-.17),(.23,.15,.12)),((0,-.50,.04),(.075,.15,.17))]+m2([((.25,-.47,.36),(.21,.14,.075),(0,-16,0)),((.37,-.38,.01),(.15,.18,.085),(0,24,0)),((.42,.02,-.02),(.10,.28,.20))]),skin,vox=.021,sm=2)
    j=-gape
    B_(g,[((twist,-.30,-.46+j),(.27,.24,.11)),((twist,-.47,-.44+j),(.17,.12,.13))]+chainE([(-.41,.0,-.10),(-.39,-.06,-.34+j*.6),(-.23+twist,-.22,-.46+j)],[.075,.085,.11])+chainE([(.41,.0,-.10),(.41,-.06,-.34+j*.6),(.25+twist,-.22,-.46+j)],[.075,.085,.11]),skin,vox=.021,sm=2)
    # strings of cheek still holding
    for s in(-1,1):
        for k in range(2): tube('sn',[(s*(.36-.05*k),-.26-.09*k,-.10),(s*(.345-.05*k),-.24-.07*k,-.26+j*.5),(s*(.35-.05*k)+twist*.7,-.22-.08*k,-.40+j)],[.030,.013,.030],g[skin],n=14,seg=7)
    B_(g,[((twist*.4,-.02,-.30+j*.45),(.31,.26,.20-j*.55))],'maw',vox=.04)
    random.seed(seed)
    for x,L in((-.21,.13),(-.145,.21),(-.07,.13),(.0,.14),(.07,.12),(.145,.22),(.21,.12)): cone('tu',V((x,-.62+1.3*x*x,-.22)),V((x*.2,0,-1)),L,.043,g['bonez'],n=8,seg=8)
    for x,L in((-.18,.17),(-.10,.11),(-.02,.12),(.06,.10),(.13,.19)): cone('tl',V((x+twist,-.56+1.3*x*x,-.36+j)),V((x*.2,0,1)),L,.041,g['bonez'],n=8,seg=8)
    for s in(-1,1): hullp(g,[(s*.02,-.635,.05),(s*.075,-.60,-.06),(s*.015,-.62,-.075),(s*.02,-.50,.03),(s*.07,-.50,-.05)],'darkz','pl')
    for s in(-1,1):
        B_(g,[((s*.215,-.455,.185),(.155,.115,.125),(0,s*-10,0))],'darkz',vox=.018,sm=2)
        if eyes=='pop' and s<0: B_(g,[((-.215,-.535,.185),(.125,.10,.125))],'eyew',vox=.014,sm=2); B_(g,[((-.195,-.630,.175),(.046,.02,.046))],'eyer',vox=.008,sm=1); B_(g,[((-.190,-.648,.173),(.019,.012,.019))],'darkz',vox=.006,sm=0)
        else: B_(g,[((s*.21,-.565,.175),(.048,.03,.042))],'glowz',vox=.009,sm=1)
