"""Snorri's four symbols, traced off the printed icons -> glyph.json: name -> [ [outer, hole, ...], ... ] in units (-1..1, y up)"""
import cv2,json,numpy as np; from PIL import Image
I='../../src/lib/cards/images/'; out={}; sh=np.full((620,2480,3),30,np.uint8)
for i,n in enumerate(('axe','bird','anvil','horn')):
    a=np.asarray(Image.open(I+f'rune_{n}.png').convert('RGBA')).astype(np.float32); A=cv2.copyMakeBorder(a[...,3],6,6,6,6,cv2.BORDER_CONSTANT,value=0)/255; U=cv2.resize(A,None,fx=16,fy=16,interpolation=cv2.INTER_CUBIC); U=cv2.GaussianBlur(U,(0,0),9); m=(U>.5).astype(np.uint8); cs,hi=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); H=m.shape[0]
    P=[]
    for k,c in enumerate(cs):
        if cv2.contourArea(c)<1600: continue
        q=cv2.approxPolyDP(c,11,True)[:,0].astype(float); 
        if len(q)<3: continue
        if hi[0][k][3]<0: P.append((k,[q]))
    for k,c in enumerate(cs):
        if hi[0][k][3]>=0 and cv2.contourArea(c)>1600:
            for kk,l in P:
                if kk==hi[0][k][3]: l.append(cv2.approxPolyDP(c,11,True)[:,0].astype(float))
    al=np.vstack([q for _,l in P for q in l]); lo,hi_=al.min(0),al.max(0); c0=(lo+hi_)/2; s=(hi_-lo).max()/2
    out[n]=[[((q-c0)/s*[1,-1]).round(4).tolist() for q in l] for _,l in P]; print(n,[ [len(q) for q in l] for l in out[n]])
    for l in out[n]:
        for j,q in enumerate(l): cv2.fillPoly(sh,[((np.array(q)*[1,-1]*280)+[310+620*i,310]).astype(np.int32)],(235,235,235) if j==0 else (30,30,30),cv2.LINE_AA)
json.dump(out,open('glyph.json','w')); Image.fromarray(sh).save('glyph.png')
