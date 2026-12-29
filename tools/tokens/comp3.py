import comp; from comp import *
def full(src,out,band='#19a7c9'):
    f=Image.open(src).convert('RGBA').resize((S,S),Image.LANCZOS); o=Image.new('RGBA',(S,S),(0,0,0,0))
    for r_,c in ((86,'#0c0f17'),(79,band),(69.5,'#0c0f17')): l=Image.new('RGBA',(S,S),h(c)+(0,)); l.putalpha(mask(r_)); o.alpha_composite(l)
    l=Image.new('RGBA',(S,S),(255,255,255,0)); l.putalpha(ImageChops.subtract(mask(75.6),mask(73.4)).point(lambda v:int(v*.32))); o.alpha_composite(l); f.putalpha(mask(68)); o.alpha_composite(f); o.save(out); return o
import os
if __name__=='__main__':
    a=token('crest','r-crest.png',out='tok-crest.png'); T=[full(f'full-{n}.png',f'tok-{n}.png') for n in ('glass','manga')]
    s=Image.new('RGB',(2000,1000),(206,182,124))
    for i,t in enumerate(T): s.paste(t,(i*1000+20,0),t); q=t.resize((110,110),Image.LANCZOS); s.paste(q,(i*1000+10,880),q); q=t.resize((60,60),Image.LANCZOS); s.paste(q,(i*1000+920,920),q)
    s.save(f'st-{sys.argv[1]}.png')
