# NUIT + un mot a la fois derriere le pilote. python py/comp.py out.mp4 i0 i1 | python py/comp.py img DOSSIER t1 t2 (temps de l'enregistrement)
import sys,os,functools,subprocess,cv2,numpy as np
H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H_)
from PIL import Image,ImageDraw,ImageFont
from plans import P,T0,FIN
from mots import M,TAPE,KICK
cv2.setNumThreads(1);W,H,FPS=1440,810,120;FW,FH=1440,2560;Y0=(FH-H)//2;f32=np.float32;Y=f32([.2627,.678,.0593])
M2020=np.array([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]])
def hdr(h,g=.9):
    c=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]);l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);return f32((M2020@l)**(1/2.4)*g)
COL=dict(B=hdr('#fbfbf8',.95),R=hdr('#ff2f2c',.88),C=hdr('#16ecff',.95))
cl=lambda x:float(np.clip(x,0,1));ss=lambda x:cl(x)**2*(3-2*cl(x));ex=lambda q,k:float(np.exp(-k*max(q,0)))
V={n:np.memmap(f'w/{n}.raw','uint16','r').reshape(-1,H,W,3) for n,p in P.items() if os.path.exists(f'w/{n}.raw') and os.path.exists(f'w/{n}.mat')}
A={n:np.memmap(f'w/{n}.mat','uint8','r').reshape(-1,H,W) for n in P if os.path.exists(f'w/{n}.mat')}
YY,XX=np.mgrid[0:H,0:W].astype('float32')
up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR);dn=lambda a,k=8:cv2.resize(a,(W//k,H//k),interpolation=cv2.INTER_AREA);gb=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
sst=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
# ---- extrait 1 : 30 i/s agrandi, images intermediaires par flux
@functools.lru_cache(2)
def sr(n): return np.load(f'../sr/{n}.npy',mmap_mode='r')
def vers_hlg(x8f): return (np.clip((x8f/255)**2.2@M2020.T.astype('float32'),0,1)**(1/2.4)*.93).astype('float32')
_dis=cv2.DISOpticalFlow_create(1)
@functools.lru_cache(2)
def flux(n,i):
    a,b=[cv2.resize(cv2.cvtColor(sr(n)[k],cv2.COLOR_RGB2GRAY),(720,405),interpolation=cv2.INTER_AREA) for k in (i,i+1)];u=lambda f:cv2.resize(gb(f,2),(W,H))*2
    return u(_dis.calc(a,b,None)),u(_dis.calc(b,a,None)),sr(n)[i].astype('float32'),sr(n)[i+1].astype('float32')
def source(n,q):
    _,_,s,d,v,z=P[n]
    if s==2:
        i=int(np.clip(round(q*v*FPS),0,len(V[n])-1));x,a=V[n][i].astype('float32')/65535,A[n][i].astype('float32')/255
    else:
        x=q*v*30;N=len(sr(d));i=int(np.clip(np.floor(x),0,N-2));u=f32(np.clip(x-i,0,1));fa,fb,p,r=flux(d,i);w=lambda im,f,k:cv2.remap(im,XX-f[...,0]*k,YY-f[...,1]*k,1,borderMode=cv2.BORDER_REPLICATE)
        x=vers_hlg(w(p,fa,u)*(1-u)+w(r,fb,1-u)*u);a=(w(A[n][i].astype('float32'),fa,u)*(1-u)+w(A[n][i+1].astype('float32'),fb,1-u)*u)/255
    if z!=1:
        m=f32([[z,0,(1-z)*W*.475],[0,z,(1-z)*H*.12]]);x=cv2.warpAffine(x,m,(W,H),flags=2,borderMode=1);a=cv2.warpAffine(a,m,(W,H),borderMode=1)
    a=np.clip((a-.08)/.84,0,1);return (plaques(n,q,x,a) if s==2 else x),a
# passages de voitures : plaques floutees derriere le pilote, bords doux
AUTO=dict(D=[('D',-20,110)],L=[('D',70,999)],M=[('G',-20,999)],R=[('D',-20,999)],S=[('D',-20,999),('G',-20,999)],V=[('D',-20,999),('G',-20,999)],X=[('G',-20,999)])
BOX=dict(D=(800,1190,600,770),G=(350,590,610,800))
def plaques(n,q,x,a):
    i=q*FPS
    for c,i0,i1 in AUTO.get(n,[]):
        f=min(cl((i-i0)/10),cl((i1-i)/10))
        if f<=0: continue
        x0,x1,y0,y1=BOX[c];S=(slice(y0-40,min(y1+40,H)),slice(x0-40,x1+40));v=x[S];w=1-a[S];h_,l_=w.shape
        b=cv2.GaussianBlur(v*w[...,None],(0,0),4.5)/np.maximum(cv2.GaussianBlur(w,(0,0),4.5),.02)[...,None]
        yy,xx=np.mgrid[:h_,:l_];e=np.minimum(np.minimum(xx,l_-1-xx),np.minimum(yy,(h_-1-yy) if y1+40<H else 99))/40.;e=(np.clip(e,0,1)**2*(3-2*np.clip(e,0,1))*w*f).astype('float32')[...,None]
        x=x.copy();x[S]=v*(1-e)+b*e
    return x
# ---- lumiere : tout est calcule en lumiere lineaire, avec les memes lampadaires pour le decor, la route et le pilote
_a,_b,_c=.17883277,.28466892,.55991073
def lin(x): x=np.clip(x,0,1);return np.where(x<=.5,x*x/3,(np.exp((x-_c)/_a)+_b)/12).astype('float32')
def hlg(e): e=np.clip(e,0,1);return np.where(e<=1/12,np.sqrt(3*e),_a*np.log(np.maximum(12*e-_b,1e-6))+_c).astype('float32')
BEAT=.4875;VX,VY=690,585
FROID,CHAUD=f32([.74,.98,1.0]),f32([1.15,.84,.50])
def rangee(t):                   # (cote, profondeur, couleur, age, alea)
    k0=int(np.floor((t-1.67)/BEAT))+1;R=[]
    for k in range(k0-9,k0+1):
        r=np.random.default_rng(k+50);R.append(((1 if k%2 else -1),.62+(t-1.67-k*BEAT)*1.45,CHAUD if k%4==1 else FROID,t-1.67-k*BEAT,r.uniform(-1,1,2)))
    return R
q4x,q4y=XX[:H//4,:W//4]*4,YY[:H//4,:W//4]*4
def decor_lum(t,n):
    """champ de lumiere recu par le decor, halos dans l'air, ampoules, poteaux"""
    F=np.zeros((H//4,W//4,3),'float32');HA=np.zeros_like(F);AM=np.zeros((H//2,W//2,3),'float32');PO=np.zeros((H,W),'uint8')
    if n=='E': return F+.05*FROID,HA,AM,PO
    for s,z,c,q,al in rangee(t):
        if z<.36: continue
        f=cl((z-.36)/.2)*cl((5.3-z)/1.4);x=VX+s*(640+70*al[0])/z;y=VY-(500+45*al[1])/z;xb=VX+s*(930+70*al[0])/z;yb=VY+165/z
        F+=(f*(.50*np.exp(-(((q4x-xb+s*150/z)/(430/z+50))**2+((q4y-yb)/(95/z+26))**2))+.20*np.exp(-((q4x-x)**2+(q4y-y)**2)/(2*(150/z+25)**2))))[...,None]*c
        if q<0: continue
        d=np.hypot(q4x-x,q4y-y);HA+=(f*(.055*np.exp(-d/(22/z+8))+.0065*np.exp(-d/(105/z+50))))[...,None]*c*f32([.82,1,1.0])
        r=5.2/z+1.1;x0,y0,x1,y1=[int(v/2) for v in (x-5*r-14,y-4*r,x+5*r+14,y+5*r)];x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W//2),min(y1,H//2)
        if x1>x0 and y1>y0:
            gx,gy=np.meshgrid(np.arange(x0,x1)*2.,np.arange(y0,y1)*2.);m=0
            for e in (-1,0,1):                       # petit file pendant la pose
                zz=z+e*.008;u=(gx-VX-s*(640+70*al[0])/zz)/(1.5*r);v=(gy-VY+(500+45*al[1])/zz)/(.8*r);m=m+np.exp(-(u*u+v*v)**1.5)/3
            AM[y0:y1,x0:x1]+=(f*.95*m)[...,None].astype('float32')*(.55+.45*c)
        p=[(x-s*6/z,y-5/z),(x+s*70/z,y-14/z),(x+s*88/z,y+8/z),(xb,yb)];cv2.polylines(PO,[np.int32(np.array(p)*16)],False,int(150*f*cl(z/1.1)),max(1,int(6/z)),cv2.LINE_AA,4)
    return F,HA,AM,PO
@functools.lru_cache(None)
def tete(n):                     # centre et haut du casque pendant le plan, lisses
    d=P[n][1]-P[n][0];Q=np.linspace(0,d-.01,max(4,int(d*10)));O=[]
    for q in Q:
        m=source(n,q)[1]>.5;r=m[120:240].sum(0).astype('float32');r[:380]=0;r[1120:]=0;c=(r*np.arange(W)).sum()/max(r.sum(),1);col=m[:,int(c)];O.append((c,float(np.argmax(col)) if col.any() else 60.))
    O=np.array(O);k=np.ones(3)/3;return Q,np.convolve(np.pad(O[:,0],1,'edge'),k,'valid'),np.convolve(np.pad(O[:,1],1,'edge'),k,'valid')
CIBLE=.0100
@functools.lru_cache(None)
def expo(n):                     # CIBLE : clarte du torse ; meme exposition du pilote d'un plan a l'autre, mesuree sur le torse
    if P[n][2]==1: return 1.
    d=P[n][1]-P[n][0];c=int(tete(n)[1].mean());v=[np.median((lin(source(n,d*k)[0][480:720,c-130:c+130])@Y)) for k in (.1,.5,.9)];return float(np.clip(CIBLE/np.mean(v),.5,2.6))
def nuit(x,al,t,n):
    al=np.clip((al-(.30 if P[n][2]==1 else .12))/(.66 if P[n][2]==1 else .86),0,1);al=al*al*(3-2*al);E=lin(x);y=E@Y;l=x@Y;gris=y[...,None];E=gris+(E-gris)*.44
    # --- decor
    ciel=dn(sst((l-.40)/.16)*(1-al));nr=dn(1-al);S=up(gb(ciel,5)/(gb(nr,5)+.02))*((1-sst((YY-H*.68)/(H*.10))) if n=='C' else 1);bas=sst((YY-H*.50)/(H*.20))*(1-sst((S-.25)/.4));mc=sst((l-.37)/.17)*(1-bas)
    F,HA,AM,PO=decor_lum(t,n);F=up(F);HA=up(HA);AM=up(AM);po=gb(PO.astype('float32')/255,.9)[...,None]
    br=np.exp(-np.abs(VY+20-YY)/150.)                                    # brume claire a l'horizon
    nu=np.clip(l/(up(gb(dn(l*mc),14)/(gb(dn(mc),14)+.02))+.02),.7,1.3)
    fc=(.00080+.0016*br)[...,None]*f32([.72,.98,1.22])*(1+.35*(nu-1))[...,None]
    alb=np.minimum(E,.16)*1.15;fs=alb*(.026*f32([.78,1.,1.12])+1.1*F);fs=fs*(1/(1+np.maximum((fs@Y)-.011,0)/.026))[...,None]+f32([.00022,.00034,.00044])
    m=mc[...,None];fd=fc*m+fs*(1-m);fd=fd*(1-po)+.0006*po+HA*(1-.35*(1-m))+AM*(1-.45*(1-m)*(1-bas[...,None]))
    # --- pilote : relief estime, lampadaires qui arrivent de face, passent au-dessus puis eclairent le dos
    a8=dn(al);g1,g2=gb(a8,3),gb(a8,10);gx=up(cv2.Sobel(g1,-1,1,0)*.5+cv2.Sobel(g2,-1,1,0)*1.6);gy=up(cv2.Sobel(g1,-1,0,1)*.5+cv2.Sobel(g2,-1,0,1)*1.6)
    d1=up(gb(dn(al,4),3.2));bord=np.clip((1-d1)*2,0,1)
    ly=up(gb(dn(l*al),1.2)/(gb(a8,1.2)+.03));rx=cv2.Sobel(ly,-1,1,0,ksize=5)*.55;ry=cv2.Sobel(ly,-1,0,1,ksize=5)*.55      # plis du tissu
    Q,C,T=tete(n);q0=t-P[n][0];cx,ty=float(np.interp(q0,Q,C)),float(np.interp(q0,Q,T))
    pr=np.exp(-(((XX-cx)/430.)**2+((YY-ty-400)/330.)**2));LU=np.zeros((H,W,3),'float32')+(.065+.20*pr)[...,None]*f32([.80,1.,1.10]);RI=np.zeros_like(LU);SP=np.zeros((H,W,3),'float32')
    for s,z,c,q,_ in (rangee(t) if n!='E' else [(1,.7,FROID,-.05,0)]):
        fr=ex(((q+.10)/.20)**2,1)
        if fr>.01: LU+=(.48*fr*pr*np.clip(.80+s*((XX-cx)/900.)-1.0*s*gx-.9*gy+s*rx*1.2-ry*1.0,.06,2.2))[...,None]*c
        if q>-.05: 
            de=cl((q+.05)/.08)*ex(q,2.6);RI+=(de*np.clip(-s*gx*1.7+.9*gy*1.0+.02,0,1.6)*np.clip((1-d1)*2.1-.25,0,1))[...,None]*c
        v=(q+.22)/.50                                                 # reflet du lampadaire qui glisse sur le casque
        if 0<v<1:
            an=np.radians(20+70*v);hx=cx+s*(18+82*np.sin(an)*v);hy=ty+26+62*v+34*v*v;w=np.sin(np.pi*v)
            u1=((XX-hx)*np.cos(s*an*.8)+(YY-hy)*np.sin(s*an*.8))/(15+4*v);u2=(-(XX-hx)*np.sin(s*an*.8)+(YY-hy)*np.cos(s*an*.8))/3.2;SP+=(.15*w*np.exp(-(u1*u1+u2*u2))+.010*w*np.exp(-((XX-hx)**2+(YY-hy)**2)/(2*24**2)))[...,None]*c
    ea=E*expo(n);ea=ea/(1+np.maximum(ea@Y-.05,0)/.12)[...,None];ea=ea*(ea@Y/.06+.25)[...,None]**.22
    su=ea*(1-.72*bord)[...,None]*LU+(.012+.10*np.minimum(y,.12))[...,None]*RI*.36*al[...,None]**2*(.4 if P[n][2]==1 else 1)+SP+f32([.00022,.00032,.00042])
    return fd,su,al,d1
# ---- texte
@functools.lru_cache(None)
def trou(n,t0,t1,yc,h):
    b=P[n][0];I=[];J=[]
    for t in np.linspace(max(t0,b),min(t1,P[n][1])-.01,5):
        m=source(n,t-b)[1]>.5;s=m[110:250].sum(0).astype('float32');s[:380]=0;s[1120:]=0;c=int((s*np.arange(W)).sum()/max(s.sum(),1));l=m[max(0,int(yc-h/2)):int(yc+h*.42)].any(0);i=j=c
        while i>0 and l[i] and c-i<190: i-=1
        while j<W-1 and l[j] and j-c<190: j+=1
        I.append(i);J.append(j)
    return int(np.median(I)),int(np.median(J))
SER=dict(russo=.92,russoc=.66,rocker=.92,mont=1,bebas=1,anton=1.12,bodo=1,abril=.60,dafoe=1)
@functools.lru_cache(None)
def glyphe(ch,k,h):
    f=ImageFont.truetype(f"font/{'russo' if k=='russoc' else k}.ttf",500)
    if k=='mont': f.set_variation_by_axes([850])
    if k=='bodo': f=ImageFont.truetype('font/play.ttf',500);f.set_variation_by_axes([820])
    r=f.getbbox('H',anchor='ls');q=h/-r[1];b=f.getbbox(ch,anchor='ls');a=f.getlength(ch);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),ch,font=f,fill=255,anchor='ls')
    e=q*SER[k];g=np.asarray(im.resize((max(1,round(im.width*e)),max(1,round(im.height*q))),Image.LANCZOS),'float32')/255;return g,(b[0]-4)*e,(b[1]-4)*q,a*e
def pose_g(m,g,x,y,a=1.):
    x0,y0=int(np.floor(x)),int(np.floor(y));g=cv2.warpAffine(g,f32([[1,0,x-x0],[0,1,y-y0]]),(g.shape[1]+1,g.shape[0]+1));h,w=g.shape;a0,b0,a1,b1=max(x0,0),max(y0,0),min(x0+w,W),min(y0+h,H)
    if a1>a0 and b1>b0: m[b0:b1,a0:a1]=np.maximum(m[b0:b1,a0:a1],g[b0-y0:b1-y0,a0-x0:a1-x0]*a)
@functools.lru_cache(8)
def lettres(k,n):      # une couche par lettre ; le mot passe derriere le casque, qui cache au plus un cinquieme des deux lettres voisines
    t0,t1,tx,po,co,en,h=M[k];yc=38+h/2;i,j=trou(n,t0,t1,yc,h)
    if po=='dafoe':
        f=ImageFont.truetype('font/dafoe.ttf',430);R=[]
        for s,d in (('ye',0),('ah',1)):
            b=f.getbbox(s,anchor='ls');im=Image.new('L',(W,H));ImageDraw.Draw(im).text((i+34-b[2] if not d else j-34-b[0],300),s,font=f,fill=255,anchor='ls');m=cv2.warpAffine(np.asarray(im),cv2.getRotationMatrix2D(((i+j)/2,250),6,1),(W,H));R.append(m.astype('float32')/255)
        return [np.maximum(*R)],(i+j)/2,yc
    tr=h*(.03 if po=='mont' else .045);L=list(tx);ech=1.
    for _ in range(14):
        G=[glyphe(c,po,int(h*ech)) for c in L];w=[g[3]+tr for g in G];best=None
        for s in range(1,len(L)):
            if tx=='CALIFORNIA' and s!=5: continue
            if L[s]=="'" or (s==1 and L[0]=="'"): continue
            cg,cd=min(.27*w[s-1],56),min(.27*w[s],56);a,b=sum(w[:s]),sum(w[s:]);x0=i+cg-a;x1=j-cd+b;dep=max(34-x0,0)+max(x1-(W-34),0);v=dep*4+abs(x0-(W-x1))*.5
            if best is None or v<best[0]: best=(v,s,x0,j-cd,dep)
        if best[4]<=0: break
        ech*=.94
    v,s,x0,xr,_=best;O=[];yb=38+h*(1+ech)/2
    for e,g in enumerate(G):
        if e==s: x0=xr
        m=np.zeros((H,W),'float32');pose_g(m,g[0],x0+g[1],yb+g[2]);O.append(m);x0+=w[e]
    return O,(i+j)/2,yc
def zoom(m,k,cx,cy): return cv2.warpAffine(m,f32([[k,0,(1-k)*cx],[0,k,(1-k)*cy]]),(W,H)) if abs(k-1)>1e-4 else m
@functools.lru_cache(4)
def entier(k,n): return functools.reduce(np.maximum,lettres(k,n)[0])
@functools.lru_cache(2)
def contour(k,n):
    m=entier(k,n);e=np.ones((5,5),'uint8');return cv2.dilate(m,np.ones((3,3),'uint8'))-cv2.erode(m,e)
def texte(t,n):                # (masque, couleur, flot rouge)
    k=next((i for i,m in enumerate(M) if m[0]<=t<m[1]),None)
    if k is None: return None
    t0,t1,tx,po,co,en,h=M[k];q=t-t0;O,cx,cy=lettres(k,n);flot=0.
    if en=='tape':
        d=TAPE[tx]/len(O);m=np.zeros((H,W),'float32')
        for e,g in enumerate(O):
            a=cl((q-e*d)/.07)
            if a>0: m=np.maximum(m,g*a)
    elif en=='contour':
        m=contour(k,n)*.55*cl(q/.05)
        for e,g in enumerate(O): m=np.maximum(m,g*cl((q-.05-e*.045)/.05))
    elif en=='vague':          # le mot arrive enorme et flou, noie le decor en rouge, puis se pose
        u=1-ss(q/.30);u=u**1.6;z=1+2.6*u;s=70*u;m=zoom(entier(k,n),z,cx,cy)
        if s>.5: m=up(gb(dn(m),s/8)) if s>9 else gb(m,s)
        flot=.92*ex(max(q-.03,0),20)*cl(q/.016)
        m=m*cl(q/.016)
    else: m=zoom(entier(k,n),1+.07*ex(q,26),cx,cy)*cl((q+.012)/.03)
    return zoom(m,1+.018*q,cx,cy),COL[co],flot,co
@functools.lru_cache(1)
def signe(n):
    i,j=trou(n,1.98,2.2,180,200);f=ImageFont.truetype('font/rocker.ttf',170);im=Image.new('L',(W,H));b=f.getbbox('a');ImageDraw.Draw(im).text(((i+j)/2-(b[2]+b[0])/2,235-(b[3]+b[1])/2),'a',font=f,fill=255);return np.asarray(im,'float32')/255
GR=[gb(np.random.default_rng(k).normal(0,1,(H,W)).astype('float32'),.7) for k in range(7)]
CL={k:lin(v[None])[0] for k,v in COL.items()}
def image(t):
    n=next((k for k,p in P.items() if p[0]<=t<p[1]),'X');x,a=source(n,t-P[n][0]);fd,su,al,d1=nuit(x,a,t,n);T=texte(t,n);A_=al[...,None]
    if T:
        m,c,flot,co=T;c=CL[co];M_=m[...,None]
        if flot>.01: fd=fd*(1-flot)+c*flot*(.55+np.clip((fd@Y)*3,0,.6))[...,None]
        fd=fd*(1-M_)+c*M_
        s=dn(np.maximum(m,flot*.8));su=su+c*(up(gb(s,6))*np.clip((1-d1)*1.8-.2,0,1)*(.10 if co!='B' else .035)+up(gb(s,22))*.006*(1 if co!='B' else .5))[...,None]      # le mot eclaire le pilote
    o=fd*(1-A_)+su*A_
    if 1.98<=t<2.20: s=(signe(n)*cl((t-1.98)/.05))[...,None];o=o*(1-s)+CL['R']*s
    # finition commune : halo de l'objectif, meme niveau de noir, meme grain pour le pilote et le decor
    h=np.minimum(dn(o,8),.55);o=o+up(gb(h,1.6))*.022+up(gb(h,7))*.016+up(gb(h,24))*.008
    o=np.maximum(o-f32([.00042,.00036,.00030]),0)*1.06;o=hlg(o);l=(o@Y)[...,None];o=l+(o-l)*.92
    o=o+(GR[int(t*30)%7]*.0060)[...,None]*np.clip(1.25-l*1.6,.25,1)
    return o*ss((t-T0+.02)/.16)
if __name__=='__main__':
    if sys.argv[1]=='img':
        for s in sys.argv[3:]: cv2.imwrite(f'{sys.argv[2]}/{float(s):06.2f}.png',(image(float(s))[...,::-1].clip(0,1)*65535).astype('uint16'))
        sys.exit()
    out,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r','120','-i','-','-vf',f'scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_inp,format=yuv420p10le,pad={FW}:{FH}:0:{Y0-1}:black','-c:v','libx265','-tag:v','hvc1','-preset','fast','-crf','13','-x265-params','log-level=error:pools=1:frame-threads=1:keyint=120:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1','-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc',out],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write((image(T0+(i+.5)/FPS).clip(0,1)*65535+.5).astype('uint16').tobytes())
    p.stdin.close();sys.exit(p.wait())
