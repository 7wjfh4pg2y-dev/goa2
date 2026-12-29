from PIL import Image,ImageDraw,ImageFont
def badge(src,num='-1'):
    """the printed -1 initiative, redrawn: number and red-sand hourglass across the token's foot"""
    m=Image.open(src).convert('RGB'); W=m.width; K=2; u=W*K/1000; L=Image.new('RGBA',(W*K,W*K),(0,0,0,0)); d=ImageDraw.Draw(L); I=(12,9,20,255)
    cx,cy=566,752; X=lambda q:[((cx+x)*u,(cy+y)*u) for x,y in q]
    def poly(q,c,w=0):
        if w: d.line(X(q+[q[0],q[1]]),fill=I,width=round(w*u),joint='curve'); [d.ellipse([((cx+x)*u-w*u/2),((cy+y)*u-w*u/2),((cx+x)*u+w*u/2),((cy+y)*u+w*u/2)],fill=I) for x,y in q]
        d.polygon(X(q),fill=c)
    gl=[(-34,-48),(34,-48),(31,-24),(9,-4),(9,4),(31,24),(34,48),(-34,48),(-31,24),(-9,4),(-9,-4),(-31,-24)]
    cap=lambda s:[(-46,s*48-9),(46,s*48-9),(46,s*48+9),(-46,s*48+9)]
    for q in (gl,cap(1),cap(-1)): poly(q,I,20)
    poly(gl,(94,14,30,255)); poly([(-28,-28),(28,-28),(7,-4),(-7,-4)],(232,32,48,255)); poly([(-29,46),(29,46),(24,26),(0,14),(-24,26)],(232,32,48,255)); poly([(-3,-6),(3,-6),(3,20),(-3,20)],(255,110,100,255)); poly([(-28,-44),(-18,-44),(-17,-26),(-24,-26)],(255,220,220,200)); poly([(-24,40),(-16,40),(-15,28),(-20,28)],(255,170,165,255))
    for s in (1,-1): poly(cap(s),(190,202,216,255)); poly([(-44,s*48-8),(44,s*48-8),(44,s*48-3),(-44,s*48-3)],(246,250,255,255)); poly([(-44,s*48+4),(44,s*48+4),(44,s*48+9),(-44,s*48+9)],(120,134,158,255))
    F=ImageFont.truetype('m.ttf',round(150*u)); d.text((506*u,(cy+2)*u),num,font=F,fill=(255,255,255,255),stroke_width=round(12*u),stroke_fill=I,anchor='rm')
    L=L.resize((W,W),Image.LANCZOS); m.paste(L,(0,0),L); return m
if __name__=='__main__': badge('full-manga-xice.png').save('full-manga-xiceb.png')
