import cv2,numpy as np,glyphs,gouttes
from timing import *
cv2.setNumThreads(1)
U=glyphs.U; W,H=1440,2560
lin=lambda v:np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4).astype(np.float32)
def sm(x,a,b): x=np.clip((x-a)/(b-a),0,1); return (x*x*(3-2*x)).astype(np.float32)
im=cv2.imread(U+"9b706c3d-image.jpg").astype(np.float32)
im=cv2.bilateralFilter(im,5,10,2)          # retire le grain JPEG
h,w=im.shape[:2]; EXT=520
fade=(1-sm(np.arange(h,dtype=np.float32),1760,2090))[:,None]
b,g,r=cv2.split(im); gb=np.maximum(g,b); red=np.clip(r-gb,0,255)
CX,CY=727.,1128.; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
# ---- anneau / branches
raw=(red>55).astype(np.uint8)
mask=sm(red,26,62)
box=cv2.GaussianBlur((((xx>258)&(xx<364)&(yy>1158)&(yy<1228))).astype(np.float32),(0,0),3)
mask=np.maximum(mask,sm(cv2.GaussianBlur(red,(0,0),.8),25,33)*box)
disc=np.zeros((h,w),np.uint8); EL=((665,1077),(823,866),0)
pts=cv2.findNonZero(raw[:, :]*(((xx-665)/440)**2+((yy-1077)/455)**2<1).astype(np.uint8))
EL=cv2.fitEllipse(cv2.convexHull(pts)); cv2.ellipse(disc,(EL[0],(EL[1][0]+14,EL[1][1]+14),EL[2]),1,-1)
inn=np.zeros_like(disc); cv2.ellipse(inn,(EL[0],(EL[1][0]*.835,EL[1][1]*.835),EL[2]),1,-1)
mask*=cv2.GaussianBlur(disc.astype(np.float32),(0,0),2)
# les pointes des branches depassent sur l'anneau : couloirs autour des 3 pointes
TIPS=[(535+180,118+550),(828+180,705+550),(160+180,797+550)]
for thr in (.5,.7,.85,.95,.99):      # les branches = morceau relie au centre, separe de l'anneau par le lisere noir
    nl,LB,ST,_=cv2.connectedComponentsWithStats((cv2.erode(mask,np.ones((3,3)))>thr).astype(np.uint8),connectivity=4)
    lid=np.bincount(LB[1020:1260,620:840][mask[1020:1260,620:840]>.95]).argsort(); lid=[q for q in lid if q][-1]
    if ST[lid,0]>300: break
