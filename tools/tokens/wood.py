"""real wood: limbs that kink, fork and taper, carved with bark, melted into ONE body"""
from trees import *
from mathutils import noise as NZ
def kink(a,b,n,amp,seed):
    """a crooked way from a to b"""
    random.seed(seed); a,b=V(a),V(b); L=(b-a).length; return [a.lerp(b,i/n)+(V((random.gauss(0,1),random.gauss(0,.6),random.gauss(0,1)))*amp*L*math.sin(math.pi*i/n) if 0<i<n else V((0,0,0))) for i in range(n+1)]
def fork(P,R,seed,kids=3,spread=.8,L=.55,rk=.62,depth=1,up=(0,0,0),amp=.10,t0=.45):
    """a limb and what grows off it: [(points, radii)]"""
    random.seed(seed); out=[(P,R)]; S=spline(P,24)
    if depth<=0: return out
    tot=sum((S[i+1]-S[i]).length for i in range(len(S)-1))
    for k in range(kids):
        t=t0+(.96-t0)*(k+random.uniform(.2,.8))/kids; i=min(int(t*24),22); d=(S[i+1]-S[i]).normalized(); s=V((random.gauss(0,1),random.gauss(0,.45),random.gauss(0,1))); s=(s-d*s.dot(d)).normalized(); e=(d+s*spread*random.uniform(.7,1.3)+V(up)).normalized(); r=lerp1(R,t)*rk; l=tot*L*random.uniform(.7,1.15)*(1.15-t*.5)
        out+=fork(kink(S[i],S[i]+e*l,4,amp,seed*13+k),[r,r*.62,r*.12],seed*7+k+1,max(2,kids-1),spread,L,rk,depth-1,up,amp,.35)
    return out
def wood(g,limbs,mt,vox=.017,ridges=9,deep=.30,twist=2.2,name='wood',smooth=1,seed=0,lum=1.0):
    vs=[];fs=[]; SG=26
    for li,(P,R) in enumerate(limbs):
        S=spline([V(p) for p in P],max(14,int(sum((V(P[i+1])-V(P[i])).length for i in range(len(P)-1))/.035))); n=len(S); T=(S[1]-S[0]).normalized(); ref=V((0,1,0)) if abs(T.y)<.8 else V((1,0,0)); N=(ref-T*ref.dot(T)).normalized(); b0=len(vs); k=max(3,round(ridges*min(1,(max(R)/.20))**.7))
        for i,p in enumerate(S):
            t=(S[min(i+1,n-1)]-S[max(i-1,0)]).normalized(); N=(N-t*N.dot(t)).normalized(); B=t.cross(N); f=i/(n-1); r=lerp1(R,f)
            for j in range(SG):
                a=2*math.pi*j/SG; w=NZ.noise(V((math.cos(a)*1.1+li*3.1,math.sin(a)*1.1+seed,f*n*.055)))*1.6; h=abs(math.sin(k*a/2+twist*f+li+w))**.55; lump=NZ.noise(V((p.x*2.6+li,p.y*2.6,p.z*2.6+seed)))*.22; vs.append(p+(N*math.cos(a)+B*math.sin(a))*r*(1-deep+deep*1.25*h+lump*lum))
        for i in range(n-1):
            for j in range(SG): q=(j+1)%SG; fs.append((b0+i*SG+j,b0+i*SG+q,b0+(i+1)*SG+q,b0+(i+1)*SG+j))
        fs.append(tuple(b0+j for j in range(SG))[::-1]); fs.append(tuple(b0+(n-1)*SG+j for j in range(SG)))
    o=mesh(name,vs,fs,g[mt],True); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m.use_smooth_shade=True
    if smooth: s=o.modifiers.new('s','SMOOTH'); s.iterations=smooth; s.factor=.5
    return o
def leaves(g,C,seed,mt,ll=.17,den=230,droop=.5,wind=(0,0,0),name='leaf',core=.80):
    """one crown out of many heads [(centre, radius)]: single body, leaf edges only where they show"""
    random.seed(seed); v=[];f=[]; W=V(wind); ga=math.pi*(3-math.sqrt(5)); u_,q_=UV_,UF_
    for c,r in C:
        c=V(c); k=len(v); v+=[V(p)*r*core+c for p in u_]; f+=[tuple(int(i)+k for i in q) for q in q_]; n=int(den*(r/.4)**2)
        for i in range(n):
            z=1-2*(i+.5)/n; q=math.sqrt(1-z*z); t=ga*i+random.uniform(-.5,.5); u=V((q*math.cos(t),q*math.sin(t),z))
            if u.y>.35: continue
            p=c+u*r*random.uniform(.78,1.10)
            if any((p-V(c2)).length<r2*.80 for c2,r2 in C if c2!=tuple(c)): continue
            ax=(u*.75+V((0,0,-droop))+W+V((random.gauss(0,.30),random.gauss(0,.2),random.gauss(0,.25)))).normalized(); s=ax.cross(u); s=s.normalized() if s.length>.05 else V((1,0,0)); L=ll*random.uniform(.7,1.3); w=L*.27; k=len(v); nn=s.cross(ax)
            v+=[p,p+ax*L*.45+s*w,p+ax*L*.5+nn*w*.3,p+ax*L*.45-s*w,p+ax*L-nn*w*.3]; f+=[(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+2),(k+2,k+4,k+3)]
    return mesh(name,v,f,g[mt])
def grass(g,n,seed,x=(-1.8,1.8),y=(-1.1,.6),z=lambda x,y:-.55,h=(.25,.6),lean=.35,mt='blade',w0=.026):
    random.seed(seed); v=[];f=[]
    for i in range(n):
        a,b=random.uniform(*x),random.uniform(*y); p=V((a,b,z(a,b)-.06)); H=random.uniform(*h); l=random.gauss(lean,.25); w=w0*random.uniform(.7,1.2); k=len(v)
        for j in range(5): t=j/4; q=p+V((l*H*t*t*1.3,-.06*t,H*t*(1-.18*abs(l)*t))); ww=w*(1-t)**.7; v+=[q-V((ww,0,0)),q+V((ww,0,0))]
        f+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(4)]
    return mesh('grass',v,f,g[mt])
