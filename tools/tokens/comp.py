import sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance
S=960; C=S/2; U=S/176
def hx(r,cx=C,cy=C,u=U): return [(cx+r*u*math.cos(math.pi/3*i-math.pi/2),cy+r*u*math.sin(math.pi/3*i-math.pi/2)) for i in range(6)]
def rad(stops,cx,cy,r):
    im=Image.new('RGB',(240,240)); p=im.load()
    for y in range(240):
        for x in range(240):
            d=min(1,math.hypot(x/240-cx,y/240-cy)/r)
            for (a,ca),(b,cb) in zip(stops,stops[1:]):
                if d<=b: f=(d-a)/(b-a); p[x,y]=tuple(round(ca[i]+(cb[i]-ca[i])*f) for i in range(3)); break
    return im.resize((S,S),Image.BICUBIC)
def h(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))
def mask(r):
    m=Image.new('L',(S*2,S*2)); ImageDraw.Draw(m).polygon([(2*x,2*y) for x,y in hx(r)],fill=255); return m.resize((S,S),Image.LANCZOS)
BG={'crest':([(0,h('#ffd76a')),(.45,h('#f0862a')),(1,h('#8a2a14'))],.5,.45,.62),'side':([(0,h('#ff9a3a')),(.4,h('#c8341f')),(1,h('#3a0d2a'))],.5,.45,.68),'above':([(0,h('#fff0a0')),(.38,h('#ffa552')),(.7,h('#c8569a')),(1,h('#4b3aa0'))],.5,.66,.74)}
def token(n,src,band='#19a7c9',out=None,glow=None):
    a=Image.open(src).convert('RGBA').resize((S,S),Image.LANCZOS); al=a.getchannel('A')
    st,cx,cy,r=BG[n]; f=rad(st,cx,cy,r).convert('RGBA')
    ray=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(ray)
    if n!='above':
        for i in range(16):
            t=i*math.pi/8+.2; d.polygon([(cx*S,cy*S)]+[(cx*S+1200*math.cos(t+q),cy*S+1200*math.sin(t+q)) for q in (-.085,.085)],fill=(255,244,200,46))
        f.alpha_composite(ray.filter(ImageFilter.GaussianBlur(1)))
    if n=='above':
        for (x,y,r),c in (((.12,.86,.20),'#ffd9b0'),((.30,.97,.20),'#ffd9b0'),((.62,1.0,.22),'#ffd9b0'),((.86,.86,.19),'#ffd9b0'),((.10,.20,.13),'#9a6cc8'),((.24,.10,.13),'#9a6cc8'),((.88,.22,.15),'#9a6cc8')):
            d.ellipse([(x-r)*S,(y-r*.8)*S,(x+r)*S,(y+r*.8)*S],fill=h(c)+(235,))
        f.alpha_composite(ray.filter(ImageFilter.GaussianBlur(1)))
    sh=Image.new('RGBA',(S,S),(40,8,6,0)); sh.putalpha(ImageChops.offset(al.filter(ImageFilter.GaussianBlur(1)),16,22).point(lambda v:int(v*.42))); f.alpha_composite(sh)
    f.alpha_composite(a)
    o=Image.new('RGBA',(S,S),(0,0,0,0)); d=ImageDraw.Draw(o)
    for r_,c in ((86,'#0c0f17'),(79,band),(69.5,'#0c0f17')):
        l=Image.new('RGBA',(S,S),h(c)+(0,)); l.putalpha(mask(r_)); o.alpha_composite(l)
    l=Image.new('RGBA',(S,S),(255,255,255,0)); l.putalpha(ImageChops.subtract(mask(75.6),mask(73.4)).point(lambda v:int(v*.32))); o.alpha_composite(l)
    f.putalpha(mask(68)); o.alpha_composite(f)
    if out: o.save(out)
    return o
if __name__=='__main__':
    rd=sys.argv[1]; J=[j.split(':') for j in sys.argv[2:]]  # name:ref
    s=Image.new('RGB',(660*len(J),1340),(206,182,124)); 
    for i,(n,rf) in enumerate(J):
        o=token(n,f'r-{n}.png',out=f'tok-{n}.png'); s.paste(Image.open(f'ref-{rf}.png').resize((480,480)),(i*660+90,0)); q=o.resize((640,640),Image.LANCZOS); s.paste(q,(i*660+10,490),q)
        x=i*660+90
        for z in (52,82,150): k=o.resize((z,z),Image.LANCZOS); s.paste(k,(x,1160),k); x+=z+40
    s.save(f'round-{rd}.png')
