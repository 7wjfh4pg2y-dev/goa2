"""flat art: every piece a cut-out. one colour, one shadow edge, one line weight.  python flat.py xtg -> cut-xtg.npz"""
import sys,numpy as np,cv2,ink; from ink import hx,st
SC=sys.argv[1]; d=ink.go(SC,ret=True); al,idx,names,S,H,W=[d[k] for k in 'al idx names S H W'.split()]
C={'oakw':('#e0a45c','#b97a3c'),'redw':('#a8502e','#7c3626'),'rustm':('#e2742e','#b04e20'),'plat':('#a9b8d0','#7f90b0'),'platd':('#5f6f90','#46536f'),'brass':('#ffc83a','#d8932a'),'goldw':('#ffc83a','#d8932a'),'lume':('#fff3a0','#fff3a0'),'iron':('#2a2a44','#2a2a44'),'obs':('#262440','#262440'),'crim':('#e23a3a','#b0262e'),'dirt':('#7a4a2c','#5c3522'),'feath':('#332e4c','#262240'),'hide':('#5a5078','#443c60'),'skinp':('#f08a80','#cc625e'),'bone2':('#fff0cc','#e0c898'),'grass':('#5cb84a','#3f9038'),'grass2':('#5cb84a','#3f9038'),'leaf':('#5cb84a','#3f9038'),'blade':('#5cb84a','#3f9038'),'bladel':('#8ad85c','#5cb84a')}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); on=al>.5; rs=np.random.RandomState(4); col=np.zeros((H,W,3),np.float32); inkc=hx('#17132a'); pen=np.zeros((H,W),np.float32)
sid=cv2.medianBlur(np.where(on,idx,0).astype(np.uint16),5).astype(np.int32); K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(1,int(r*S))|1,)*2)
from scipy import ndimage as nd
for i in np.unique(sid):
    if i==0: continue
    m=sid==i; n=m.sum(); nm=names.get(int(i),''); a,b=C.get(nm,('#ff00ff','#aa00aa')); ys,xs=np.nonzero(m); a,b=(('#c4cee2','#8f9cbc') if nm=='obs' and ys.mean()<H*.30 and n>1500*S*S else (a,b)); a,b=hx(a),hx(b); y0,y1,x0,x1=max(0,ys.min()-2),ys.max()+3,max(0,xs.min()-2),xs.max()+3; bx=np.s_[y0:y1,x0:x1]; mm=m[bx].astype(np.uint8)
    w=min(np.ptp(ys),np.ptp(xs))/S; e=int(np.clip(w*.16,2,13)*S); sh=np.zeros_like(mm); 
    if e<mm.shape[0] and e<mm.shape[1]: sh[:-e,:-e]=mm[e:,e:]          # the shadow: the shape less itself slid up and left
    k=((mm>0)&(sh==0))&(n>260*S*S); c=np.where(k[...,None],b,a)
    X=xx[bx]-xs.mean(); Y=yy[bx]-ys.mean()
    if nm in('oakw','redw') and n>2200*S*S:   # two or three plain strokes of grain
        q=np.cov(np.stack([xs-xs.mean(),ys-ys.mean()])); ww,vv=np.linalg.eigh(q); u=vv[:,1]; U=X*u[0]+Y*u[1]; V=-X*u[1]+Y*u[0]; hv=np.sqrt(ww[0])*1.6; hu=np.sqrt(ww[1])*1.6
        for g in range(3): v0=(g-1)*hv*.62+rs.uniform(-.1,.1)*hv; u0=rs.uniform(-.7,.1)*hu; L=rs.uniform(.5,1.0)*hu; t=(U-u0)/L; c=np.where(((np.abs(V-v0)<2.0*S)&(t>0)&(t<1))[...,None],b,c)
    if nm=='plat' and n>9000*S*S:    # rust: a few clean blobs
        for g in range(4): j=rs.randint(len(ys)); r=rs.uniform(8,24)*S; dx,dy=xx[bx]-xs[j],yy[bx]-ys[j]; an=np.arctan2(dy,dx); c=np.where((np.hypot(dx*1.0,dy*.8)<r*(1+.13*np.sin(an*2+g)+.12*np.sin(an*3+2*g)+.07*np.sin(an*5+g)))[...,None],hx('#e2742e')*(1-k[...,None]*.25),c)
    col[bx]=np.where((mm>0)[...,None],c,col[bx])
    if n<130*S*S and nm in('brass','platd'): col[bx]=np.where((mm>0)[...,None],a,col[bx])
E_=np.zeros((H,W),np.uint8); E_[:,1:]|=(sid[:,1:]!=sid[:,:-1]); E_[1:]|=(sid[1:]!=sid[:-1]); D=cv2.distanceTransform(1-E_,cv2.DIST_L2,5)/S; so=cv2.distanceTransform((~on).astype(np.uint8),cv2.DIST_L2,5)/S
line=np.maximum((1-st(D,1.9,2.7))*on,(1-st(so,5.0,6.0))*~on); A=np.maximum(st(al,.3,.7),1-st(so,5.0,6.0)); col=col*(1-line[...,None])+inkc*line[...,None]; f=col*A[...,None]
np.savez_compressed(f'cut-{SC}.npz',b=(np.clip(f,0,1)*65535).astype(np.uint16),a=(A*65535).astype(np.uint16))
