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
# ---- lampadaires : une rangee de chaque cote, un passage par temps
BEAT=.4875
ROULIS={}                      # inclinaison de l'horizon par plan (degres, + = la droite descend)
def lampes(t,n):
    o=np.zeros((H//4,W//4,3),'float32');co=np.zeros_like(o);g=[0.,0.];po=np.zeros((H,W),'uint8')
    if n in 'E': return o,co,g,po
    k0=int(np.floor((t-1.67)/BEAT));gy,gx=YY[:H//4,:W//4],XX[:H//4,:W//4];an=np.radians(ROULIS.get(n,0));ca,sa=np.cos(an),np.sin(an);R=lambda x,y:(690+(x-690)*ca-(y-585)*sa,585+(x-690)*sa+(y-585)*ca)
    for k in range(k0-9,k0+1):
        q=t-1.67-k*BEAT;c=k%2;z=.62+q*1.45;s=1 if c else -1
        if q<0: continue
        ch=k%5 in (1,3);T1=f32([.62,.40,.17]) if ch else f32([.30,.50,.52]);T2=f32([.95,.74,.46]) if ch else f32([.80,.90,.92]);f0=cl(q/.05)*cl((5.2-z)/1.2)
        for e in (0,.004,.008):
            zz=z+e*1.45;x,y=R(690+s*640/zz,585-500/zz);x/=4;y/=4;r=2.3/zz+.4;d2=(gx-x)**2+(gy-y)**2;f=f0/3
            co+=(f*np.exp(-d2/(2*r*r)))[...,None]*T2;o+=(f*(.34*np.exp(-d2/(2*(r*3.2)**2))+.085*np.exp(-d2/(2*(r*10+5)**2))))[...,None]*T1
        p=[R(690+s*640/z,585-500/z),R(690+s*760/z,585-512/z),R(690+s*775/z,585-480/z),R(690+s*775/z,585+150/z)];cv2.polylines(po,[np.int32(np.array(p)*16)],False,int(215*f0),max(1,int(7/z)),cv2.LINE_AA,4)
        g[c]+=ex(q,4.2)*cl(q/.05)
    return o,co,g,po
def nuit(x,al,t,n):
    y=x@Y;c=x-y[...,None];al=al*al*(3-2*al)
    ciel=dn(sst((y-.36)/.14)*(1-al));nr=dn(1-al);S=up(gb(ciel,5)/(gb(nr,5)+.02));sol=(sst((YY-H*.50)/(H*.20))*(1-sst((S-.25)/.4)))
    haut=.125*(np.clip(y,0,1)/.85)**2.7*(.55+.75*sst(YY/(H*.75)));bas=.36*np.clip(y,0,1)**1.30;bas=.24*np.tanh(bas/.24)
    yb=.80*haut*(1-sol)+1.2*bas*sol;fd=yb[...,None]*(1+f32([-.22,.0,.34])*(1-sol)[...,None]+f32([-.30,.07,.10])*sol[...,None])+c*(.05+.25*sol)[...,None]+f32([.006,.008,.016])
    L,K,g,po=lampes(t,n);L,K=up(L),up(K);po=(gb(po.astype('float32')/255,.8))[...,None];fd=fd*(1-po)+f32([.012,.018,.022])*po
    fd=fd*(1+(.5*(g[0]*np.clip(1.1-XX/(W*.6),0,1)+g[1]*np.clip(XX/(W*.6)-.55,0,1))*sol)[...,None])+L*(1+.8*y)[...,None]+K
    # pilote : sombre, eclaire de cote par les lampadaires ; les reflets du ciel de jour sur les bords sont eteints
    d1=up(gb(dn(al,4),4));bord=np.clip((1-d1)*2,0,1)*al;yp=np.clip(y,0,1)
    cote=g[0]*np.clip(1.15-XX/(W*.55),0,1)+g[1]*np.clip((XX-W*.40)/(W*.5)+.1,0,1)
    yp=.80*yp**1.40*(1-.62*bord)*(.72+.95*cote)
    su=yp[...,None]*(1+f32([-.16,.03,.10]))+c*.42*np.clip(yp*2.2,.15,1)[...,None]+f32([.10,.18,.19])*(cote*np.clip((1-d1)*1.6-.25,0,1)*al)[...,None]+f32([.005,.006,.010])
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
SER=dict(mont=1,bebas=1,anton=1.12,bodo=1,abril=.60,dafoe=1)
@functools.lru_cache(None)
def glyphe(ch,k,h):
    f=ImageFont.truetype(f'font/{k}.ttf',500)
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
    i,j=trou(n,1.98,2.2,180,200);f=ImageFont.truetype('font/dafoe.ttf',210);im=Image.new('L',(W,H));b=f.getbbox('a');ImageDraw.Draw(im).text(((i+j)/2-(b[2]+b[0])/2,235-(b[3]+b[1])/2),'a',font=f,fill=255);return np.asarray(im,'float32')/255
GR=[gb(np.random.default_rng(k).normal(0,1,(H,W)).astype('float32'),.7) for k in range(7)]
def image(t):
    n=next((k for k,p in P.items() if p[0]<=t<p[1]),'X');x,a=source(n,t-P[n][0]);fd,su,al,d1=nuit(x,a,t,n);T=texte(t,n);lum=None
    if T:
        m,c,flot,co=T
        if flot>.01: fd=fd*(1-flot)+c*(.35*flot)*1.9*(.95+.9*np.clip(fd@Y,0,.5))[...,None]
        s=dn(m);ha=up(gb(s,2.2)*.10+gb(s,9)*.16);fd=fd+c*ha[...,None];fd=fd*(1-m[...,None])+c*m[...,None]
        lum=up(gb(np.maximum(s,flot*.9),7));su=su+c*(lum*np.clip((1-d1)*1.7-.1,0,1)*al*(.34 if co!='B' else .20))[...,None]   # le mot eclaire le contour du pilote
    o=fd*(1-al[...,None])+su*al[...,None]
    if 1.98<=t<2.20: s=(signe(n)*cl((t-1.98)/.05))[...,None];o=o*(1-s)+COL['R']*s
    o=o+(GR[int(t*30)%7]*.0042)[...,None]*np.clip(.5+o*4,0,1.2)
    return o*ss((t-T0+.02)/.16)
if __name__=='__main__':
    if sys.argv[1]=='img':
        for s in sys.argv[3:]: cv2.imwrite(f'{sys.argv[2]}/{float(s):06.2f}.png',(image(float(s))[...,::-1].clip(0,1)*65535).astype('uint16'))
        sys.exit()
    out,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r','120','-i','-','-vf',f'scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_inp,format=yuv420p10le,pad={FW}:{FH}:0:{Y0-1}:black','-c:v','libx265','-tag:v','hvc1','-preset','fast','-crf','13','-x265-params','log-level=error:pools=1:frame-threads=1:keyint=120:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1','-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc',out],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write((image(T0+(i+.5)/FPS).clip(0,1)*65535+.5).astype('uint16').tobytes())
    p.stdin.close();sys.exit(p.wait())