FC=(LB==lid); lim=(((xx-EL[0][0])/(EL[1][0]*.31))**2+((yy-EL[0][1])/(EL[1][1]*.31))**2)<1
RC=(LB>0)&~FC&~lim; FC=FC|((LB>0)&lim); print("branches",thr,ST[lid])
fork=(cv2.distanceTransform((~FC).astype(np.uint8),cv2.DIST_L2,5)<cv2.distanceTransform((~RC).astype(np.uint8),cv2.DIST_L2,5)).astype(np.uint8)
ang=lambda x,y:np.arctan2(x-CX,-(y-CY))          # 0 en haut, horaire
A=ang(xx,yy); ta=[float(ang(*t)) for t in TIPS]; ta[2]=ta[2]
two=2*np.pi; rel=(A-ta[0])%two; a1=(ta[1]-ta[0])%two; a2=(ta[2]-ta[0])%two
arc=np.where(rel<a1,0,np.where(rel<a2,1,2)); rad=np.hypot(xx-CX,yy-CY)
def adist(a,c): return np.abs((a-c+np.pi)%two-np.pi)
sec=np.argmin([adist(A,c) for c in ta],0)
lab=np.where(fork>0,3+sec,arc)
SRC=np.stack([cv2.GaussianBlur((lab==i).astype(np.float32),(0,0),2.0 if i<3 else 9) for i in range(6)])
SRC[:3]*=(1-fork); SRC[3:]*=fork; SRC/=SRC.sum(0)+1e-6
# progression de la lumiere le long de chaque tube (0..1)
ph=np.zeros((h,w),np.float32)
ph=np.where(arc==0,rel/a1,np.where(arc==1,(rel-a1)/(a2-a1),(two-rel)/(two-a2)))
ph=np.where(fork>0,np.clip(rad/470,0,1),ph).astype(np.float32)
# ---- carte d'emission : dessin exact de la photo, texture des gouttes gardee
tex=np.clip(red/235,0,1); tex=np.maximum(tex,.72*box*mask*(.93+.07*sm(red,30,44)))
low=cv2.GaussianBlur(tex*mask,(0,0),28)/(cv2.GaussianBlur(mask,(0,0),28)+1e-3)
det=np.clip(tex/(low+.06),.25,1.7)
E0=mask*(.50*lin(tex)+.42*det**1.3)
dt=cv2.distanceTransform((mask>.5).astype(np.uint8),cv2.DIST_L2,5); E0=E0*(.82+.42*sm(dt,2,20))
E0*=fade
# ---- matiere eteinte
neu=lin(cv2.merge([r-red*(mask>0),g,b])/255); neu=np.where(disc[...,None]>0,lin(cv2.merge([gb,gb,gb])/255),neu)
neu[...,0]=np.where(disc>0,neu[...,0]+.045*lin(red/255),neu[...,0]); neu*=fade[...,None]
Lg=gb/255*fade
hp=np.clip(Lg-cv2.GaussianBlur(Lg,(0,0),7),0,1); loc=np.sqrt(cv2.GaussianBlur(hp*hp,(0,0),45))+.012
DROP=np.clip(hp/loc,0,5)*.16*fade
REF=(.05+.95*np.sqrt(np.clip(lin(Lg),0,1)))*fade+DROP
REF=np.where(disc>0,REF*.55,REF).astype(np.float32)
def gl(x,s,d):
    q=cv2.resize(x,(w//d,h//d),interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),s/d)
    return cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC)
rng=np.random.default_rng(4)
NZ=sum(cv2.resize(rng.normal(size=(n*2,n)).astype(np.float32),(w,h*2),interpolation=cv2.INTER_CUBIC)/k for n,k in((4,1),(9,1.8),(18,3.2)))
NZ=np.clip(.5+NZ*.28,0,1).astype(np.float32)
# ---- texte
G,R=glyphs.load()
S1,S2=.50,.775; X1=720-1660*S1/2; Y1=1500; XL,XR=63,1562; X2=720-(XL+XR)/2*S2; Y2=1722
letters=[]; OUT=[]; OP=9   # (image, x, y, touche)
def place(m,x,y,s,k):
    ww,hh=int(np.ceil(m.shape[1]*s/glyphs.K))+2,int(np.ceil(m.shape[0]*s/glyphs.K))+2
    fx,fy=x-int(x),y-int(y); k0=s/glyphs.K
    sgm=.38/k0; mm=cv2.GaussianBlur(m,(0,0),sgm)
    M0=np.float32([[k0,0,fx],[0,k0,fy]])
    big=np.pad(m,int(OP/k0)); dd=cv2.distanceTransform((big<.5).astype(np.uint8),cv2.DIST_L2,5)-cv2.distanceTransform((big>=.5).astype(np.uint8),cv2.DIST_L2,5)
    th=1.55 if s<.6 else 2.1; q=np.abs(dd*k0-th*.55); ln=np.clip(1.25-(q/th)**2.2,0,1).astype(np.float32); ht=np.exp(-(q/(th*.55))**2).astype(np.float32)
    o=int(OP/k0)*k0; MO=np.float32([[k0,0,fx+OP-o],[0,k0,fy+OP-o]]); SZ=(ww+2*OP,hh+2*OP)
    OUT.append([cv2.warpAffine(cv2.GaussianBlur(z_,(0,0),sgm),MO,SZ,flags=cv2.INTER_LINEAR) for z_ in(ln,ht)])
    letters.append((cv2.warpAffine(mm,np.float32([[k0,0,fx],[0,k0,fy]]),(ww,hh),flags=cv2.INTER_LINEAR),int(x),int(y),k))
lay=glyphs.layout1()
for (ch,x),k in zip(lay,[0,1,2,3,4,6,7]): place(G[ch],X1+x*S1,Y1,S1,k)
for (x,_,m),k in zip(R,range(9,16)): place(m,X2+(x-glyphs.PAD)*S2,Y2,S2,k)
def lw(i): 
    m,x,y,_=letters[i]; c=np.where(m.max(0)>.5)[0]; return x+c[0],x+c[-1]
def caret(t):
    """x, y haut, y bas du curseur"""
    k=sum(t>=a for a in KT); 
    if k==0: return lw(0)[0]-2,1,
    return None
TM=np.zeros((H,W),np.float32)
def text(t):
    """remplissage, trait neon, coeur du trait"""
    a=np.zeros((H,W),np.float32); o=a.copy(); c=a.copy()
    for (m,x,y,k),(ln,ht) in zip(letters,OUT):
        d=t-KT[k]
        if d<0: continue
        hh,ww=m.shape; s_=(slice(y,y+hh),slice(x,x+ww)); a[s_]=np.maximum(a[s_],m*min(1,(d+1/FPS)/.03))
        # le contour s'amorce comme un petit tube : eclat, creux, puis stable
        g=min(1,(d+1/FPS)/.025)*(1+.9*np.exp(-d/.07))*(1-.62*np.exp(-((d-.125)/.022)**2)-.35*np.exp(-((d-.20)/.014)**2))*(1+.02*np.sin(t*5.6+k))
        for st,du,gg in STUT:
            if st>5 and st<=t<st+du: g*=gg
        so=(slice(y-OP,y+hh+OP),slice(x-OP,x+ww+OP)); o[so]=np.maximum(o[so],ln*g); c[so]=np.maximum(c[so],ht*g)
    return a,o,c
def bloom(x,d,s_): return cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//d,H//d),interpolation=cv2.INTER_AREA),(0,0),s_/d),(W,H),interpolation=cv2.INTER_LINEAR)
BDX=np.float32([.150,.0022,.0105])
def cur(t):
    if t<4.55 or t>END+1.5: return None
    k=sum(t>=q for q in KT); last=KT[k-1] if k else -9
    if t-last>.34 and ((t-max(last,4.55))%.8)>.45: return None
    if k==0: x=lw(0)[0]+8; l=1
    elif k<=8:
        i=[j for j,L in enumerate(letters) if L[3]<k]; x=lw(max(i))[1]+12+(38 if k==6 else 0); l=1
    else:
        i=[j for j,L in enumerate(letters) if L[3]<k and L[3]>=9]; x=(lw(max(i))[1]+12) if i else lw(7)[0]+20; l=2
    x=min(x,1392); s,y=(S1,Y1) if l==1 else (S2,Y2)
    return int(x),int(y+(272-130)*s),int(y+(508-130)*s),4 if l==1 else 6
# ---- camera
SC=W/w; LX,LY=EL[0]
def cam(t):
    u=ss((t-3.55)/1.75); u=u*u*(3-2*u)*.5+u*.5
    z=(1.235-.02*t/5)*(1-u)+(1.095+.012*ss((t-5)/7))*u; cy=1262*(1-u)+905*u
    return z*SC,cy
M709=np.float32([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]])
gy,gx=np.mgrid[0:H,0:W].astype(np.float32)
shade=np.exp(-(((gx-720)/760)**4+((gy-1810)/420)**4))*.58
def render(t):
    E=np.zeros((h,w),np.float32); 
    for i in range(6):
        v=float(seg(i,t)); 
        if v<1e-4: continue
        on=bursts(*SEG[i])[1]; span=.55 if i<3 else .35
        sweep=1-sm(ph,(t-SEG[i][0])/span*1.15-.25,(t-SEG[i][0])/span*1.15+.02) if t-SEG[i][0]<span*1.2 else 1
        E+=SRC[i]*(v*sweep)
    E*=E0; Eg=E+E0*float(halo(t))*(1-min(1,E.sum()/max(E0.sum(),1))) 
    g1,g2,g3,g4=gl(Eg,7,2),gl(Eg,26,4),gl(Eg,95,8),gl(Eg,260,16)
    off=int(t*26); mist=NZ[off:off+h]; 
    surf=(g2*.9+g3*2.3+g4*2.2)*REF*(1-.75*mask)
    air=g1*.20+g2*.16+g3*.15*(.35+1.3*mist)+g4*.10*(.2+1.6*mist)
    e=(E+E0*float(halo(t))*.10)*2.55+surf*1.5+air
    n0=neu*(float(ambient(t))*.9); e,n0=gouttes.draw(e.astype(np.float32),n0,g3*1.9+g4*1.3+g2*.25,float(ambient(t)),t,fade)
    z,cy=cam(t); M=np.float32([[z,0,max(720-LX*z,W-w*z)],[0,z,cy-LY*z]])
    wa=lambda x,f:cv2.warpAffine(x,M,(W,H),flags=f,borderMode=cv2.BORDER_REFLECT)
    e=np.maximum(wa(e,cv2.INTER_CUBIC),0); n=np.maximum(wa(n0.astype(np.float32),cv2.INTER_CUBIC),0)
    ys=(gy-M[1,2])/z; n*=(ys<h)[...,None]; e*=(1-sm(ys,1950,2140))
    hot=np.maximum(e-1.5,0)
    rgb=n.copy(); rgb[...,0]+=e; rgb[...,1]+=e*.004+hot*.030; rgb[...,2]+=e*.003+hot*.012
    a,o,hc=text(t); u=ss((t-4.3)/1.0); rgb*=(1-shade*u)[...,None]
    if a.max()>0:
        rgb*=(1-.5*np.clip(bloom(a,4,22)*1.4,0,1))[...,None]
        b1,b2,b3=bloom(o,2,5),bloom(o,4,18),bloom(o,8,60)
        rgb=rgb*(1-a)[...,None]+a[...,None]*BDX
        al=np.clip(o,0,1)[...,None]; rgb=rgb*(1-al*.9)+o[...,None]*np.float32([2.3,.02,.022])+(hc**2)[...,None]*np.float32([.9,.30,.26])
        rgb+=(b1*.55*(1-.55*a)+b2*.62*(1-.75*a)+b3*.45*(1-.8*a))[...,None]*np.float32([1,.006,.010])
    c=cur(t)
    if c:
        x,y0,y1,cw=c; rgb[y0:y1,x:x+cw]=np.float32([2.2,.03,.02])
        x0=max(x-60,0); hx=np.exp(-np.abs(gx[y0-40:y1+40,x0:x+60]-x)/14)*np.exp(-np.maximum(np.maximum(y0-gy[y0-40:y1+40,x0:x+60],gy[y0-40:y1+40,x0:x+60]-y1),0)/14); rgb[y0-40:y1+40,x0:x+60,0]+=hx*.14
    vis=ss(t/.35)
    return np.maximum(rgb,0)*vis
