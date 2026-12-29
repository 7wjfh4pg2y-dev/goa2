import sys,numpy as np; from PIL import Image
L=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255
for s in sys.argv[1:] or 'mside twhole marm xdeath xsmoke xr x8 xz6 msign'.split():
    b,w=L(f'full-manga_bg0-{s}.png'),L(f'full-manga_bg1-{s}.png'); a=np.clip(1-(w-b).mean(2),0,1); o=L(f'full-manga-{s}.png') if s!='msign' and s[:2]!='xt' and s not in('xz8','xz9','xzp','xzq') else b
    rgb=np.where(a[...,None]>.01,b/np.maximum(a,.01)[...,None],0); solid=a>.995
    print(s,'cover %.2f'%a.mean(),'solid diff max %.3f'%np.abs(b-o)[solid].max())
    if s!='msign' and s[:2]!='xt' and s not in('xz8','xz9','xzp','xzq'):
        import cv2; k=cv2.erode(solid.astype(np.uint8),np.ones((13,13),np.uint8))>0; b=np.where(k[...,None],o,b)
    d=(np.abs(b-o).max(2)>.05)&solid; ys,xs=np.nonzero(d); print('   differing px',d.sum(), (xs.min(),xs.max(),ys.min(),ys.max()) if len(xs) else '')
    np.savez_compressed(f'cut-{s}.npz',b=(b*65535).astype(np.uint16),a=(a*65535).astype(np.uint16))
