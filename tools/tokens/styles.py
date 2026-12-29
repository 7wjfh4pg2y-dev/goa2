IC=('xk1','xk2','xk3','xk4','xi1','xi2','xi3','xi4','xi5','xi6')
ICD=dict(xk1='#122a72',xk2='#122a72',xk3='#1a2470',xk4='#122a72',xi1='#2a2a80',xi2='#1a4080',xi3='#142a6a',xi4='#1c3a7a',xi5='#24307a',xi6='#1c3a7a')
RKD=dict(xq1='#0c1450',xq2='#0c1450',xq3='#141048',x7='#5c1846',x8='#2a3a5a',x1='#5c1846',x2='#1f5f92',x3='#3a1a7a',x4='#5a4a5e',x5='#7a2a3a',x6='#0a424e')
RK=('xq1','xq2','xq3','x7','x8','x1','x2','x3','x4','x5','x6')
import os,sys,numpy as np,cv2; from PIL import Image, ImageDraw
import ink; from ink import hx,st,P
from scipy import ndimage as nd
SC=sys.argv[2] if len(sys.argv)>2 else 'crest'; d=ink.go(SC,ret=True); c,al,C,idx,sid,names,alb,lit,z,fm,M,S,H,W,edge=[d[k] for k in 'c al C idx sid names alb lit z fm M S H W edge'.split()]
if SC in('side','mside','mskull','mbomb'):   # snip the hair-thin fire tips, close pinholes in the mouth
    f0=fm>0; k7=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(17*S)|1,)*2); f1=cv2.morphologyEx(f0.astype(np.uint8),cv2.MORPH_OPEN,k7)>0
    Lf,nf=nd.label(f1); sz=nd.sum(f1,Lf,range(1,nf+1)); f1=np.isin(Lf,[j+1 for j in range(nf) if sz[j]>900*S*S]); rm=f0&~f1; al=np.where(rm,0,al); fm=f1.astype(np.uint8)
    fl,fn_=nd.label(al>.5); fs_=nd.sum(al>.5,fl,range(1,fn_+1)); al=np.where(np.isin(fl,[j+1 for j in range(fn_) if fs_[j]<700*S*S]),0,al)
    hl,hn_=nd.label(al<.5); hs_=nd.sum(al<.5,hl,range(1,hn_+1)); hole=np.isin(hl,[j+1 for j in range(hn_) if hs_[j]<9000*S*S])
    mid_=min([i for i,m in names.items() if m=='maw'] or [min(names)]); al=np.where(hole,1,al).astype(np.float32); sid=np.where(hole,mid_,np.where(rm,0,sid)); idx=np.where(hole,mid_,np.where(rm,0,idx)); alb=np.where(hole[...,None],hx('#6a0a12'),alb).astype(np.float32); c=np.where(hole[...,None],hx('#4a0810'),c).astype(np.float32); lit=np.where(hole,.4,lit).astype(np.float32); M=lambda *q:np.isin(idx,[i for i,m in names.items() if m in q])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rs=np.random.RandomState(7)