def sdr(rgb):
    x=rgb/(1+np.maximum(rgb-.7,0)*.75); x=np.clip(x,0,1); return (np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055)*255)
def hlg10(rgb,f):
    """lineaire 709 (1.0 = 203 nits) -> HLG BT.2020 yuv420p10"""
    x=rgb@M709.T*(203/1000); m=x.max(-1,keepdims=True); k=np.where(m>.55,.55+.45*(1-np.exp(-(m-.55)/.45)),m)/np.maximum(m,1e-6); x=np.clip(x*k,0,1)
    Y=x@np.float32([.2627,.6780,.0593]); x=x*np.power(np.maximum(Y,1e-6),-1/6.)[...,None]
    x=np.clip(x,0,1); v=np.where(x<=1/12,np.sqrt(3*x),.17883277*np.log(np.maximum(12*x-.28466892,1e-6))+.55991073).astype(np.float32)
    rn=np.random.default_rng(f); v+=(rn.standard_normal((H,W),dtype=np.float32)*.0032)[...,None]*np.clip(v*6,0.25,1)
    Y=v@np.float32([.2627,.6780,.0593]); cb=(v[...,2]-Y)/1.8814; cr=(v[...,0]-Y)/1.4746
    hf=lambda c:cv2.resize(c,(W//2,H//2),interpolation=cv2.INTER_AREA)
    q=lambda a,s,o:np.clip(np.round(a*s+o),4,1019).astype('<u2').tobytes()
    return q(Y,876,64)+q(hf(cb),896,512)+q(hf(cr),896,512)
if __name__=="__main__":
    cv2.imwrite('lab.png',cv2.resize(np.dstack([mask*255*(fork>0),mask*255*(sec+1)/3*(fork>0)+mask*255*(fork==0)*(arc+1)/3,mask*255*(fork==0)]),None,fx=.6,fy=.6)[280:1000])
    import sys,time
    ts=[float(x) for x in sys.argv[2:]]; L=[]
    for t in ts:
        a=time.time(); i=sdr(render(t)); print(t,time.time()-a)
        if len(ts)==1: cv2.imwrite(sys.argv[1],i[...,::-1])
        L.append(cv2.resize(i.astype(np.uint8),(480,853),interpolation=cv2.INTER_AREA))
    if len(ts)>1:
        n=4; L+= [L[0]*0]*((-len(L))%n); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[i:i+n]) for i in range(0,len(L),n)])[...,::-1])
