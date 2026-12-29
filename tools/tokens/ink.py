"""data layers -> a flat, inked, cel-painted picture"""
import sys,json,numpy as np,cv2,OpenEXR
from PIL import Image
P='./'
def hx(c): c=c.lstrip('#'); return np.array([int(c[i:i+2],16)/255 for i in (0,2,4)],np.float32)
def st(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def go(n,ret=False):
    f=OpenEXR.File(P+f'p-{n}.exr'); ch={}
    for p in f.parts:
        for k,c in p.channels.items(): ch[k.split('ViewLayer.')[-1]]=c.pixels.astype(np.float32)
    meta=json.load(open(P+f'p-{n}.exr.json')); names={int(k):v for k,v in meta['names'].items()}; cam=np.array(meta['cam'],np.float32)
    g=lambda pre:next((ch[k] for k in ch if k.lower().startswith(pre.lower()) and ch[k].ndim==3),None)
    def tri(pre,s='RGB'):
        v=g(pre)
        if v is not None: return v[...,:3]
        ks=[next(k for k in ch if k.lower().startswith(pre.lower()+'.') and k.upper().endswith('.'+q)) for q in s]; return np.dstack([ch[k] for k in ks])
    def one(pre):
        k=next(k for k in ch if k.lower().startswith(pre.lower())); v=ch[k]; return v[...,0] if v.ndim==3 else v
    com=g('Combined'); al=com[...,3] if com is not None else one('Combined.A')
    alb=tri('Diffuse Color'); dd=tri('Diffuse Direct'); N=tri('Normal','XYZ'); z=one('Depth'); idx=np.rint(one('Object Index')).astype(np.int32)
    alb=np.clip(alb/np.maximum(al[...,None],.05),0,1); alb=np.where(alb<=.0031308,alb*12.92,1.055*np.power(np.maximum(alb,1e-6),1/2.4)-.055).astype(np.float32)
    H,W=al.shape; S=W/1000
    mt=np.vectorize(lambda i:names.get(int(i),''),otypes=[object])(np.arange(max(names)+2)); M=lambda *q:np.isin(idx,[i for i,m in names.items() if m in q])
    N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-4); C=N@cam   # camera space: x right, y up, z to viewer
    lit=cv2.medianBlur(np.clip(dd.mean(-1),0,1.2).astype(np.float32),5); lit=cv2.GaussianBlur(lit,(0,0),2.6*S)
    aa=.035
    b1=st(lit,.30-aa,.30+aa); b2=st(lit,.70-aa,.70+aa)
    # paint: cool dark shadow, true colour, warm light
    hsv=cv2.cvtColor(alb,cv2.COLOR_RGB2HSV)
    def shade(ds,dv,mix,t): h=hsv.copy(); h[...,1]=np.clip(h[...,1]*ds,0,1); h[...,2]*=dv; c=cv2.cvtColor(h,cv2.COLOR_HSV2RGB); return c*(1-mix)+hx(t)*mix
    dark=shade(1.12,.44,.22,'#241056'); mid=shade(1.08,.86,.0,'#000000'); hi=shade(.92,1.16,.10,'#fff0c0')
    c=dark*(1-b1[...,None])+mid*b1[...,None]; c=c*(1-b2[...,None])+np.clip(hi,0,1)*b2[...,None]
    # a cool rim from behind-right, drawn as one flat shape
    rim=st(C[...,0]*.75+C[...,1]*-.15-C[...,2]*.62,.10,.16)*(~M('fire','glow','lens','pupil'))*(1-.6*M('skin','jaw')); c=c*(1-.55*rim[...,None])+(alb*.35+hx('#8fd8ff')*.65)*.55*rim[...,None]
    # hard gleams on the hard things
    kv=np.array(meta.get('gleam',[-.42,.52,.74]),np.float32); kv/=np.linalg.norm(kv); r=C@kv
    for ms,a,o in ((M('helm','bone'),.965,.85),(M('steel','brass'),.955,.8),(M('horn','tooth','purple'),.968,.55),(M('skin','jaw'),.975,.32)): q=st(r,a,a+.012)*ms*o; c=c*(1-q[...,None])+hx('#fff6e0')*q[...,None]
    # fire: flat rings from the edge in
    fm=M('fire','glow').astype(np.uint8)
    if fm.any():
        d=cv2.distanceTransform(fm,cv2.DIST_L2,5)/S; d=cv2.GaussianBlur(d,(0,0),1.2*S); k=C[...,2]*6
        fc=np.zeros_like(c)+hx('#f0440f')
        for a,col in ((5,'#ff8a14'),(13,'#ffc92a'),(24,'#fff2a8')): q=st(d,a-.8,a+.8)[...,None]; fc=fc*(1-q)+hx(col)*q
        c=np.where(fm[...,None]>0,fc,c)
    L=M('lens')[...,None]; c=np.where(L,np.clip(alb*1.08,0,1),c); c=np.where(M('pupil')[...,None],hx('#2a0710'),c)
    # ink: where one thing passes in front of another, or a surface folds hard
    sid=idx.copy(); base={m:min(i for i,q in names.items() if q==m) for m in set(names.values())}
    for i,m in names.items():
        if m in('spot','grid'): sid[idx==i]=-9
        if m in('paint','shade'): sid[idx==i]=base['paint']
        if m in('b1','b2','b3','b4'): sid[idx==i]=base['b1']
        if m=='dark' and n=='msign': sid[idx==i]=base['dark']
        if m=='pupil': sid[idx==i]=min((j for j,q in names.items() if q=='lens'),key=lambda j:abs(j-i))
    from scipy import ndimage as nd; _,(iy,ix)=nd.distance_transform_edt(sid==-9,return_indices=True); sid=sid[iy,ix]
    sid=cv2.medianBlur(sid.astype(np.uint16),5).astype(np.int32); fire0=M('fire','glow')
    def edge(a): e=np.zeros((H,W),bool); e[:,1:]|=a[:,1:]!=a[:,:-1]; e[1:]|=a[1:]!=a[:-1]; return e
    zz=np.where(al>.5,z,50); jump=np.zeros((H,W),bool)
    for ax in (0,1): dz=np.abs(np.diff(zz,axis=ax)); q=dz>.10; jump|=np.pad(q,((1,0),(0,0)) if ax==0 else ((0,0),(1,0)))
    nb=cv2.GaussianBlur(N,(0,0),1.0*S); cr=np.zeros((H,W),bool); hn=M('horn')
    for ax in (0,1): dt=1-(nb*np.roll(nb,int(3*S),ax)).sum(-1); cr|=(dt>.42)|((dt>.17)&hn)
    small=M('tooth','purple','brass')
    def fat(e,w): w=max(1,int(round(w*S))); return cv2.dilate(e.astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(w,w)))
    sil=edge((al>.5).astype(np.uint8)); ink=np.maximum.reduce([fat(edge(sid)&(al>.4),6),fat(jump&(al>.4)&~fire0,8),fat(cr&(al>.9)&~M('fire','glow','skin','jaw'),3),fat(sil&~cv2.dilate(fire0.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool),13),fat(sil,6)]).astype(np.float32)/255
    ink=cv2.GaussianBlur(ink,(0,0),2.4*S); ink=st(ink,.40,.60)
    near=cv2.dilate((fm>0).astype(np.uint8),np.ones((int(15*S),)*2,np.uint8))>0; oth=cv2.dilate(((al>.5)&(fm==0)).astype(np.uint8),np.ones((int(9*S),)*2,np.uint8))>0; ic=np.where((near&~oth)[...,None],hx('#7a1408'),hx('#150a1c')); ink=np.where(cv2.erode(fm,np.ones((int(9*S),)*2,np.uint8))>0,0,ink)
    c=c*(1-ink[...,None])+ic*ink[...,None]; A=np.maximum(st(al,.3,.7),ink)
    # a little brush grain so it isn't sterile
    rs=np.random.RandomState(3); gr=cv2.resize(cv2.GaussianBlur(rs.randn(H//3,W//9).astype(np.float32),(0,0),1.1),(W,H),interpolation=cv2.INTER_CUBIC); c=c*(1+.05*np.clip(gr,-2,2)[...,None]*(1-ink[...,None]))
    if ret: return dict(locals())
    out=np.dstack([np.clip(c,0,1),A]); Image.fromarray((out*255+.5).astype(np.uint8)).save(P+f'r-{n}.png')
if __name__=='__main__': go(sys.argv[1])