R=68/176*W; cx=cy=W/2
# face hexagon: distance to the frame, and mask
hd=np.min([R*np.cos(np.pi/6)-((xx-cx)*np.cos(a)+(yy-cy)*np.sin(a)) for a in np.pi/3*np.arange(6)],axis=0)
def blur(a,s): return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def noise(s,sx=None): n=blur(rs.randn(H//2,W//2),s/2) if sx is None else cv2.GaussianBlur(rs.randn(H//2,W//2).astype(np.float32),(0,0),sigmaX=sx/2,sigmaY=s/2); n=cv2.resize(n,(W,H)); return n/n.std()
def save(rgb,name): Image.fromarray((np.dstack([np.clip(rgb,0,1),np.ones((H,W))])*255).astype(np.uint8)).save(P+f'full-{name}{"" if SC=="crest" else "-"+SC}.png')
def glass():
    ar={i:int(((sid==i)&(al>.5)).sum())/S/S for i in names}; TINY=[i for i,m in names.items() if ar[i]<(330 if m in('tooth','purple','brass','horn') else 420)]; NOS=np.isin(idx,[i for i,m in names.items() if m=='dark'])&((np.abs(yy/H-.573)<.022)&(np.abs(xx/W-.5)<.07)|(SC!='crest')&(xx/W>.72)); TINY+=[i for i,m in names.items() if m=='dark' and ar[i]<1200]
    lab=np.zeros((H,W),np.int32); nx=1; keep=[]   # one label per pane
    fx,fy={'crest':(W*.5,H*.40)}.get(SC,(W*.62,H*.56)); ang=np.arctan2(yy-fy,xx-fx); rad=np.hypot(xx-fx,yy-fy)
    bg=al<.5; w=ang+.05*np.sin(rad/(70*S)); sec=np.floor((w+np.pi)/(2*np.pi)*22).astype(int); ring=np.digitize(rad+22*S*np.sin(sec*2.4),[190*S,300*S,400*S]); lab[bg]=1+(sec*4+ring)[bg]; nx=200
    size={'skin':1500,'jaw':1500,'helm':3400,'wing':5200,'bone':4200,'horn':99999,'steel':5000,'leather':2500,'purple':99999,'tooth':99999,'brass':99999,'lens':99999,'glow':1500,'fire':1500,'tongue':99999,'maw':99999,'dark':99999}
    for i,m in names.items():
        if m in('spot','pupil') or i in TINY: continue
        q=(sid==i)&(al>=.5); a=int(q.sum())
        if a<(330 if m in('tooth','purple','brass','horn') else 420)*S*S: continue
        ys,xs=np.nonzero(q); F=np.stack([xs/S,ys/S],1); k=max(1,round(a/S/S/size.get(m,3000)))
        if m=='horn':       # a pane per ring of the horn
            dark=blur((alb.mean(-1)<.42)&q,1.2*S)>.3; body=nd.binary_opening(q&~dark,iterations=int(2*S)); L,n=nd.label(body); 
            if n: 
                sz=nd.sum(body,L,range(1,n+1)); L=np.where(np.isin(L,[j+1 for j in range(n) if sz[j]>260*S*S]),L,0)
                _,(iy,ix)=nd.distance_transform_edt(L==0,return_indices=True); L=L[iy,ix]; lab[q]=nx+L[q]; nx+=n+2
            else: lab[q]=nx; nx+=1
            continue
        if k==1: lab[q]=nx; nx+=1; continue
        ft=np.concatenate([F,C[q]*np.sqrt(size[m])*.55,lit[q][:,None]*np.sqrt(size[m])*.45],1).astype(np.float32); st_=ft[::max(1,len(ft)//9000)]; cv2.setRNGSeed(5)
        _,_,ct=cv2.kmeans(st_,k,None,(3,30,.5),2,cv2.KMEANS_PP_CENTERS); D=((ft[:,None,:2]-ct[None,:,:2])**2).sum(-1) if len(ft)*k<4e6 else None
        best=np.zeros(len(ft),int); bd=np.full(len(ft),1e18,np.float32)
        for j in range(k): dj=((ft-ct[j])**2).sum(1); q2=dj<bd; best[q2]=j; bd[q2]=dj[q2]
        lab[q]=nx+best; nx+=k+1
    # round off the cuts, swallow slivers
    for sm in (7,5):
        best=np.zeros((H,W),np.int32); bv=np.zeros((H,W),np.float32)
        for l,o in enumerate(nd.find_objects(lab+1)):
            if o is None or l==0: continue
            p=int(4*sm*S); o=(slice(max(0,o[0].start-p),o[0].stop+p),slice(max(0,o[1].start-p),o[1].stop+p)); v=blur(lab[o]==l,sm*S*.62); q=v>bv[o]; bv[o][q]=v[q]; best[o][q]=l
        lab=best
        cc=np.zeros_like(lab); n0=0
        for l,o in enumerate(nd.find_objects(lab+1)):
            if o is None: continue
            L,n=nd.label(lab[o]==l); cc[o][L>0]=L[L>0]+n0; n0+=n
        sz=np.bincount(cc.ravel()); small=sz[cc]<150*S*S; _,(iy,ix)=nd.distance_transform_edt(small,return_indices=True); lab=cc[iy,ix]
    n=lab.max()+1; cnt=np.maximum(np.bincount(lab.ravel(),minlength=n),1); mean=lambda a:np.bincount(lab.ravel(),a.ravel(),n)/cnt
    base=c.copy(); bgc=np.zeros((H,W,3),np.float32); t=np.clip(rad/(430*S),0,1)[...,None]
    bgc=np.where(t<.45,hx('#fff0a0')*(1-t/.45)+hx('#ffb02e')*t/.45,hx('#ffb02e')*(1-(t-.45)/.55)+hx('#c2410f')*(t-.45)/.55); 
    if SC!='crest': bgc=np.where(t<.35,hx('#ff8a3a')*(1-t/.35)+hx('#d3222f')*t/.35,hx('#d3222f')*(1-(t-.35)/.65)+hx('#5a1040')*(t-.35)/.65)
    base=np.where((al<.5)[...,None],bgc,base)
    col=np.stack([mean(base[...,k]) for k in range(3)],1).astype(np.float32); hs=cv2.cvtColor(col[None],cv2.COLOR_RGB2HSV)[0]
    j=rs.randn(n,3); hs[:,0]=(hs[:,0]+j[:,0]*5)%360; hs[:,1]=np.clip(hs[:,1]*1.25+.04*j[:,1],0,1); own=np.zeros(n,int); vals=[(np.bincount(lab[(sid==i)&(al>.5)],minlength=n),m) for i,m in names.items()]; top=np.argmax(np.stack([v for v,_ in vals]),0); mm=np.array([m for _,m in vals])[top]; lift=np.array([{'tooth':.97,'horn':.84,'jaw':.92,'skin':.76,'wing':.76,'purple':.74,'helm':.52,'bone':.36,'lens':.97,'glow':.95,'fire':.95,'brass':.85,'steel':.74}.get(m,.2) for m in mm]); lift=np.where(np.stack([v for v,_ in vals]).max(0)<cnt*.4,.2,lift); hs[:,2]=np.clip(np.maximum(hs[:,2]*1.12+.05,lift+.35*(hs[:,2]-.5))+j[:,2]*.075,.17,1); hs[:,0]=np.where(mm=='tooth',42,hs[:,0]); hs[:,1]=np.where(mm=='tooth',.2,hs[:,1]); col=cv2.cvtColor(hs[None].astype(np.float32),cv2.COLOR_HSV2RGB)[0]
    g=col[lab]
    # light through hand-made glass: a tilt per pane, streaks, seeds, a burn at the lead
    mx,my=mean(xx),mean(yy); th=rs.rand(n)*6.28; rr=np.sqrt(cnt/np.pi); tilt=((xx-mx[lab])*np.cos(th)[lab]+(yy-my[lab])*np.sin(th)[lab])/rr[lab]; g=g*(1+.16*tilt[...,None])
    s1,s2,s3=noise(5*S,34*S),noise(34*S,5*S),noise(15*S); w3=rs.randint(0,3,n)[lab]; sw=np.where(w3==0,s1,np.where(w3==1,s2,s3)); bl=noise(20*S); g=g*(1+.11*sw+.10*bl)[...,None]; 
    e=np.zeros((H,W),bool); e[:,1:]|=lab[:,1:]!=lab[:,:-1]; e[1:]|=lab[1:]!=lab[:-1]; dl=cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5)/S
    mid=np.clip(dl/16,0,1)[...,None]; g=g*(.62+.38*mid)+.10*mid*mid*hx('#fff4d0')*g.max(-1,keepdims=True)
    g*= (1.14-.24*np.clip(np.hypot(xx-cx,yy-cy*.92)/(480*S),0,1)**2)[...,None]
    # painted-on detail: pupils, nostrils, snout spots
    for m,co in (('pupil','#1b0610'),('spot','#3a1788'),('nos','#120620')): q=st(blur(nd.binary_dilation(NOS,iterations=int(6*S)) if m=='nos' else M(m),1.6*S),.35,.65)[...,None]; g=g*(1-q)+hx(co)*q
    # lead came: heavier round the silhouettes, rounded, catching light
    os=np.where(al<.5,0,np.where(np.isin(sid,TINY),-1,sid)); _,(iy,ix)=nd.distance_transform_edt(os==-1,return_indices=True); os=os[iy,ix]; oe=edge(os); od=cv2.distanceTransform((~oe).astype(np.uint8),cv2.DIST_L2,5)/S; wv=1+.12*noise(9*S)
    l1=1-st(dl,2.9,3.5); l2=1-st(od/wv,5.2,5.9); lead=np.maximum(l1,l2); hgt=np.maximum(np.sqrt(np.clip(1-(dl/3.6)**2,0,1))*.7,np.sqrt(np.clip(1-(od/6)**2,0,1))); hgt=blur(hgt,.8*S)
    gy,gx=np.gradient(hgt); sp=st(np.clip(-(gx+gy)*S*4,0,1),.45,.9); lc=hx('#120e16')+sp[...,None]*hx('#8d93a8')*.5; g=g*(1-lead[...,None])+lc*lead[...,None]
    glow=np.dstack([blur(np.clip(g[...,k]-.55,0,1)*(1-lead),16*S) for k in range(3)]); g=1-(1-np.clip(g,0,1))*(1-.75*glow)
    save(g,'glass')
def carved(col,XP,tone):
    """each plate gets marks of its own: grain along its length; on the spirit totem, bands and beads that follow its outline"""
    WD=('redw','tealw','cyanw','oakw'); LQ=('lacw','lacb','lacc','f0','f1','f2','f3','f4','f5','f6'); on=al>.5
    n0=noise(1.15*S,26*S); n0b=noise(3*S,60*S); knots=noise(20*S); dA=cv2.distanceTransform((~edge(sid)).astype(np.uint8),cv2.DIST_L2,5)/S
    for i,nm in names.items():
        if nm not in WD+LQ: continue
        m=(idx==i)&on; ys,xs=np.nonzero(m)
        if len(ys)<60*S*S: continue
        y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; bx=np.s_[y0:y1,x0:x1]; mm=m[bx]; cx_,cy_=xs.mean(),ys.mean(); q=np.cov(np.stack([xs-cx_,ys-cy_])); w_,v_=np.linalg.eigh(q); u=v_[:,1]; X=xx[bx]-cx_; Y=yy[bx]-cy_; U=X*u[0]+Y*u[1]; V_=-X*u[1]+Y*u[0]; tb=tone[bx]; d_=dA[bx]
        if nm in WD:
            mu=(U+W/2+13*i)%(W-2); mv=(V_+.010/S*0+3*S*np.sin(U/(38*S)+i)+W/2+29*i)%(H-2); g=cv2.remap(n0,mu.astype(np.float32),mv.astype(np.float32),cv2.INTER_LINEAR); gb=cv2.remap(n0b,mu.astype(np.float32),mv.astype(np.float32),cv2.INTER_LINEAR)
            lim=(.62 if SC=='xth' else 1.05) if nm in('redw','oakw') else 1.75 if nm=='tealw' else 2.3; k=st(g,lim,lim+.45)*np.clip(1.15-tb*.55,.3,1)*(d_>2.5)*mm; XP[bx]=np.maximum(XP[bx],k*(.85 if nm!='cyanw' else .5)); c=col[bx]; k2=(st(-g,1.1,1.6)*(tb>.3)*mm*(.40 if nm!='cyanw' else .25))[...,None]; c=c*(1-k2)+np.clip(c*1.5+.06,0,1)*k2; k3=(st(gb,.7,1.0)*mm*.30*(nm!='cyanw'))[...,None]; col[bx]=c*(1-k3)+c*np.array([.62,.55,.62],np.float32)*k3
            # nicks along the edge
            k4=st(knots[bx]+.6*g,1.7,1.9)*(d_<6)*mm; XP[bx]=np.maximum(XP[bx],k4*.8)
        elif nm in('lacw','lacb','lacc') and SC=='xt3':
            area=len(ys)/S/S; dm=cv2.distanceTransform(np.pad(mm,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1]/S; mx=dm.max(); c=col[bx]; P_=[hx(z) for z in ('#ff4a86','#ffd23a','#2ce0d0','#b060ff','#ff8e30','#5ef08a')]; h=(i*7)%6; lit_=np.where(tb>.3,1,.62)[...,None]
            def put(k,co): nonlocal c; k=(k*mm)[...,None]; c=c*(1-k)+co*lit_*k
            if mx>9: put(st(dm,5.2,6.0)*(1-st(dm,7.6,8.4)),P_[h])
            if mx>15:   # a string of beads on the next ring in
                a_=np.arctan2(Y,X); r_=np.hypot(X,Y); s_=np.cumsum(np.ones(1)); ring=np.abs(dm-12.2); th=(np.round(xx[bx]/(8.6*S))*8.6*S,np.round(yy[bx]/(8.6*S))*8.6*S); 
                cn=(((np.abs(dm-12.2)<.7)&mm).astype(np.uint8)); py,px=np.nonzero(cn); 
                if len(py):
                    o_=np.argsort(np.arctan2(py+y0-cy_,px+x0-cx_)); py,px=py[o_],px[o_]; last=None; B=np.zeros(mm.shape,np.uint8); keep=[]
                    for a1,b1 in zip(py,px):
                        if all((a1-a2)**2+(b1-b2)**2>(8.2*S)**2 for a2,b2 in keep): keep.append((a1,b1)); cv2.circle(B,(int(b1),int(a1)),max(1,int(round(2.6*S))),255,-1,cv2.LINE_AA)
                    put(B/255.,P_[(h+1)%6])
            if mx>22: put(st(dm,17,17.8)*(1-st(dm,20,20.8)),P_[(h+2)%6])
            if mx>27: put(st(dm,24.5,25.3)*(st(np.sin(U/(4.2*S)),-.1,.3)*(1-st(dm,30,30.8))+st(dm,33,34)),P_[(h+3)%6])
            col[bx]=c
        elif nm[0]=='f' and SC=='xt3':   # barbs of the feather
            z=np.abs(((U*np.sign(u[1]+1e-6)*-1+np.abs(V_)*1.1)/(7.5*S))%1-.5); k=(1-st(z,.10,.20))*(np.abs(V_)>2.2*S)*(d_>2)*mm; XP[bx]=np.maximum(XP[bx],k*.34*np.clip(1.25-tb*.6,.4,1))
    if SC in('xta','xtb','xtc','xtd','xte','xtf','xth'):   # iron that has lived outdoors: rust running from the bolts, scratches, chewed edges
        im=M('plat','platd')&on; n1_=noise(15*S)+.6*noise(4*S); bl=cv2.dilate(M('brass','rustm').astype(np.uint8),np.ones((int(11*S),)*2)); dr=np.zeros_like(bl,np.float32); k_=np.zeros((int(70*S),3),np.float32); k_[int(35*S):]=1; dr=cv2.filter2D(bl.astype(np.float32),-1,k_/k_.sum())
        q=st(n1_+2.6*dr*(noise(3*S,30*S)*0+st(noise(26*S,2.2*S),-.2,.8)),1.35,1.45)*im; col=col*(1-.88*q[...,None])+(hx('#7a3018')*(1-st(tone,.3,.36)[...,None])+hx('#c8622c')*st(tone,.3,.36)[...,None])*.88*q[...,None]; q2=st(n1_,2.1,2.2)*im; col=col*(1-.8*q2[...,None])+hx('#f0a058')*.8*q2[...,None]
        XP=np.maximum(XP,st(noise(1.1*S,16*S)+.25*noise(50*S),2.4,2.8)*im*.85); XP=np.maximum(XP,st(noise(2.0*S),2.2,2.6)*st(noise(26*S),.0,.8)*(M('plat','platd','rustm','brass')&on)*.85); q=((dA>2.4)*(dA<4.6+1.8*noise(6*S))*(M('plat','platd','rustm')&on)*(tone>.4)*.7)[...,None]; col=col*(1-q)+hx('#f6e6cc')*q
    if SC=='xth':   # the fine pen: contour strokes through every half-tone, crossed in the dark, stipple into the light
        bm_=M('plat','platd','rustm','redw','oakw','brass','goldw','iron','feath','hide','skinp','bone2','dirt','crim')&on; ts=blur(tone,3.5*S); g_=5.4*S
        def ln(ang,gap,w): a=np.radians(ang); q=(xx*-np.sin(a)+yy*np.cos(a))/(gap*S)+.30*noise(26*S); return 1-st(np.abs(q%1-.5)-w,-.05,.05)
        fe=cv2.distanceTransform((~edge(sid)).astype(np.uint8),cv2.DIST_L2,5)/S; sha=np.clip(1-fe/17,0,1)*st(-C[...,0]*.4+C[...,1]*.2+.55,-.2,.6)
        XP=np.maximum(XP,ln(-52,6.2,np.clip(.36-.62*ts,0,.25))*bm_*(ts<.58)*.92); XP=np.maximum(XP,ln(34,6.0,np.clip(.24-1.15*ts,0,.20))*bm_*(ts<.21)*.92); XP=np.maximum(XP,ln(-52,5.2,.20*np.clip(sha*2-1.15,0,1))*M('plat','rustm','oakw')*on*.85); XP=np.maximum(XP,ln(12,6.4,np.clip(.34-.5*blur(st(C[...,1],-.2,.9)*tone,6*S),0,.24))*M('dirt')*on*.8)
        w_=(xx*.80+yy*.60)/S+23*(sid%5); q=((((w_%151)<20)|(((w_+36)%151)<6))*M('plat')*on*(tone>.42))[...,None]; col=col*(1-.72*q)+hx('#eef6ff')*.72*q
        XP=np.maximum(XP,st(noise(1.3*S),2.05,2.35)*st(noise(18*S),-.3,.8)*(M('plat','rustm','dirt')&on)*.9); cr2=np.abs(noise(15*S)+.30*noise(3.2*S)); XP=np.maximum(XP,(1-st(cr2,.014,.034))*st(noise(40*S),.35,.7)*(M('plat','platd','rustm')&on)*.92)
        k9=(1-st(ts,.02,.075))*bm_*1.; col=col*(1-.95*k9[...,None])+hx('#0c0914')*.95*k9[...,None]
        q=((dA>1.6)*(dA<3.0+1.2*noise(5*S))*(st(C[...,1]*.7-C[...,0]*.5,-.35,.1))*bm_*(tone>.3)*.8)[...,None]; col=col*(1-q)+hx('#fff2d6')*q
    if SC=='xt4':
        pm=M('tealw','cyanw')&on; ch=noise(5*S)+.55*noise(2*S)+.45*np.clip(1-dA/9,0,1)*2; q=st(ch,2.15,2.25)*pm; rim=st(ch,1.98,2.08)*pm*(1-q); wd=hx('#6a2a20')*(1-st(tone,.3,.36)[...,None]*.0)+hx('#7a3a1c')*st(tone,.30,.36)[...,None]*.6; col=col*(1-q[...,None])+wd*q[...,None]; XP=np.maximum(XP,rim*.75); hl=st(noise(1.2*S,1.2*S),2.3,2.7)*pm*.0; XP=np.maximum(XP,hl)
        cr_=np.abs(noise(9*S,30*S))<.035; XP=np.maximum(XP,st(blur((cr_&M('bone2')&on).astype(np.float32),.8*S),.3,.6)*.6)
    return col,XP
def manga():
    li=lit+.10*noise(8*S)*0;
    if SC[0]=='g': li=np.where(M('hair'),np.maximum(li,.62),np.where(M('eye'),1,li)).astype(np.float32)
    tone=np.clip(li,0,1)
    if SC=='xth': tone=np.where(M('plat','platd','rustm','redw','oakw','brass','goldw'),np.maximum(tone*.92+.08,.10),tone).astype(np.float32)
    if SC in('xtd','xte','xtf','xth'): tone=np.where(M('skinp'),np.maximum(tone,.46),np.where(M('feath','hide'),np.maximum(tone,.13),tone)).astype(np.float32)
    if SC in('xtd','xte','xtf','xth'): tone=np.where(M('plat'),np.minimum(tone,.70),tone).astype(np.float32)
    if SC=='xt9': tone=np.where(M('glac','glab','frost'),np.maximum(tone,.115-.10*M('glab')*(tone<.03)*(yy>H*.40)),tone).astype(np.float32)
    if SC in('xt5','xt6','xzp','xzq'): tone=np.where(M('f1'),tone*.74,tone).astype(np.float32)
    if SC=='xt4': tone=np.where(M('obs'),np.minimum(tone,.5),tone)
    if SC=='xt4': tone=np.where(M('tealw','cyanw','redw','goldw','bone2'),np.maximum(tone,.15),tone).astype(np.float32)
    if SC=='xt3': tone=np.where(M('f0','f1','f2','f3','f4','f5','f6','lacw','lacb','lacc','goldw'),np.maximum(tone,.27),tone).astype(np.float32)
    # pen direction: round the form
    vx,vy=-C[...,1],-C[...,0]; vx=blur(vx,3*S); vy=blur(vy,3*S); m=np.hypot(vx,vy)+1e-5; flat=m<.12; vx=np.where(flat,.7,vx/m); vy=np.where(flat,-.7,vy/m)
    n0=cv2.resize(rs.rand(int(H/2.1/S*1),int(W/2.1/S*1)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); acc=n0.copy(); N_=22
    for sg in (1,-1):
        px,py=xx.copy(),yy.copy()
        for k in range(N_):
            ax=cv2.remap(vx.astype(np.float32),px,py,cv2.INTER_LINEAR); ay=cv2.remap(vy.astype(np.float32),px,py,cv2.INTER_LINEAR); px=px+sg*ax*2.0*S; py=py+sg*ay*2.0*S; acc+=cv2.remap(n0,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    acc/=2*N_+1; mu=blur(acc,9*S); sd=np.sqrt(blur((acc-mu)**2,9*S)); h=(acc-mu)/(sd+1e-5)          # evenly dense strokes
    fire=(fm>0)|M('lens','pupil','furn'); dens=np.where(tone<.12,-.05,np.where(tone<.55,-.40-(tone-.12)*1.3,-1.12-(tone-.55)*2.6)); dens=blur(dens,2*S)
    hat=st(dens-h,-.10,.18)*(~fire)*(al>.5)*(1-(SC!='crest')*(.62*M('horn','gold','tooth')+.35*(M('horn')&(yy>H*.6))))
    if SC[0]=='t': hat=hat*(1-M('plate','rust','wood')*st(tone,.10,.45)*.93)*(1-.6*M('steel'))
    if SC in('marm','mfizz','kskull','kpetal','kvent','kspill','gdeath','gholy','gsmoke','gvanish') or SC[0]=='n': hat=0*hat if SC[0]=='n' else hat*np.clip(1-M('hull','trim','panel','iron','orb','dead','steel','au','aud','ball','brass','glass','rimg','pearl','bone2','hair')*np.where(tone>.16,1,.35)-M('s0','s1','s2','shadow','eye','hair')*1.0,0,1)*(1-.5*M('dirt','sand'))
    if SC[0]=='x': hat=hat*np.where(M('lume','clay','pink','pinkb','crim','crimb','pine','pineb','banana','vine','lumen','earth','turf','blade','bladel','icea','iceb','frost','leafa','leafb','leafc','moss','oakw','rustm','plat','platd','hide','feath','skinp','redw','tealw','cyanw','goldw','lacw','lacb','lacc','f0','f1','f2','f3','f4','f5','f6','fd'),0,np.where(M('gemm','gemb'),0,np.where(M('glac','glab','slate','slateb','obs','warm'),(.5*(tone<.30) if SC in RK else .55),np.where(M('sbark'),.75*(tone<.42),1))))*np.where(M('fog','fog2'),np.where(M('fog')&(tone<.22),.38,0),np.where(M('brass'),.35,np.where(M('bone2'),np.where(tone>.30,0,.75),np.where(M('dirt'),.45,np.where(M('lacq'),.4,np.where(M('ball','steel')&(SC=='xsmoke'),np.where(tone>.2,.12,.42),1))))))
    if SC in('xt5','xt6','xt9','xzp','xzq','xta','xtb','xtc','xtd','xte','xtf','xth'):
        hq=st(dens-h,-.10,.18); hat=np.where(M('oakw','rustm','plat','platd','redw','tealw','cyanw','goldw','f1','iron','frost','glab','glac')&(al>.5),hq*np.where(tone<.42,np.where(M('glab','glac'),.0,.85),np.where(M('f1','iron')&(tone<.80),.55,0)),hat); hat=np.where(M('glab','glac')&(al>.5)&(tone<.10),hq*.6,hat)
    if SC=='xt4': hat=np.where(M('redw','tealw','cyanw','goldw','clay')&(al>.5),(st(dens-h,-.10,.18)*np.where(M('redw'),.8,np.where(tone<.30,.55,.0))),hat)
    if SC[:2]=='xz': hat=hat*np.where(M('glac','glab'),.5*(tone<.26) if SC=='xz5' else 0,1)*(~M('bolt'))
    hat=hat*(1-.85*M('paint','shade','petal','puff')-M('b0','b1','b2','b3','b4','orb','yolk','bolt')*1.0)
    # flat anime colour, two tones + deep blacks
    hv=cv2.cvtColor(alb,cv2.COLOR_RGB2HSV)
    def sh(ds,dv,mx,t): q=hv.copy(); q[...,1]=np.clip(q[...,1]*ds,0,1); q[...,2]=np.clip(q[...,2]*dv,0,1); a=cv2.cvtColor(q,cv2.COLOR_HSV2RGB); return a*(1-mx)+hx(t)*mx
    b1=st(tone,.30,.34)[...,None]; b2=(st(tone,.80,.84)*(~M('dirt','sand')))[...,None]; col=sh(1.1,.62,.16,'#1a1446')*(1-b1)+sh(1.12,1.04,0,'#000000')*b1; col=col*(1-b2)+sh(.62,1.35,.18,'#ffffff')*b2
    q=(M('bone','helm','dark','iron','dsteel','hole','bore','shell')*(1-st(tone,.16,.22)))[...,None]; col=col*(1-q)+hx('#0c0914')*q
    deep=(1-st(tone,.02,.05))*blur((C[...,2]<.45)*(al>.5),2*S)*(~fire); col=col*(1-.9*deep[...,None])+hx('#0c0914')*.9*deep[...,None]
    if SC[0]=='t':   # weathered iron: dark rust blooms, a paler flake inside, bare steel where the edges knock
        mm_=M('plate','rust'); n1_=noise(17*S)+.55*noise(5*S); q=(st(n1_,1.12,1.20)*mm_)[...,None]; col=col*(1-q)+col*np.array([.60,.42,.40],np.float32)*q
        q=(st(n1_,2.05,2.12)*mm_)[...,None]; col=col*(1-.75*q)+hx('#f0a04a')*.75*q
        ee=edge(sid); de=cv2.distanceTransform((~ee).astype(np.uint8),cv2.DIST_L2,5)/S; q=((st(de,3.0,3.8)*(1-st(de+2.6*noise(6*S),7.5,8.5)))*mm_*(tone>.45))[...,None]; col=col*(1-q)+hx('#ffd9a8')*q
        q=M('furn')[...,None]; f3=np.clip((yy-H*.2)/(H*.5),0,1)[...,None]; col=np.where(q,np.maximum(col,hx('#ffcf2a')),col)
    if SC[0]=='g': q=(M('s0','s1','s2')*(1-b1[...,0])*.62)[...,None]; col=col*(1-q)+np.clip(alb*np.array([.80,.80,.98],np.float32),0,1)*q
    if SC[0]=='n':   # comic shading: dots across the turn of the light, a hot or cold rim from behind
        dot=np.hypot(((xx+yy)/(9*S)*.7071)%1-.5,((xx-yy)/(9*S)*.7071)%1-.5); tt=np.clip((blur(tone,10*S)-.12)/.5,0,1); q=((dot<np.clip(.62*(1-tt),0,.6))&(tone>.30)&~fire)[...,None]*1.0; col=col*(1-q*.55)+col*np.array([.55,.45,.62],np.float32)*q*.55
        rc=hx('#ff7a1e') if SC in('ncomet','niron') else hx('#8ff0ff'); q=(st(C[...,0]*.80+C[...,1]*.45-C[...,2]*.62,.40,.46)*(~fire)*(al>.5)*.85)[...,None]; col=col*(1-q)+rc*q
    # hard white glints
    k=np.array([-.42,.52,.74]); k/=np.linalg.norm(k); r=C@k
    for ms,a in ((M('helm','bone','steel','brass','iron','dsteel'),.978),(M('horn','tooth','purple','orb','dead','hull','trim','yolk','au','aud','ball','pearl','gem','rimg'),.982),(M('skin','jaw'),.988)): q=st(r,a,a+.004)*ms; col=col*(1-q[...,None])+q[...,None]
    # skin: every scale ruled off
    g1=alb.mean(-1); dg=blur(g1,3.2*S)-blur(g1,.8*S); sc=st(dg,.016,.034)*M('skin','jaw')*(1-.75*st(tone,.85,.95)); rg=st(blur((alb.mean(-1)<.42)*M('horn'),.9*S),.3,.6)
    if SC[0]=='x':   # worn iron and bone: scratches, pits, chipped edges; the folds of the smoke inked
        me=M('ball','steel','iron','brass'); sx=st(noise(1.1*S,17*S)+.25*noise(50*S),2.35,2.75)*me*(tone>.12); pt=st(noise(2.0*S),2.1,2.5)*st(noise(30*S),.0,.9)*M('ball','iron'); XP=np.maximum(sx,pt)*.9; XP=np.maximum(XP,st(noise(1.4*S,12*S),2.5,2.9)*M('bone2')*.8)
        sf=cv2.dilate((d['cr']&M('fog','fog2')).astype(np.uint8),np.ones((2,2),np.uint8)); XP=np.maximum(XP,st(blur(sf,.9*S),.30,.62)*np.where(M('fog2'),.45,.9)*np.clip(1.25-blur(tone,5*S)*1.15+.35*noise(22*S),0,1))
        ee=edge(sid); de=cv2.distanceTransform((~ee).astype(np.uint8),cv2.DIST_L2,5)/S; q=((st(de,3.2,3.9)*(1-st(de+2.6*noise(6*S),6.5,7.5)))*M('ball','iron','steel')*(tone>.35))[...,None]; col=col*(1-q*.8)+hx('#cfdcf0')*q*.8
        ts=blur(tone,2.2*S)
        for m_,cs in ((M('fog'),('#6f8fb0','#b4cbdc','#e6eeee','#ffffff')),(M('fog2'),('#2f6474','#4a8794','#74adb2','#a9d4cf'))):
            z=np.zeros_like(col)+hx(cs[0])
            for lv,c_ in zip((.10,.42,.78),cs[1:]): q=st(ts,lv-.05,lv+.05)[...,None]; z=z*(1-q)+hx(c_)*q
            col=np.where(m_[...,None],z,col)
        for nm,cs in {'oakw':('#3c2018','#84502a','#c98a48','#f8cf8a'),'rustm':('#30101a','#7c3018','#c8602a','#f8b468'),'plat':('#1e2338','#525e80','#98a6c2','#eef4fc'),'platd':('#121428','#30384f','#5a6680','#a2b2cc'),'hide':('#120e1e','#2c2438','#54465e','#8c7a94'),'feath':('#0c0a16','#1e1a30','#383350','#6c6690'),'skinp':('#5a1c30','#b04a50','#e88880','#ffd0c0'),'redw':('#260c18','#6a2222','#b04c2c','#f0a05c'),'tealw':('#0a3040','#17686c','#33a898','#a8f0d0'),'cyanw':('#0c4a86','#189ccc','#4fdcee','#c8fbff'),'goldw':('#7a3410','#d88a1a','#ffcf3e','#fff8c8'),'lacw':('#0e0824','#1e1248','#38247c','#7a62d8'),'lacb':('#0c0826','#1c1450','#30248a','#7a6af0'),'lacc':('#081c3c','#10427a','#1c78b8','#7cd8ff'),'fd':('#0c0828','#140c3a','#1e1450','#3a2a80'),'f0':('#b85a08','#f0a010','#ffd23a','#fff4b0'),'f1':('#a02c10','#ee5e18','#ff8e30','#ffd694'),'f2':('#8a0c44','#de2058','#ff4a7c','#ffb4c8'),'f3':('#54107c','#a028cc','#cc50ec','#f2b4ff'),'f4':('#22187c','#4a34dc','#6e62ff','#c0baff'),'f5':('#0a3c80','#1280d4','#2cb4f4','#b0ecff'),'f6':('#0a5a50','#10a888','#2ce0b0','#c0ffe4'),'bark':('#3a1f22','#6e4030','#a56a42','#e2ab72'),'leafa':('#14502e','#2f8a34','#63bd3a','#c6ec62'),'leafb':('#0c3a2c','#1c6632','#3a9440','#86cc52'),'leafc':('#4a8a24','#86c430','#c8ec52','#f6ffa8'),'pink':('#a83a78','#ee7aae','#ffb4d2','#fff0f4'),'pinkb':('#6a1e5a','#b8407e','#e8709e','#ffb0c8'),'crim':('#6a0a20','#c41a2a','#f2442e','#ffa05a'),'crimb':('#3c0820','#7e1026','#b41e2c','#ea5038'),'pine':('#12504a','#2a8a5a','#5cc068','#ccf08a'),'pineb':('#0a2a30','#155040','#2c7c50','#6cba66'),'barkr':('#3c1c24','#7c3e2c','#b86a40','#f2b478'),'barkk':('#1c1628','#453a50','#7c6c7c','#cdbab0'),'barkb':('#5a3440','#a8705a','#d8a47a','#f8d6a4'),'barkf':('#3e2420','#80502e','#bc8444','#f6cc82'),'clay':('#8a5a34','#c08a4c','#e6bc74','#fbe4a8'),'stone':('#3a3e58','#6a7490','#a0acc0','#e6edf4'),'turf':('#163c22','#28602a','#3f8a30','#6ab83a'),'blade':('#1c5426','#3f8a2c','#86c23a','#d8f06a'),'bladel':('#4a8a26','#9ccc38','#d8f060','#fcffb8'),'nut':('#2a1614','#5a3420','#94603a','#dca86a'),'lumen':('#e8f89a','#f8ffd0','#ffffff','#ffffff'),'earth':('#1c1222','#33212e','#4c3238','#6c4a48'),'banana':('#a8640e','#f0a81a','#ffd83a','#fff6a0'),'bananb':('#4a3a10','#8a7a1e','#c0b030','#e6e070'),'pbark':('#5a3024','#a8683a','#dca45e','#ffe2a4'),'wbark':('#43263c','#875450','#c48c70','#fbdcae'),'sbark':('#2f7a70','#6fcf9a','#c4f7b8','#ffffe6'),'vine':('#1c5a2a','#4a9a32','#86cc48','#c8f07a'),'moss':('#2c5a2a','#5a9434','#94c848','#d8f08a'),'glac':('#070a28','#195c92','#54c0dc','#ecfffb'),'glab':('#050824','#114078','#3494c4','#b8f0f4'),'obs':('#08060f','#171a30','#36446c','#a9c8ea'),'warm':('#3a2638','#7c5a50','#bc9068','#f2d8a4'),'gemm':('#5a1478','#b430c4','#f474dc','#ffe6fa'),'gemb':('#2e0c56','#6c1e9c','#b444c8','#f49cec'),'slate':(('#1d1836','#4c5078','#949fc0','#eef2fb') if SC in RK else ('#2a2c4a','#525e80','#95a5be','#e2eaf4')),'slateb':(('#151128','#35365c','#666f98','#b4bfda') if SC in RK else ('#20223c','#3a4464','#66769a','#aebcd4')),'icea':('#0a3f6e','#1684b4','#4fcfe0','#f0fffe') if SC[:2]=='xk' else ('#0c5a6c','#1c9c9c','#5fdcc6','#e2fff4'),'iceb':('#07285c','#105c9c','#2fa2d0','#c4f2f8') if SC[:2]=='xk' else ('#0a4660','#127f8c','#36bcae','#a8f6e0'),'frost':('#5f8fc0','#a4cbe6','#dcf0f8','#ffffff')}.items():
            m_=M(nm)
            if not m_.any(): continue
            z=np.zeros_like(col)+hx(cs[0]); tz=blur(tone,1.2*S)*(.86 if nm=='obs' and SC in RK else 1)
            for lv,c_ in zip((.10,.40,.74),cs[1:]): q=st(tz,lv-.03,lv+.03)[...,None]; z=z*(1-q)+hx(c_)*q
            col=np.where(m_[...,None],z,col)
        dn=np.maximum(np.abs(C-np.roll(C,1,0)).max(-1),np.abs(C-np.roll(C,1,1)).max(-1))>.09
        if SC in RK+IC or SC[:2]=='xz' or SC=='xt9': Cb=blur(C,.8*S); dn=np.maximum(np.abs(Cb-np.roll(Cb,int(2*S),0)).max(-1),np.abs(Cb-np.roll(Cb,int(2*S),1)).max(-1))>np.where(M('obs'),.19,.21 if SC in('x8','xq1','xq2','xq3') else .62 if SC=='xt9' else .30)
        if SC in RK+IC or SC[:2]=='xz' or SC=='xt9':   # keep the lines that go somewhere, drop the crumbs
            n_,L_,q_,_=cv2.connectedComponentsWithStats((dn&(al>.5)).astype(np.uint8),connectivity=8); wd_=np.hypot(q_[:,2],q_[:,3]); ok=wd_>(48 if SC in('x7','x8','xq1','xq2','xq3')+IC or SC[:2]=='xz' else 34)*S; ok[0]=False; dn=ok[L_]
        bl=(np.abs(C-blur(C,2.5*S)).max(-1)>.10)&M('leafa','leafb','leafc'); XP=np.maximum(XP,st(blur(bl.astype(np.float32),.8*S),.5,.8)*np.clip(1.05-tone,0,.8)*(SC in('xpalm','xsprout')))
        cz=cv2.dilate((dn&M('glac','glab','slate','slateb','obs','warm','gemm','gemb','icea','iceb','stone')).astype(np.uint8),np.ones((3,3),np.uint8)); cz=cv2.dilate(cz,np.ones((int(4*S)+1,)*2,np.uint8)) if SC[:2]=='xk' else cz; XP=np.maximum(XP,st(blur(cz,.8*S),.3,.6)*.92); cz=(d['cr']&M('leafa','leafb','leafc','banana')).astype(np.uint8); XP=np.maximum(XP,st(blur(cz,.8*S),.35,.7)*np.clip(1.2-tone,.15,.85))
        ee=edge(sid)|(dn&M('glac','glab','slate','slateb','obs','warm','gemm','gemb','icea','iceb')); de=cv2.distanceTransform((~ee).astype(np.uint8),cv2.DIST_L2,5)/S; q=((st(de,2.6,3.2)*(1-st(de+2.2*noise(6*S),4.8,5.6)))*M('glac','glab','slate','slateb','obs','warm','gemm','gemb','icea','iceb')*(tone>.25))[...,None]; col=col*(1-q*.75)+hx('#f4fbff')*q*.75   # knocked, light-catching edges
        if SC=='xice':   # light raked through the crystal; colder and deeper towards the foot
            w_=(xx*.80+yy*.60)/S; q=(((w_%97)<13)|(((w_+31)%97)<4))*M('icea','iceb')*(tone>.18); q=blur(q.astype(np.float32),.8*S)[...,None]; col=col*(1-.42*q)+hx('#f2fffb')*.42*q
            q=(np.clip((yy-H*.52)/(H*.30),0,.55)*M('icea','iceb'))[...,None]; col=col*(1-q)+col*np.array([.42,.62,.92],np.float32)*q
        if SC in IC:   # depth in the ice: light raked through it, colder below and in the shade, a bright skin at the edges, frost blown on top
            ic=M('icea','iceb'); w_=(xx*.80+yy*.60)/S+6*noise(60*S); q=(((w_%97)<12)|(((w_+31)%97)<4)|(((w_+58)%173)<7))*ic*(tone>.18); q=blur(q.astype(np.float32),.8*S)[...,None]; col=col*(1-.45*q)+hx('#f2fffb')*.45*q
            q=(np.clip((yy-H*.50)/(H*.32),0,.38)*ic)[...,None]; col=col*(1-q)+col*np.array([.42,.62,.95],np.float32)*q; q=(np.clip(1-blur(tone,2*S)*2.4,0,1)*ic*.45)[...,None]; col=col*(1-q)+hx(ICD[SC])*q
            di=cv2.distanceTransform((~edge(sid)).astype(np.uint8),cv2.DIST_L2,5)/S; q=(np.clip(1-(di-2)/11,0,1)**1.4*ic*np.clip(tone*1.5,.10,.75))[...,None]; col=col*(1-q)+hx('#e6fff8')*q
            q=(st(noise(3*S)+.6*noise(12*S),1.6,1.9)*ic*(tone>.3)*.6)[...,None]; col=col*(1-q)+q; q=M('bolt')[...,None]; col=np.where(q,1.,col)
        if SC=='xice': q=M('bolt')[...,None]; col=np.where(q,1.,col); q=(np.clip(blur(M('bolt').astype(np.float32),4*S)*1.2,0,.5)*M('icea','iceb'))[...,None]; col=col*(1-q)+q
        if SC in('xa','xb','xc','xg','xp','xw','xo','xr','xf'):
            wd=M('wbark','pbark','barkr','barkk','barkb','barkf'); z1_=z.mean(-1) if z.ndim==3 else z; z1_=np.where(al>.5,z1_,0).astype(np.float32); wt_=(al>.5).astype(np.float32); bz=lambda r_:blur(z1_,r_)/np.maximum(blur(wt_,r_),1e-3); zz=z1_; cv_=np.clip((zz-bz(3.2*S))*60,-1,1)*wd; cv2_=np.clip((zz-bz(9*S))*22,-1,1)*wd   # grooves lie deeper than what is round them
            XP=np.maximum(XP,st(cv_*(.62 if SC=='xo' else 1),.12,.28)*.92); dn2=np.maximum(np.abs(C-np.roll(C,2,0)).max(-1),np.abs(C-np.roll(C,2,1)).max(-1)); XP=np.maximum(XP,st(blur((dn2>.42).astype(np.float32),.7*S),.35,.6)*M('pbark')*.9); XP=np.maximum(XP,st(cv2_,.45,.75)*(tone<.35)*.85); hat=hat*np.where(wd,np.where(tone<.3,.55,.12),1); lf=M('leafa','leafb','leafc','pink','pinkb','crim','crimb','pine','pineb')*(SC not in('xa','xb')); nl=np.abs(C-blur(C,1.8*S)).max(-1); XP=np.maximum(XP,st(blur(nl,.7*S),.16,.26)*lf*np.clip(1.15-tone,.12,.9)*(.55 if SC in('xp','xw','xo') else 1))
            q=(st(-cv_,.10,.30)*(tone>.45)*.55)[...,None]; col=col*(1-q)+hx('#ffe9c0')*q
            if SC=='xc': q=(np.clip(1-tone*2.2,0,1)*M('wbark')*.35)[...,None]; col=col*(1-q)+hx('#2a1240')*q
            if SC=='xa': q=(st(C[...,0]*.75+C[...,1]*.30-C[...,2]*.35,.30,.38)*M('pbark')*.8)[...,None]; col=col*(1-q)+hx('#ffd06a')*q
            if SC=='xc': q=(st(-C[...,0]*.75+C[...,1]*.35-C[...,2]*.38,.30,.38)*M('wbark')*.8)[...,None]; col=col*(1-q)+hx('#ffb060')*q   # the low sun behind it
        if SC[:2]=='xz':   # the ice is a true render, laid down in brush-sized tones; everything else stays cel and pen
            B=cv2.resize(cv2.imread(P+f'b-{SC}.png',cv2.IMREAD_UNCHANGED),(W,H),interpolation=cv2.INTER_CUBIC); B=B[...,:3][...,::-1].astype(np.float32)/255; b8=(np.clip(B,0,1)*255).astype(np.uint8)
            for _ in range(3): b8=cv2.bilateralFilter(b8,0,26,5*S)
            lab=cv2.cvtColor(b8.astype(np.float32)/255,cv2.COLOR_RGB2LAB); Lm=lab[...,0]/100; ic=M('glac','glab')&(al>.5); lo,hi_=np.percentile(Lm[ic],(3,97)); Lm=np.clip((Lm-lo)/(hi_-lo),0,1); wq_=.70 if SC=='xz9' else .20 if SC in('xzp','xzq') else .52; Lm=(wq_*Lm+(1-wq_)*np.clip(.18+.95*np.clip(-.50*Cb[...,0]+.62*Cb[...,1]+.36*Cb[...,2]+.10,0,1)-.10*(M('glab')),0,1)+(M('glac')*.14-M('glab')*.08)*(SC in('xz9','xzp','xzq'))) if SC not in('xzp','xzq') else np.clip(.20*Lm+(.80*(.33+.95*np.clip(-.50*Cb[...,0]+.62*Cb[...,1]+.36*Cb[...,2]+.06,0,1)))+M('glac')*.08-M('glab')*.07,.24,1) if SC in('xz8','xz9','xzp','xzq') else Lm; Lm=.5+.5*np.sign(Lm-.5)*np.abs(2*Lm-1)**.70; Lm=np.clip(Lm,0,1)**(1.12 if SC=='xz4' else 1.25 if SC=='xz5' else 1.10 if SC in('xz6','xz7','xz8','xz9','xzp','xzq') else 1.32)*(1-.30*np.clip((yy-H*.52)/(H*.26),0,1)); n_=7; u=Lm*n_; k_=np.floor(u); fr_=u-k_; Lq=(k_+st(fr_,.5-.16,.5+.16))/n_
            Lm=.72*Lq+.28*Lm; T_=[(0,'#0a1450'),(.16,'#1b4a9c'),(.36,'#3f9ae0'),(.58,'#92daf8'),(.78,'#dcf6ff'),(1,'#ffffff')] if SC in('xz4','xz5') else [(0,'#07123c'),(.18,'#10488a'),(.38,'#2a9cd2'),(.60,'#74dcf2'),(.80,'#d2f8ff'),(1,'#ffffff')] if SC in('xz6','xz7','xz8','xz9','xzp','xzq') else [(0,'#050a26'),(.18,'#0b2c5c'),(.40,'#1878a4'),(.62,'#46c4d6'),(.82,'#b4f4f0'),(1,'#ffffff')]; z=np.zeros_like(col)
            for (a0,c0),(a1,c1) in zip(T_,T_[1:]): q=((Lm>=a0)&(Lm<=a1))[...,None]; f_=((Lm-a0)/(a1-a0))[...,None]; z=np.where(q,hx(c0)*(1-f_)+hx(c1)*f_,z)
            own=np.clip(b8.astype(np.float32)/255,0,1); kw_=.12 if SC in('xzp','xzq') else .38; z=z*(1-kw_)+np.clip(own*1.08,0,1)*kw_; warm=np.clip((B[...,0]-B[...,2]-.04)*5,0,1)[...,None]*(SC not in('xzp','xzq')); z=z*(1-warm)+own*warm
            if SC in('xz2','xz4','xz5','xz6','xz7','xz8','xz9','xzp','xzq'):   # fire shut in the ice: white at the heart, red light soaking outward
                wm=((warm[...,0]>.5)&ic).astype(np.uint8); wm=cv2.morphologyEx(wm,cv2.MORPH_CLOSE,np.ones((int(9*S),)*2)); wf=blur(wm.astype(np.float32),1.2*S); g_=(np.clip(blur(wf,9*S)*1.15+blur(wf,20*S)*.35,0,.85) if SC in('xz6','xz7','xz8','xz9','xzp','xzq') else np.clip(blur(wf,34*S)*1.5+blur(wf,12*S)*.9,0,.92))[...,None]; z=z*(1-g_)+((z*np.array([.30,.45,.95],np.float32)*.62+hx('#0b3fd0')*.38) if SC=='xz5' else (z*np.array([1.0,.34,.42],np.float32)*.55+hx('#ff3a1e')*.45))*g_; dd_=cv2.distanceTransform(wm,cv2.DIST_L2,5)/S; q=st(wf,.35,.6)[...,None]; q1=st(dd_,2.2,4.4)[...,None]; q2=st(dd_,5.2,8.0)[...,None]; z=z*(1-q)+((hx('#18b4ff' if SC=='xz5' else '#ff4a1c')*(1-q1)+hx('#9ff4ff' if SC=='xz5' else '#ffc05a')*q1)*(1-q2)+hx('#ffffff' if SC=='xz5' else '#fffbe6')*q2)*q
            col=np.where(ic[...,None],z,col); G_=cv2.GaussianBlur(cv2.cvtColor(B,cv2.COLOR_RGB2LAB)[...,0]/100,(0,0),1.3*S); wt_=ic.astype(np.float32); ln_=G_-blur(np.where(ic,G_,0).astype(np.float32),6*S)/np.maximum(blur(wt_,6*S),1e-3)
            q=st(-ln_,.050,.105)*ic; n2_,L2_,s2_,_=cv2.connectedComponentsWithStats((q>.4).astype(np.uint8),connectivity=8); ok2=np.hypot(s2_[:,2],s2_[:,3])>30*S; ok2[0]=False; q=q*cv2.dilate(ok2[L2_].astype(np.uint8),np.ones((3,3))); XP=np.where(ic,np.maximum(XP*.92,q*(0 if SC in('xzp','xzq') else .80)*(1-warm[...,0])),XP); q=(st(ln_,.06,.13)*ic*(1-warm[...,0])*(.35 if SC in('xzp','xzq') else .8))[...,None]; col=col*(1-q)+hx('#f6ffff')*q
        if SC in RK:   # shade picks up the sky behind, stone darkens to the foot, pits and hairline cracks
            rk=M('glac','glab','slate','slateb','obs','warm'); sh=hx(RKD[SC])*.55+hx('#1a1440')*.45; q=(np.clip(1-blur(tone,2*S)*2.6,0,1)*rk*.42)[...,None]; col=col*(1-q)+sh*q
            q=(np.clip((yy-H*.50)/(H*.34),0,1)*rk*.42)[...,None]; col=col*(1-q)+col*(hx(RKD[SC])*.6+.12)*q
            q=(st(noise(9*S)+.5*noise(3*S),.9,1.0)*rk*(tone>.25)*.22)[...,None]; col=col*(1-q)+col*np.array([.55,.55,.72],np.float32)*q
            XP=np.maximum(XP,st(noise(2.1*S),2.2,2.6)*st(noise(26*S),.0,.8)*rk*.85)
            z1=d['z']; z1=(z1[...,0] if z1.ndim==3 else z1); z1=np.where(al>.5,z1,0).astype(np.float32); wt_=(al>.5).astype(np.float32); hp=lambda r_:z1-blur(z1,r_)/np.maximum(blur(wt_,r_),1e-3); g1,g2=hp(3.0*S)*60,hp(8*S)*24
            if SC in('x7','x8','xq1','xq2','xq3'):   # whatever sits behind its neighbours falls into shade, broad then close
                g3=np.clip(hp(34*S)*2.6,0,1); g4=np.clip(hp(15*S)*5,0,1); q=(np.clip(g3*.5+g4*.4,0,.62)*(.62 if SC[:2]=='xq' else 1)*rk)[...,None]; col=col*(1-q)+hx('#1c1236')*q
            if SC[:2]=='xq':   # ice, not stone: light held under the thin edges, a faint rake through the lit planes
                ic=M('glac','glab'); di=cv2.distanceTransform((~edge((al>.5).astype(np.uint8))).astype(np.uint8),cv2.DIST_L2,5)/S; q=(np.clip(1-di/46,0,1)**1.3*ic*np.clip(.25+tone,.2,.85)*.62)[...,None]; col=col*(1-q)+hx('#7ff0ea')*q
                w_=(xx*.80+yy*.60)/S+16*noise(40*S); q=(((w_%83)<7)|(((w_+31)%83)<2.5))*ic*(tone>.35)*.30; q=blur(q.astype(np.float32),.8*S)[...,None]; col=col*(1-q)+hx('#f2fffb')*q
            gm1=st(g1,.16,.34)*rk; n_,L_,q_,_=cv2.connectedComponentsWithStats((gm1>.4).astype(np.uint8),connectivity=8); ok=np.hypot(q_[:,2],q_[:,3])>40*S; ok[0]=False; XP=np.maximum(XP,gm1*cv2.dilate(ok[L_].astype(np.uint8),np.ones((3,3)))*.9); XP=np.maximum(XP,st(g2,.5,.8)*(tone<.35)*rk*.8); q=(st(-g1,.12,.32)*(tone>.40)*rk*.6)[...,None]; col=col*(1-q)+hx('#f6fbff')*q
        if SC in('xz4','xz5'):   # hard-frozen ground: the earth gone blue, rime on everything that faces the sky
            dm=M('dirt')&(al>.5); g_=col.mean(-1); z=np.zeros_like(col)
            for (a0,c0),(a1,c1) in zip([(0,'#0c1034'),(.12,'#232c62'),(.30,'#465aa0'),(.60,'#8fa8dc')],[(.12,'#232c62'),(.30,'#465aa0'),(.60,'#8fa8dc'),(1.01,'#e4f0ff')]): q=((g_>=a0)&(g_<a1))[...,None]; f_=((g_-a0)/(a1-a0))[...,None]; z=np.where(q,hx(c0)*(1-f_)+hx(c1)*f_,z)
            col=np.where(dm[...,None],z,col); q=(st(C[...,1]+.05*noise(26*S),.74,.90)*dm)[...,None]; col=col*(1-q)+(hx('#7f9fd8')*(1-st(tone,.3,.5)[...,None])+hx('#dcecff')*st(tone,.3,.5)[...,None])*q
        if SC[:2]=='xt' and SC!='xtree': col,XP=carved(col,XP,tone)
        if SC=='xt9':   # ice by hand: glare raked across each face, cracks, pits, a bright skin along the lit edge
            ic=M('glac','glab')&(al>.5); w_=(xx*.78+yy*.62)/S+37*(sid%7); q=(((w_%118)<15)|(((w_+30)%118)<5))*ic*(tone>.30); q=blur(q.astype(np.float32),.6*S)[...,None]; col=col*(1-.62*q)+hx('#f2ffff')*.62*q
            q=(np.clip((yy-H*.50)/(H*.32),0,.40)*M('glab'))[...,None]; col=col*(1-q)+col*np.array([.45,.60,.95],np.float32)*q
            n1_=noise(26*S); n2_=noise(5*S); ck=np.abs(n1_+.22*n2_); gate=st(noise(60*S),.15,.6); XP=np.maximum(XP,(1-st(ck,.018,.040))*gate*ic*.92); q=((st(ck,.045,.06)*(1-st(ck,.09,.11)))*gate*ic*(tone>.3)*.7)[...,None]; col=col*(1-q)+hx('#ffffff')*q
            XP=np.maximum(XP,st(noise(1.9*S),2.3,2.7)*st(noise(28*S),.0,.8)*ic*.85)
            fm_=M('frost')&(al>.5); q=((tone<.34)*fm_*1.)[...,None]; col=col*(1-q)+hx('#8fb0e4')*q; q=((tone>=.34)*(tone<.66)*fm_*1.)[...,None]; col=col*(1-q)+hx('#cfe0f8')*q
        gm=M('lume')
        if gm.any():
            gc,gh=(hx('#ff5a48'),hx('#fff2dc')) if SC in('xq1','xq2','xzp','xzq','xt9') else (hx('#3fe0ff'),hx('#e8fdff')) if SC not in('xtree','xtb','xtd','xte','xtf','xth') else (hx('#ffd23a'),hx('#fffbd0')); gb=np.clip(blur(gm.astype(np.float32),15*S)*2.0+blur(gm.astype(np.float32),5*S)*.6,0,.85)*(~gm)*(al>.5); col=col*(1-gb[...,None])+(1-(1-col)*(1-gc*.9))*gb[...,None]; gd=cv2.distanceTransform(gm.astype(np.uint8),cv2.DIST_L2,5)/S; q=st(gd,4.5,8)[...,None]; q0=st(gd,1.2,3)[...,None]; ge_=hx('#b0102e') if SC in('xq1','xq2','xzp','xzq','xt9') else hx('#0f8fe0') if SC not in('xtree','xtb','xtd','xte','xtf','xth') else hx('#ff9a14'); col=np.where(gm[...,None],(ge_*(1-q0)+gc*q0)*(1-q)+gh*q,col); XP=XP*(~gm); hat=hat*(~gm); ge=cv2.distanceTransform((~gm).astype(np.uint8),cv2.DIST_L2,5)/S; XP=np.maximum(XP,(1-st(ge,2.4,3.4))*(~gm)*(al>.5))
        if SC=='xsmoke': q=(np.clip((yy-H*.58+14*S*noise(30*S))/(H*.22),0,.5)*M('ball','brass','steel','shadow'))[...,None]; col=col*(1-q)+hx('#c9dde4')*q   # the pot sinks into its own mist
        fl=(np.clip(blur(((fm>0)).astype(np.float32),13*S)*1.5,0,.75)*(~fire)*(al>.5)*M('bone2','ball','steel','tooth','shadow','iron'))[...,None]; col=col*(1-fl)+(1-(1-col)*(1-hx('#ff4a10')))*fl   # firelight spilling over the edges
    # wing: veins and torn creases from noise ridges
    v=noise(13*S,20*S); ve=np.zeros((H,W),np.float32)
    for jx,jy,sd0 in () if SC[0]=='t' else (((.279,.342,0),(.719,.342,1)) if SC=='crest' else ((.27,.45,2),)):
        q=(xx<W/2) if sd0==0 else (xx>=W/2) if sd0==1 else (xx>-1); a_=np.arctan2(yy-jy*H,xx-jx*W)+.03*noise(24*S); r_=np.hypot(xx-jx*W,yy-jy*H)/S; kk=150; ai=(a_+np.pi)/(2*np.pi)*kk; ii=np.floor(ai).astype(int)%kk; s0=30+rs.rand(kk)*190; ln=50+rs.rand(kk)*150; u_=np.clip((r_-s0[ii])/ln[ii],0,1); w_=.34*np.sin(np.pi*u_)*(rs.rand(kk)[ii]<.7); w_=np.minimum(w_,2.6/np.maximum(r_*2*np.pi/kk,.5)); ve=np.maximum(ve,((np.abs(ai%1-.5)<w_)&q)*1.)
    ve=blur(ve,.7*S)*M('wing'); scr=st(noise(1.3*S,20*S),1.9,2.4)*M('helm','steel')*(tone>.2)*(SC not in('marm','mfizz','kskull','kpetal','kvent','kspill')); ve=np.maximum(ve,scr); mt_=M('plate','rust','wood'); pit=st(noise(2.2*S),1.95,2.3)*st(noise(26*S),.1,.9)*mt_; gash=st(noise(1.2*S,13*S),2.7,3.0)*mt_; ve=np.maximum(ve,np.maximum(pit,gash)*.9); ve=ve*(~M('lume'))
    n1=d['nb'] if 'nb' in d else None
    # fire & lens
    dd=cv2.distanceTransform((fm>0).astype(np.uint8),cv2.DIST_L2,5)/S; dd=dd+3*noise(7*S); f=np.zeros_like(col)+hx('#e8280c')
    big=fm>0
    if SC=='mskull':
        fl_,_n=nd.label(fm); z_=np.bincount(fl_.ravel()); big=z_[fl_]>40000*S*S; f=np.where((big&(fm>0))[...,None],hx('#8a0f2c'),f)
        for a,co in ((9,'#e0241c'),(26,'#ff7a14'),(50,'#ffc62e'),(84,'#fff0a0')): q=(st(dd+5*noise(16*S),a-.8,a+.8)*big)[...,None]; f=f*(1-q)+hx(co)*q
        big=~big
    for a,co in ((5,'#ff8a10'),(12,'#ffd42e'),(21,'#ffffff')): q=(big*st(dd,a-.7,a+.7))[...,None]; f=f*(1-q)+hx(co)*q
    col=np.where((fm>0)[...,None],f,col)
    L=M('lens','pupil'); LL,ln=nd.label(nd.binary_dilation(L,iterations=int(3*S))); lc=np.zeros_like(col)+hx('#ffd21a')
    for i in range(1,ln+1):
        q=LL==i; ys,xs=np.nonzero(q); mx_,my_=xs.mean(),ys.mean(); a=np.arctan2(yy-my_,xx-mx_); rr=np.hypot(xx-mx_,yy-my_)/S; iris=(np.sin(a*46+3*np.sin(a*5))>.45)&(rr>16)&(rr<46+10*np.sin(a*17)); lc=np.where((q&iris)[...,None],hx('#d4600a'),lc); lc=np.where((q&(yy<my_-17*S+.0*xx))[...,None],lc*.62+hx('#7a2408')*.2,lc); gl=np.hypot(xx-(mx_-26*S),yy-(my_-6*S))<8*S; lc=np.where((q&gl)[...,None],1,lc)
    inkc_=hx('#0c0914')
    if SC=='mside':
        ys,xs=np.nonzero(L); y0,y1=ys.min(),ys.max(); LP=nd.binary_closing(L,iterations=int(8*S)); tp=np.where(LP.any(0),LP.argmax(0),0); bt=np.where(LP.any(0),H-LP[::-1].argmax(0),1); fc_=np.clip((yy-tp[None])/np.maximum(bt-tp,1)[None],0,1); f_=fc_[...,None]; lc=hx('#fff25a')*(1-f_)+hx('#ffb400')*f_; e_=cv2.distanceTransform(L.astype(np.uint8),cv2.DIST_L2,5)/S; lc=np.where((e_<3.2)[...,None],hx('#d8480a'),lc)
        lid=fc_-(.02+.46*np.clip((xx-xs.min())/(xs.max()-xs.min()),0,1)**1.2); lc=np.where((lid<0)[...,None],inkc_,lc); lc=np.where(((lid>0)&(lid<.10))[...,None],hx('#d8480a'),lc)
        px_,py_=[v.mean() for v in np.nonzero(M('pupil'))][::-1]; lc=np.where((np.hypot((xx-px_-15*S)/1.3,yy-py_-3*S)<5*S)[...,None],1,lc)
    col=np.where(L[...,None],lc,col); col=np.where(M('pupil')[...,None],hx('#0c0410'),col)
    inkc=hx('#0c0914'); 
    # outline: swelling pen line, heavier on the shadow side
    wv=1+.45*noise(26*S); wv=np.clip(wv,.35,1.9); se=edge(np.where(al<.5,0,sid)); od=cv2.distanceTransform((~se).astype(np.uint8),cv2.DIST_L2,5)/S; si=edge((al>.5).astype(np.uint8)); sd_=cv2.distanceTransform((~si).astype(np.uint8),cv2.DIST_L2,5)/S
    if SC in('xa','xb','xp','xw','xo','xg','xr'): th_=(1 if SC in('xa','xb','xp','xw') else .6)*blur(cv2.dilate(M('blade','bladel','leafa','leafb','lumen','leafc','pine','pineb','pink','pinkb','crim','crimb').astype(np.uint8),np.ones((int(9*S),)*2)).astype(np.float32),2*S); od=od+th_*1.0; TH_=th_*2.2
    else: TH_=0
    if SC!='crest': nf_=blur(cv2.dilate(fm,np.ones((int(21*S),)*2,np.uint8)),3*S); sd_=sd_+nf_*3.0+TH_
    NEW=SC[:2]=='xt' and SC!='xtree' or SC in('xz6','xz7','xz8','xz9','xzp','xzq','xz4','xz5','xz1','xz2','xz3','xq1','xq2','xq3','xk1','xk2','xk3','xk4','xi1','xi2','xi3','xi4','xi5','xi6','x7','x8','x1','x2','x3','x4','x5','x6','marm','xdeath','xsmoke','xa','xb','xc','xg','xp','xw','xo','xr','xf','xtree','xpalm','xsprout','xwalk','xrock','xice','kskull','kpetal','kvent','kspill','mboom','mdaisy','mfizz','gdeath','gholy','gsmoke','gvanish') or SC[0]=='n'; BO=cv2.dilate(M('bolt').astype(np.uint8),np.ones((3,3)))>0
    if NEW: sd_=sd_+(al>.5)*2.7*(1-.0*sd_); sd_=np.where(BO,99,sd_); od=np.where(BO,99,od)
    lw_=.50 if SC=='xth' else .62 if SC in('xt4','xt5','xt6') else .75 if SC in('xz9','xzp','xzq') else 1; line=np.maximum(1-st(od,1.7*wv*lw_,1.7*wv*lw_+1.1),1-st(sd_,4.2+1.2*wv,5.4+1.2*wv)); cr=d['cr']&(al>.9)&~fire; line=np.maximum(line,st(blur(cv2.dilate((cr&M('steel','brass','leather','helm')).astype(np.uint8),np.ones((3,3))),1*S),.3,.6)*.9)
    pen=np.maximum.reduce([XP if SC[0]=='x' else 0*hat,hat*.96,sc*.8,rg,ve*.85,line]); col=col*(1-pen[...,None])+inkc*pen[...,None]
    if SC=='xb':
        import paint2d; p=paint2d.P2(W); lm=M('lumen'); lt=lm.astype(np.float32); gl=np.clip(p.blur(lt,46)*.55+p.blur(lt,14)*.65+p.blur(lt,5)*.35,0,.85)*(~lm); q=(gl*(al>.5)*np.where(M('earth','dirt','slateb'),.62,1))[...,None]; col=col*(1-q)+(1-(1-col)*(1-np.where(M('earth','dirt','slateb')[...,None],hx('#ffb02a'),hx('#c8f060'))))*q; dl=cv2.distanceTransform(lm.astype(np.uint8),cv2.DIST_L2,5)/S; e_=(1-st(dl,1.6,3.0))[...,None]; col=np.where(lm[...,None],hx('#ffc93a')*e_+hx('#fffff2')*(1-e_),col); q=(lm*st(C[...,0]*.7-C[...,1]*.4-C[...,2]*.35,.22,.30))[...,None]; col=col*(1-q)+hx('#ffe27a')*q
    if SC=='xsprout':   # it shines by its own light
        import paint2d; p=paint2d.P2(W); lt=M('sbark').astype(np.float32); gl=np.clip(p.blur(lt,22)*1.1+p.blur(lt,7)*.35,0,.62)*(~M('sbark'))*(al>.5); col=col*(1-gl[...,None])+(1-(1-col)*(1-hx('#b6ff6a')))*gl[...,None]; GL=np.clip(p.blur(lt,30)*1.5+p.blur(lt,70)*.9,0,.75)
    if SC=='xtree':   # the trunk has split and gold light wells out of it, running down into the roots
        import paint2d; p=paint2d.P2(W); bk=blur(M('bark').astype(np.float32),1*S)
        sl=p.poly([(531,470),(524,498),(533,520),(526,546),(538,566),(530,596),(536,622),(524,648),(526,676),(510,700),(506,730),(494,752),(496,718),(484,694),(490,668),(476,640),(484,612),(474,588),(490,562),(488,538),(504,514),(508,490)]); sl=p.melt(sl,2.2)
        sl=sl*bk; gl=np.clip(p.blur(sl,30)*2.2+p.blur(sl,10)*.7,0,.85)*bk*(1-sl); col=col*(1-gl[...,None])+(1-(1-col)*(1-hx('#ffb01e')))*gl[...,None]
        col=p.on(col,np.clip(p.grow(sl,9),0,1)*bk,'#ffdc9a'); col=p.on(col,np.clip(p.grow(sl,5),0,1)*bk,inkc)          # torn rim of the bark, then its depth
        col=p.on(col,sl,'#ff8a12'); col=p.on(col,p.grow(sl,-4),'#ffc92e'); col=p.on(col,p.grow(sl,-10),'#fff6bf')
        rs2=np.random.RandomState(6)
        for k_ in range(0):   # motes drifting off it
            x_,y_,r_2=(rs2.uniform(395,455) if k_%2 else rs2.uniform(585,650)),rs2.uniform(500,690),rs2.uniform(4,7); col=p.on(col,p.disc(x_,y_,r_2+3.5),inkc); col=p.on(col,p.disc(x_,y_,r_2),'#fff0a0')
    if SC=='marm':   # the orb is charged: light spills off it and the bolts
        lt=M('orb','bolt').astype(np.float32); gl=np.clip(blur(lt,26*S)*1.5+blur(lt,9*S)*.5,0,.8)*(~M('orb','bolt'))*(al>.5); col=col*(1-gl[...,None])+(1-(1-col)*(1-hx('#6fe8ff')))*gl[...,None]; GL=np.clip(blur(lt,30*S)*1.6,0,.75)
    # behind: burst colour, dot tone, speed lines
    fx,fy=W*.5,H*.44; a=np.arctan2(yy-fy,xx-fx); rad=np.hypot(xx-fx,yy-fy)/S; t=np.clip((rad-90)/250,0,1)[...,None]; bg=hx('#fff3c0')*(1-t)+hx('#ff9a1e')*t; t2=np.clip((rad-240)/200,0,1)[...,None]; bg=bg*(1-t2)+hx('#e2340f')*t2
    u=(xx+yy)/(9*S)*.7071,(xx-yy)/(9*S)*.7071; dot=np.hypot((u[0]%1)-.5,(u[1]%1)-.5); q=(dot<np.clip((rad-120)/520,0,.46))[...,None]; bg=np.where(q,bg*np.array([.86,.52,.42],np.float32),bg)
    k=360; ai=((a+np.pi)/(2*np.pi)*k); i=np.floor(ai).astype(int)%k; r0=125+rs.rand(k)**1.3*330; wd=(.10+.42*rs.rand(k))[i]*np.clip((rad-r0[i])/260,0,1); sp=(np.abs(ai%1-.5)<wd)&(rs.rand(k)[i]<.62); bg=np.where(sp[...,None],inkc,bg)
    if SC!='crest':   # manga cover: paper, a red sun, ink focus lines
        fx,fy={'mside':(W*.66,H*.60),'tside':(W*.70,H*.40),'tfront':(W*.5,H*.52),'twhole':(W*.60,H*.36),'mskull':(W*.5,H*.48),'msign':(W*.5,H*.40),'marm':(W*.468,H*.385),'mboom':(W*.5,H*.42),'mdaisy':(W*.5,H*.40),'xdeath':(W*.5,H*.44),'xsmoke':(W*.5,H*.40),'xtree':(W*.5,H*.40),'xpalm':(W*.60,H*.40),'xa':(W*.62,H*.42),'xg':(W*.5,H*.42),'xp':(W*.5,H*.42),'xw':(W*.5,H*.46),'xo':(W*.5,H*.38),'xr':(W*.5,H*.46),'xf':(W*.5,H*.40),'xb':(W*.5,H*.42),'xc':(W*.49,H*.60),'xsprout':(W*.5,H*.46),'xwalk':(W*.5,H*.50),'xrock':(W*.5,H*.46),'xice':(W*.5,H*.50),'kskull':(W*.5,H*.42),'kpetal':(W*.5,H*.42),'kvent':(W*.5,H*.40),'kspill':(W*.5,H*.42),'ncomet':(W*.5,H*.5),'niron':(W*.5,H*.5),'nserp':(W*.5,H*.5),'nshh':(W*.5,H*.5),'gdeath':(W*.5,H*.5),'gholy':(W*.5,H*.42),'gsmoke':(W*.5,H*.42),'gvanish':(W*.5,H*.36),'mfizz':(W*.5,H*.40),'mbomb':(W*.66,H*.40)}.get(SC,(W*.5,H*.44)); PAL={'xz6':('#4a2a8c','#2a1660','#8a4ab8','#dc92e0','#fff6ff','#623aa4'),'xz7':('#4a2a8c','#2a1660','#8a4ab8','#dc92e0','#fff6ff','#623aa4'),'xz4':('#2b2f86','#171a58','#5a4cc0','#b79cf0','#ffffff','#3c3ca0'),'xz5':('#14276a','#0a1542','#2f5cb8','#86c4f4','#ffffff','#1f3a8a'),'xz1':('#d4503c','#9c2e3e','#f58a4c','#ffc874','#fff4d2','#e46846'),'xz2':('#4a2a7c','#2a1650','#7c3e9c','#c66cc0','#ffd8ec','#603490'),'xz3':('#c8741e','#8e4a18','#eea032','#ffd36a','#fff4cc','#d8862a'),'xq1':('#3a2a86','#241858','#6a48b8','#c890e4','#fff2f8','#4c3898'),'xq2':('#a3243c','#6c1234','#e04c3e','#ff9a56','#fff0c4','#bc3440'),'xq3':('#d8902a','#a8641c','#f4ba44','#ffe28c','#fffbe0','#e4a234'),'xk1':('#e2503c','#ac2f3c','#ff8f4e','#ffcf7a','#fff6d6','#f06c48'),'xk2':('#eba424','#c0761a','#ffcc48','#ffea94','#fffce6','#f3b636'),'xk3':('#a02c7a','#6a1a5c','#e0508e','#ffa09a','#fff0dc','#bc3e86'),'xk4':('#6a2c96','#451a6c','#a84cc4','#f294cc','#fff0f4','#823aac'),'xi1':('#5a2a8c','#3c1868','#9a48c0','#f08ad0','#fff0f6','#7238a4'),'xi2':('#e8604a','#bc3e44','#ff9560','#ffcf84','#fff6d8','#f47a54'),'xi3':('#1e2a68','#121a48','#3c4ca0','#a8b8f0','#fbfdff','#2c3a84'),'xi4':('#e8a828','#c07e18','#ffcf4a','#ffeb94','#fffce4','#f2ba38'),'xi5':('#b02a62','#7c1a4c','#e8507a','#ffa48e','#fff0d8','#c83c6c'),'xi6':('#d86a34','#a8442a','#f79a4a','#ffd07a','#fff6d4','#e67e40'),'x7':('#8a2a5e','#5c1846','#e0463e','#ff9a4a','#ffeab8','#b03a64'),'x8':('#4f8f2e','#356e24','#8cc63a','#d6ee62','#fcffd8','#62a434'),'x1':('#8a2a5e','#5c1846','#e0463e','#ff9a4a','#ffeab8','#b03a64'),'x2':('#2f7fb4','#1f5f92','#5fb4d8','#b8e6ec','#fbffef','#4094c4'),'x3':('#3a1c72','#220e4c','#7a34b0','#d060c8','#ffe0f0','#542a92'),'x4':('#c8a01e','#9a7414','#f0d03a','#fbf08a','#fffde0','#dcb428'),'x5':('#d0542a','#9c3420','#f28c34','#ffcc58','#fff6cc','#e06a30'),'x6':('#14626a','#0a424e','#2aa08e','#8edcb0','#f6ffe4','#1c7a7c'),'xg':('#f0b52a','#d8921a','#ffd452','#ffec8a','#fffbdc','#f4c13a'),'xp':('#e8553a','#c03a2c','#ff8a4a','#ffc45e','#fff2c0','#f06a40'),'xw':('#2a6f9a','#1a5078','#4fa8c8','#a4e0e4','#f4fff4','#3a86ac'),'xo':('#c8501e','#9a3414','#f08a28','#ffc83e','#fff4b8','#dc6420'),'xr':('#1f7a80','#0f5560','#4fb8a4','#b4ecc4','#fbffe6','#2f9490'),'xf':('#2f8f5a','#1d6a48','#6cc45a','#d4ee62','#fdffd0','#44a45a'),'xa':('#f2952a','#d06a18','#ffc23a','#ffe76a','#fffbd8','#f7a62e'),'xb':('#1c1a3e','#0f0e26','#2e4a5e','#6aa878','#f0ffc8','#24264e'),'xc':('#4a1a5a','#2c0f3c','#b8306a','#ff7a4a','#ffe08a','#74246a'),'xpalm':('#f08a1e','#c85e14','#ffb92a','#ffe05a','#fffbd0','#f59a22'),'xsprout':('#14264e','#0b1634','#1f5a6a','#4fb87a','#e6ffb0','#1a3a5c'),'xwalk':('#5a1f5e','#3a1244','#c93a6e','#ff8a5a','#ffe2a0','#8a2a68'),'xtree':('#e08a1c','#b85a12','#f7b52a','#ffdc5a','#fff8c8','#ee9f22'),'xrock':('#7a3a6e','#532350','#e0683e','#ffb25a','#fff0c4','#a04a72'),'xice':('#2b2f92','#1a1b66','#5a55cc','#a79cf2','#f0ecff','#3f40ac'),'xdeath':('#4a1470','#2c0a4c','#a3248e','#ff4a5a','#ffd76a','#6a1f8a'),'xsmoke':('#0f6474','#083f50','#1fa3a0','#8ee6cf','#fbfff0','#148490'),'kskull':('#4a1470','#2c0a4c','#8f2aa8','#e2489a','#ffe0c8','#6a1f8a'),'kpetal':('#4a1470','#2c0a4c','#8f2aa8','#e2489a','#ffe0c8','#6a1f8a'),'kvent':('#0f6474','#083f50','#1fa3a0','#8ee6cf','#fbfff0','#148490'),'kspill':('#0f6474','#083f50','#1fa3a0','#8ee6cf','#fbfff0','#148490'),'gdeath':('#2a0d2e','#160618','#6a1030','#b3182c','#ff7a2a','#4a0f34'),'gholy':('#2f8fe0','#1f74c4','#7cc6f6','#ffe98a','#fffdf0','#4fa8ea'),'gsmoke':('#1f6a4a','#145238','#3f9a5e','#8fd07a','#e6f7c8','#2c7f54'),'gvanish':('#2c2a68','#1c1a4a','#4a4aa0','#8a86d8','#dcd8ff','#3a3888'),'marm':('#c21f4a','#7a0f3a','#ff5a3c','#ffc83a','#fffbe0','#e23a48'),'mboom':('#3a1766','#1f0c40','#6d2a9c','#b44cc0','#ffd9f0','#552080'),'mdaisy':('#3fb3e6','#2a9ad4','#7fd4f2','#bdeefb','#ffffff','#5cc3ec'),'mfizz':('#7fa8c4','#6a94b2','#a3c6da','#cfe4ec','#f6fbfb','#90b6cf'),'mskull':('#3b1a6e','#1d0c44','#8a2fc0','#f05ab4','#ffe6f2','#6a25a0'),'msign':('#b3261e','#6e1020','#f0642a','#ffc23c','#fff2c4','#d8421f'),'mbomb':('#12603a','#083a28','#35b04a','#b8ee4e','#fbffd8','#1f8440'),'mside':('#e8541a','#a3231c','#ff9d1f','#ffd44a','#fff6cf','#f2741a'),'tside':('#0e6474','#083a4c','#1fa9a6','#8ee6d2','#fffbe4','#14858c'),'tfront':('#3a2468','#1c1040','#7a45b8','#ffd23a','#fff7c4','#5c2f96'),'twhole':('#1b6fae','#0f437c','#41b4e0','#b4ecf4','#fffdf0','#2a90c8')}.get(SC,('#000000',)*6); a=np.arctan2(yy-fy,xx-fx); rad=np.hypot(xx-fx,yy-fy)/S   # a blast of heat from the jaws: no disc, a torn comic burst
        k=26; ph=(a+np.pi)/(2*np.pi)*k; i=np.floor(ph).astype(int)%k; f_=np.abs(ph%1-.5)*2; jr=rs.rand(k)
        def star(r,d): e=r+d*(f_**1.3)*(.55+.9*jr[i]); return 1-st(rad,e-1.2,e+1.2)
        bg=np.zeros_like(col)+hx(PAL[0]); u2=dot<np.clip((rad-210)/420,.05,.47); bg=np.where(u2[...,None],hx(PAL[1]),bg)
        for r_,d_,co in ((250,150,PAL[2]) if SC!='marm' else (265,150,PAL[2]),(175,120,PAL[3]) if SC!='marm' else (195,130,PAL[3]),((110,80,PAL[4]) if SC!='marm' else (125,105,PAL[4]))): q=star(r_,d_)[...,None]; bg=bg*(1-q)+hx(co)*q
        if SC in('mdaisy','mfizz'):   # nothing went off: a still, soft sky instead of a burst
            q=np.clip((yy-H*.12)/(H*.62),0,1)[...,None]; bg=hx(PAL[0])*(1-q)+hx(PAL[3])*q; u3=dot<np.clip(.40-(yy/H)*.75,0,.34); bg=np.where(u3[...,None],bg*.90,bg); cl=np.zeros((H,W),bool)
            for x_,y_,r_ in ((.20,.47,.075),(.27,.44,.09),(.35,.475,.065),(.70,.36,.06),(.77,.335,.075),(.84,.37,.06)): cl|=(np.hypot(xx-x_*W,(yy-y_*H)*1.15)<r_*W)&(yy<(.495 if x_<.5 else .385)*H)
            bg=np.where(cl[...,None],hx('#ffffff')*.97,bg)
        dk=(dot<np.clip((rad-150)/600,0,.30))&(SC not in('mdaisy','mfizz'))&(star(250,150)>.5)&(star(175,120)<.5); bg=np.where(dk[...,None],hx(PAL[5]),bg)
        k=300; ai=(a+np.pi)/(2*np.pi)*k; i=np.floor(ai).astype(int)%k; r0=300+rs.rand(k)**1.1*260; wd=(.12+.38*rs.rand(k))[i]*np.clip((rad-r0[i])/200,0,1); sp=(np.abs(ai%1-.5)<wd)&(rs.rand(k)[i]<.72)&(SC not in('mdaisy','mfizz')); bg=np.where(sp[...,None],inkc,bg)
    ctx={'al':al}
    if SC[0]=='n':
        import paint2d; bm_=M('ball','bone2','tooth','lacq'); ys,xs=np.nonzero(M('ball') if SC!='ncomet' else M('iron')); ctx.update(c=((xs.min()+xs.max())/2/S,(ys.min()+ys.max())/2/S),r=(xs.max()-xs.min())/2/S,ball=blur(M('ball'),.8*S)); LL,ln_=nd.label(M('fire')&(sid>0)); eb=[]
        for i_ in [k for k,m_ in names.items() if m_=='fire']:
            yq,xq=np.nonzero(idx==i_)
            if len(yq)>200*S*S and len(yq)<20000*S*S: eb.append((xq.mean()/S,yq.mean()/S,(xq.max()-xq.min())/2/S))
        ctx['ember']=[e for e in eb if e[1]>ctx['c'][1]-ctx['r']*.75]; bg=paint2d.back(SC,W,ctx).astype(np.float32)
    halo=st(sd_,6.5,7.5); bg=np.where(((sd_<10))[...,None]&(SC[0]!='n'),1-(1-bg)*.0,bg)
    if os.environ.get('BG'): bg=np.zeros_like(bg)+float(os.environ['BG'])
    A=np.maximum(st(al,.3,.7),1-st(sd_,4.2+1.2*wv,5.4+1.2*wv)); col=col*A[...,None]+bg*(1-A[...,None])
    if SC=='marm':
        k_=(GL*(1-A))[...,None]; col=col*(1-k_)+hx('#d6fbff')*k_; ys,xs=np.nonzero(M('orb')); ox,oy,oR=xs.mean(),ys.mean(),(xs.max()-xs.min())/2
        q=(np.clip(1-np.hypot(xx-ox+oR*.12,yy-oy+oR*.10)/(oR*.86),0,1)**.8*M('orb'))[...,None]; col=col*(1-q)+hx('#f4ffff')*q   # white-hot heart
    if SC=='gvanish':   # eyes burning in the dark under the brim
        em=M('eye').astype(np.float32); k_=(np.clip(blur(em,17*S)*1.5+blur(em,6*S)*.6,0,.85)*M('shadow')*(1-em))[...,None]; col=col*(1-k_)+hx('#ff9a1e')*k_; dd_=cv2.distanceTransform(em.astype(np.uint8),cv2.DIST_L2,5)/S; e3=em[...,None]; q=st(dd_,4,9)[...,None]; col=col*(1-e3)+(hx('#ffd21e')*(1-q)+hx('#fffbe0')*q)*e3
    if SC=='mside':   # the eye burns a trail as the head whips round
        ys,xs=np.nonzero(L|M('pupil')); ex,ey=xs.min()+10*S,ys.mean()+3*S; ux,uy=-.93,-.36; u_=((xx-ex)*ux+(yy-ey)*uy)/S; v_=((xx-ex)*-uy+(yy-ey)*ux)/S+.0011*u_**2; ln=215; f_=np.clip(1-u_/ln,0,1)*(u_>-14); 
        for w_,co,o in ((15,'#ff5a00',.55),(9,'#ffc400',.9),(3.6,'#ffffff',.95)): q=(1-st(np.abs(v_),w_*f_*.72,w_*f_+.01))*(f_>0)*st(f_,0,.25)*o; q=q*(~(L|M('pupil'))); col=col*(1-q[...,None])+hx(co)*q[...,None]
    if SC[0]=='n': col=paint2d.front(SC,W,col.astype(np.float32),ctx)
    if SC[:2]=='xk': np.save(f'm-{SC}.npy',(M('icea','iceb')&(al>.5)))
    save(col,'manga'+('_bg'+os.environ['BG'] if os.environ.get('BG') else ''))
{'glass':glass,'manga':manga}[sys.argv[1]]()
