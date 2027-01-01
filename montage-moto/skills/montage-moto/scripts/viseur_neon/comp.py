import sys,os,subprocess,functools;sys.path.insert(0,'py')
from couleur import *;from plans import *
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS=1440,810,120;FW,FH=1440,2560;Y0=(FH-H)//2
bas=np.load('son/o/basse.npy');PL={p[0]:p for p in P}
import soundfile as sf
_s,_=sf.read('son/mix_v5.wav');_m=np.abs(_s).max(1);NIV=np.array([_m[i*400:(i+1)*400+400].max() for i in range(len(_m)//400)])
@functools.lru_cache(12)
def brut(v,i):
    p=f'hd/{v}{i:04d}.npy'
    if os.path.exists(p): return np.load(p).astype('float32')/65535
    q=f'{v}c/{i:04d}.png';im=(cv2.imread(q) if os.path.exists(q) else cv2.imread(f'B/{i+1:04d}.png'))[:607] if v=='B' else (cv2.imread(q) if os.path.exists(q) else cv2.imread(f'A/{i+1:04d}.png')[438:842])
    return cv2.resize(im[...,::-1].astype('float32')/255,(1920,1080),interpolation=cv2.INTER_CUBIC).clip(0,1)
@functools.lru_cache(4)
def flux(v,i):
    g=lambda x:(cv2.cvtColor(cv2.resize(x,(960,540),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY)**.7*255).astype('uint8')
    a,b=g(brut(v,i)),g(brut(v,i+1));d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(0);d.setVariationalRefinementIterations(8)
    o=[]
    for p,q in((a,b),(b,a)): f=cv2.GaussianBlur(d.calc(p,q,None),(0,0),1.5);o.append(cv2.resize(f,(1920,1080))*2)
    return o
GX,GY=np.meshgrid(np.arange(1920,dtype='float32'),np.arange(1080,dtype='float32'))
def src(v,f):
    i=int(np.floor(f+1e-4));u=f-i
    if u<.02: return brut(v,i)
    if u>.98: return brut(v,i+1)
    ab,ba=flux(v,i);w=u*u*(3-2*u)
    R=lambda im,fl,k:cv2.remap(im,GX+fl[...,0]*k,GY+fl[...,1]*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return cl(R(brut(v,i),ba,u)*(1-w)+R(brut(v,i+1),ab,1-u)*w)
def cadre(x,z,cx,cy,rot=0.):
    """recadrage + rotation de camera ; le zoom monte juste assez pour ne jamais montrer de bord"""
    r=np.radians(rot);z=max(z,abs(np.cos(r))+W/H*abs(np.sin(r))+.002) if rot else z
    w,h=1920/z,1080/z;cx=np.clip(cx*1920,w/2,1920-w/2);cy=np.clip(cy*1080,h/2,1080-h/2);s=W/w
    if rot:             # garde le cadre tourne a l'interieur de l'image
        bw=(w*abs(np.cos(r))+h*abs(np.sin(r)))/2;bh=(w*abs(np.sin(r))+h*abs(np.cos(r)))/2
        cx=np.clip(cx,min(bw,960),max(1920-bw,960));cy=np.clip(cy,min(bh,540),max(1080-bh,540))
    if s<.95: x=cv2.GaussianBlur(x,(0,0),.42*(1/s-.9))if 1/s>1.05 else x
    C,S=s*np.cos(r),s*np.sin(r);return cl(cv2.warpAffine(x,f32([[C,-S,W/2-C*cx+S*cy],[S,C,H/2-S*cx-C*cy]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))
def roll(n,t):
    """rotation de camera : derive lente + coup d'epaule a l'entree du plan"""
    if n not in ROLL: return 0.
    p=PL[n];a,b,k=ROLL[n];u=cl((t-p[1])/(p[2]-p[1]));return a+(b-a)*ease(u)+k*np.exp(-max(t-p[1],0)/.11)
def cam(n,t):
    p=PL[n];u=cl((t-p[1])/(p[2]-p[1]));u=1-(1-u)**1.7;a,b=p[6],p[7];z,cx,cy=[a[k]+(b[k]-a[k])*u for k in range(3)]
    if t>=D-.01 and p[5]>0 and n!='h': z*=1+.036*min(bas[min(int(t*1000),len(bas)-1)]/.45,1)
    if t>=D and p[5] and p[8]!='match':      # secousse d'impact a la coupe
        q=t-p[1];k=.0075*np.exp(-max(q,0)/.075)*(q>=0);z*=1+.012*np.exp(-max(q,0)/.12);cx+=k*np.sin(q*95);cy+=k*np.cos(q*78)
    r=roll(n,t);return (z,cx,cy,r)
@functools.lru_cache(40)
def stat(n):
    p=PL[n];k=[pos(n,p[1]+(p[2]-p[1])*q) for q in(.15,.5,.85)]
    s=mesure([cadre(brut(p[3],int(f)),*cam(n,p[1]+.01)) for f in k]);s['lampe']=LAMPE.get(n);s['hor'],s['dh']={'i1':(.045,.03),'f1':(.045,.03),'i2':(.10,.05),'f2':(.10,.05)}.get(n,(.40,.25));return s
def logo(x):
    """masque doux du logo rouge : la plus grande tache rouge vif"""
    s=petit(x,2);r,g,b=s[...,0],s[...,1],s[...,2];k=((r>.30)&(r-g>.20)&(r-b>.20)&(g<.45*r+.02)).astype('uint8')
    k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)));n,l,st,_=cv2.connectedComponentsWithStats(k)
    if n<2: return None
    j=1+int(np.argmax(st[1:,4]))
    if st[j,4]<900: return None
    d=cv2.dilate((l==j).astype('uint8'),np.ones((9,9))).astype('float32');z=cv2.resize(gb(d,2.2),(W,H),interpolation=cv2.INTER_LINEAR)
    rr=ss(((x[...,0]-np.maximum(x[...,1],x[...,2]))-.05)/.16);return z,z*rr
def allume(y,x,g):
    m=logo(x)
    if m is None: return y
    z,t=m;t=t[...,None];l=(y@Y)[...,None];e=f32([1.,.016,.020])
    on=ss((x[...,0]-.17)/.48)[...,None]
    teinte=e*(.95*on)+f32([.55,.20,.18])*(max(g-1.3,0)*.50*on**4)
    y=y*(1-t)+t*(y*.10+teinte*g*1.55)
    s=petit((t*on*e).astype('float32'),8);halo=sum(cv2.resize(gb(s,r),(W,H),interpolation=cv2.INTER_LINEAR)*k for r,k in((1.6,.30),(6,.42),(18,.75)))
    return y+halo*g*(.45+np.clip(l*2.2,0,.9))
@functools.lru_cache(3)
def fixe(n): return plan(n,PL[n][1]+.004)
def plan(n,t):
    p=PL[n];x=cadre(src(p[3],pos(n,t)),*cam(n,t));s=stat(n)
    y=grade(x,s,cx={'d5':.47,'d1':.5,'i2':.6,'h':.55}.get(n,.5));g=neon(n,t)
    if n in INTRO:
        j=1. if t<X0 else 1-ss((t-X0)/.45)     # les couleurs partent quand la batterie meurt
        if j>0: y=y*(1-j)+joyeux(x,s)*j
    if g is not None: y=allume(y,x,g)
    return silhouette(n,t,y) if n in SIL else y
INTRO=('i3',)
# ---------- effets
def rideau(y,u):
    """obturateur : deux rideaux. u -1..1, ferme a 0"""
    h=int(round(H/2*(1-abs(u))))
    if h<=0: return y
    y=y.copy();y[:h]=0;y[H-h:]=0
    for k in range(3):
        if h+k<H//2: y[h+k]*=.3*(k+1);y[H-h-1-k]*=.3*(k+1)
    return y
def glisse(a,b,u,ax):
    """filage : l'ancien plan part, le nouveau arrive, flou dans le sens du mouvement"""
    L=W if ax else H;e=u*u*u*(u*(6*u-15)+10);v=30*u*u*(1-u)**2*L/(.26*FPS);o=int(round(e*L))
    c=np.concatenate([a,b],ax and 1 or 0);c=c[:,o:o+W] if ax else c[o:o+H]
    k=int(v*.9)|1
    return cv2.blur(c,(k,1) if ax else (1,k),borderType=cv2.BORDER_REPLICATE) if k>1 else c
def glitch(y,t,f):
    """lecture du capteur qui decroche"""
    r=np.random.default_rng(int(t*40));o=y.copy();n=7
    for _ in range(n):
        a=int(r.integers(0,H-20));h=int(r.integers(8,110));d=int(r.normal(0,46)*f);o[a:a+h]=np.roll(o[a:a+h],d,1)
    d=int(8*f);o[...,0]=np.roll(o[...,0],d,1);o[...,2]=np.roll(o[...,2],-d,1)
    b=(np.sin((np.arange(H)/H*5+t*17)*2*np.pi)>.55)[:,None,None];return o*(1-.30*f*b)
def tirage(im,cible,S,ang,dx,dy,bord=16):
    """pose une photo (bord blanc) sur cible"""
    w,h=W+2*bord,H+2*bord;c=np.full((h,w,3),.80,'float32');c[bord:-bord,bord:-bord]=np.minimum(im,1.6)
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,S);M[0,2]+=W/2-w/2+dx;M[1,2]+=H/2-h/2+dy
    k=cv2.GaussianBlur(c,(0,0),.5/S) if S<.8 else c
    q=cv2.warpAffine(k,M,(W,H),flags=cv2.INTER_LINEAR);a=cv2.warpAffine(np.ones((h,w),'float32'),M,(W,H),flags=cv2.INTER_LINEAR)
    o=cv2.resize(gb(cv2.resize(a,(360,202)),5),(W,H));return cible*(1-.75*o*(1-a))[...,None]*(1-a[...,None])+q*a[...,None]
F=lambda n,s:ImageFont.truetype(f'font/{n}.ttf',s)
B,R_,M_='B612Mono-Bold','B612Mono-Regular','Michroma-Regular'
BLANC=f32([.92,.92,.90]);ROUGE=f32([.80,.012,.018])
class Calque:
    def __init__(s): s.b=Image.new('L',(W*2,H*2));s.r=Image.new('L',(W*2,H*2));s.B=ImageDraw.Draw(s.b);s.R=ImageDraw.Draw(s.r)
    def txt(s,x,y,t,f=B,z=24,r=0,a=255,an='la'): (s.R if r else s.B).text((x*2,y*2),t,font=F(f,z*2),fill=a,anchor=an)
    def lig(s,p,w=2,r=0,a=255): (s.R if r else s.B).line([(x*2,y*2) for x,y in p],fill=a,width=int(w*2))
    def rec(s,x0,y0,x1,y1,r=0,a=255,o=0,w=2): (s.R if r else s.B).rectangle([x0*2,y0*2,x1*2,y1*2],fill=None if o else a,outline=a if o else None,width=int(w*2))
    def pose(s,y,al=1.):
        g=lambda i:cv2.resize(np.asarray(i,'float32')/255,(W,H),interpolation=cv2.INTER_AREA)[...,None]*al
        b,r=g(s.b),g(s.r);om=cv2.resize(gb(petit(np.maximum(b,r)[...,0],4),2.0),(W,H))[...,None];y=y*(1-.45*np.clip(om*1.5,0,1));y=y*(1-b)+BLANC*b;return y*(1-r)+ROUGE*r
def coins(c,x0,y0,x1,y1,l,w=2,r=0,a=255):
    for x,y,i,j in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)): c.lig([(x+i*l,y),(x,y),(x,y+j*l)],w,r,a)
def viseur(y,t,n,al=1.):
    """interface camera de l'intro : tout y suit le son"""
    c=Calque();d=cl(t/.5);coins(c,46,42,W-46,H-42,44,2.5)
    if int(t*2)%2==0: c.R.ellipse([74*2,68*2,92*2,86*2],fill=255)
    c.txt(104,64,'REC',B,24);fr=int(t*120);c.txt(178,64,f'00:00:{int(t):02d}:{int(t*30)%30:02d}',R_,24)
    # batterie : se vide, rouge a la fin, clignote
    q=np.interp(t,[0,4,7.3,X0,X0+.7,X0+DS],[.34,.22,.12,.07,.02,0]);ro=q<.15;x0,y0=W-166,64
    vis=(not ro) or int((t-7.3)*5)%2==0 or t<7.3
    c.rec(x0,y0,x0+84,y0+30,ro,255 if vis else 90,1,2.5);c.rec(x0+87,y0+9,x0+92,y0+21,ro,255 if vis else 90)
    if vis: c.rec(x0+6,y0+6,x0+6+int(72*max(q,.03)),y0+24,ro)
    c.txt(x0-14,y0+1,f'{max(int(round(q*100)),0)}%',B,24,ro,255,'ra')
    c.txt(74,H-94,'1/250   F2.8   ISO 400',R_,22)
    # niveau sonore reel du son
    v=NIV[min(int(t*120),len(NIV)-1)];k=int(np.clip((20*np.log10(v+1e-5)+34)/32,0,1)*16)
    for i in range(16): c.rec(W-74-16*13+i*13,H-94,W-74-16*13+i*13+8,H-72,i>=13,255 if i<k else 60)
    y=c.pose(y,d*al)
    return y
def af(y,t,tp,cx,cy,w,h,d=.42):
    """mise au point avant la photo"""
    u=(t-(tp-d))/d
    if not 0<=u<1: return y
    e=1+.55*(1-ss(u/.55))**2;ok=u>.55;c=Calque();c_=(cx*W,cy*H);a=255 if (ok or int(t*16)%2) else 130
    coins(c,c_[0]-w/2*e,c_[1]-h/2*e,c_[0]+w/2*e,c_[1]+h/2*e,26,3.2,ok,a)
    return c.pose(y)
def photo(n,t,fond=0.,ang=-1.6,S1=.84,dy=0):
    """image figee, eclair, puis tirage a bord blanc"""
    tp=PL[n][1];q=t-tp;y=fixe(n)
    if q<.045: return rideau(y,-1+q/.045)
    u=ss((q-.10)/.20);z=rideau(y,(q-.045)/.045) if q<.09 else y
    if u>0: z=tirage(y,y*.045*(1-.0*u),1-(1-S1)*u-.008*max(q-.3,0),ang*u,0,dy*u,16)
    f=max(np.exp(-max(q-.05,0)/.050)*.90-.05,0) if q>=.05 else 0;return z*(1-.55*f)+f32([1.25,1.28,1.32])*f
def pile(t):
    y=np.zeros((H,W,3),'float32')+.0008
    for k,(v,i,tp,(dx,dy),an) in enumerate(PILE):
        q=t-tp
        if q<0: break
        im=vign(v,i,k);u=1-(1-cl(q/.16))**3;s=.60+.34*(1-u);y=tirage(im,y*(1-.35*u),s,an*u+(1-u)*an*2.2,dx*u,dy*u-40*(1-u),22)
        if q<.10: y=y+f32([1,1.02,1.05])*.22*np.exp(-q/.03)
    return y
@functools.lru_cache(6)
def vign(v,i,k):
    x=cadre(brut(v,i),1.04,.5,.5);s=mesure([x]);s['lampe']=[(.40,.18,.66,.50)] if k==3 else None;y=grade(x,s);return allume(y,x,1.5) if k==2 else y
@functools.lru_cache(6)
def masque(v,i):
    p=f'masq/{v}{i:04d}.png'
    return cv2.imread(p,0).astype('float32')/255 if os.path.exists(p) else None
def silhouette(n,t,y):
    """la moto s'illumine en blanc juste avant la coupe, puis un battement noir"""
    f=PL[n][2]-SIL[n];q=t-(f-.15)
    if q<0: return y
    m=masque(PL[n][3],int(round(pos(n,t))))
    if m is None: return y
    m=cadre(np.repeat(m[...,None],3,2),*cam(n,t))[...,:1];s=ss(q/.035)
    if .085<q<.118: return y*.12*(1-m)+y*.02*m                       # battement noir
    h=sum(cv2.resize(gb(petit(np.repeat(m,3,2),8),r),(W,H),interpolation=cv2.INTER_LINEAR)*k for r,k in((2,.30),(9,.28)))
    l=np.maximum(y@Y,0);b=gb(l,26)+.012;d=np.clip(l/b,0,3)[...,None]**.75;z=np.clip(.16+.62*d,0,1.75)     # moto incandescente, details visibles
    return y*(1-.62*s)*(1-m*s)+f32([1.,1.02,1.05])*z*m*s+h*s*(1-m)*.8
def expo(y,q,a=7.,tau=.034):
    """photo surexposee qui retombe a la bonne lumiere"""
    g=a*np.exp(-max(q,0)/tau)
    if g<.02: return y
    z=y*(1+g);w=min(.55*g/a,1);l=(z@Y)[...,None];z=z*(1-w)+l*w*f32([1.,1.01,1.03])+.05*(g/a)
    return np.minimum(z,np.maximum(y,1.55))
@functools.lru_cache(12)
def still(n,k):
    _,v,i,cm,f=RAF[n][k];x=cadre(brut(v,i),*cm);s=mesure([cadre(brut(v,i),1.,.5,.5)])
    s['lampe']=[(.30,.15,.85,.60)] if n=='fin' or (v,i)==('B',325) else None
    y=grade(x,s)
    if (v,i)==('B',124): y=allume(y,x,1.5)
    y=y*1.06
    if f: y=cv2.resize(y,(int(W*f[2]),int(H*f[2])),interpolation=cv2.INTER_AREA)
    return y
@functools.lru_cache(2)
def dernier(n): k=NOM.index(n)-1;return plan(NOM[k],P[k][2]-.004)
def rafale(n,t):
    """fenetres photo qui s'empilent en surexposition, puis plein ecran"""
    l=RAF[n];j=[k for k,a in enumerate(l) if a[0]<=t+1e-6] or [0];pl=[k for k in j if l[k][4] is None];q0=t-l[0][0]
    if pl:
        k=pl[-1];q=max(t-l[k][0],0);return expo(zoomlogo(still(n,k),1+.07*np.exp(-q/.05)+.020*min(q,1.2),.5,.5),q,7. if k==0 or l[0][4] else 4.)
    y=zoomlogo(dernier(n),1+.05*q0,.5,.5)*(1-.66*ss(q0/.10));y=y.copy()
    for k in j:
        q=max(t-l[k][0],0);im=still(n,k);h,w=im.shape[:2];cx,cy,_=l[k][4]
        im=expo(zoomwin(im,1+.09*np.exp(-q/.05)+.03*q),q,9.)
        if k<j[-1]: im=im*(1-.55*ss((t-l[k+1][0])/.10))
        x0,y0=int(cx*W-w/2),int(cy*H-h/2);e=8
        y[y0+e:y0+h+e,x0+e:min(x0+w+e,W)]*=.55
        y[y0:y0+h,x0:x0+w]=im
    return y
def zoomwin(y,z):
    h,w=y.shape[:2];return cv2.warpAffine(y,f32([[z,0,w/2*(1-z)],[0,z,h/2*(1-z)]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def flou(y,r): return cv2.resize(gb(petit(y,2),r/2),(W,H),interpolation=cv2.INTER_LINEAR) if r>.6 else y
def base(t,n):
    if n in RAF: return rafale(n,t)
    y=plan(n,t)
    for b in BIPS:                # mise au point qui cherche, calee sur les trois bips
        q=t-(b-.215)
        if 0<=q<.215 and n!='i3': y=flou(y,[9,0,5,0,2.5,0,0][min(int(q/.0325),6)])
    return y
def vrille(a,b,u,sens):
    """transition en vrille : on zoome en tournant dans le plan, et le suivant arrive en tournant"""
    im=a if u<.5 else b;v=u*2 if u<.5 else 2-2*u;o=0;N=19
    for k in range(N):
        w=cl(v+(k-(N-1)/2)*.019)**2.2;ang=sens*(30*w if u<.5 else -30*w);z=1+.95*w
        M=cv2.getRotationMatrix2D((W/2,H/2),ang,z);o=o+cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return gb(o/N,1.3) if abs(v)>.25 else o/N
DT=.13
def courant(t):
    for p in reversed(P):
        if p[1]<=t<p[2]+(1e-6 if p[0]=='fin' else 0) and not(p[0]=='on' and t<9.14): return p[0]
    return 'fin'
NOM=[p[0] for p in P]
def image(t):
    n=courant(t);k=NOM.index(n);p=PL[n];y=None
    nx=P[k+1] if k+1<len(P) else None
    # filages : a cheval sur la coupe
    for a,b,pb in((n,nx and nx[0],nx),(k and NOM[k-1],n,p)):
        if pb and pb[8] in('whip','whipv','vrille') and abs(t-pb[1])<DT:
            u=(t-pb[1]+DT)/(2*DT);A_=base(min(t,PL[a][2]-.005),a) if PL[a][5] else base(t,a);B_=plan(b,max(t,pb[1]));y=vrille(A_,B_,u,1 if b in('d2','d11') else -1) if pb[8]=='vrille' else glisse(A_,B_,u,pb[8]=='whip')
    if y is None: y=base(t,n)
    q=t-p[1]
    if p[8]=='obt' and q<.09: y=rideau(y,q/.09)
    if nx and nx[8]=='obt' and nx[1]-t<.06: y=rideau(y,(t-nx[1])/.06)
    if p[8]=='glitch' and q<.20: y=glitch(y,t,(1-q/.20)**.7)
    if nx and nx[8]=='glitch' and nx[1]-t<.08 and n not in RAF: y=glitch(y,t,1-(nx[1]-t)/.08)
    if n=='n1' and PL['n1'][2]-t<.20: u=1-(PL['n1'][2]-t)/.20;y=zoomlogo(y,1+1.1*u**2.2,.60,.49)
    if p[8]=='match' and q<.24: u=(1-q/.24)**2.4;y=zoomlogo(y,1+1.1*u,.28,.55)
    if p[8]=='expo' and q<.3: y=expo(flou(y,7*(1-q/.09)) if q<.09 else y,q,6.)
    if n=='d1' and q<.4: y=expo(y,q,11.,.055)
    if n=='on':                 # le courant revient : seules les lampes s'allument
        q=t-9.14;g=cl((t-9.30)/.42);l=(y@Y)[...,None];m=np.clip(y.max(-1,keepdims=True)-.95,0,1);hh=petit((y*m).astype('float32'),8)
        fl=1. if (int(t*26)%3 or t>9.58) else .15;y=(y*(.012+.05*g**3)+y*m*(.25+g)+cv2.resize(gb(hh,9),(W,H))*1.5*g)*fl*ss((t-9.22)/.1)
        if t>D-.03: y=y*0
    if n=='i3':
        if n=='i3' and t>X0:
            y=y*bat(t);u=(t-X0)/DS
            if u>.86:          # l'ecran s'ecrase en une ligne
                e=cl((u-.86)/.14);h=max(int(H*(1-e)**3),3);w=max(int(W*(1-ss((e-.55)/.45))),4);z=cv2.resize(y,(w,h),interpolation=cv2.INTER_AREA);y=np.zeros_like(y);a,b=(H-h)//2,(W-w)//2;y[a:a+h,b:b+w]=z*(1-e)+f32([.9,.95,1.])*1.5*e*(1-ss((e-.9)/.1))
        if t<.35: y=y*ss(t/.35)
    if n=='fin':
        y=y*(.80**sum(t>=a[0] for a in RAF['fin'][1:]))
        y=y*(1-ss((t-25.93)/.16))
    return y
def zoomlogo(y,z,cx,cy):
    M=f32([[z,0,cx*W*(1-z)],[0,z,cy*H*(1-z)]]);return cv2.warpAffine(y,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
GR=[gb(np.random.default_rng(k).normal(0,1,(H,W)).astype('float32'),.65) for k in range(9)];GR=[g/g.std() for g in GR]
def finir(y,t):
    s=hlg(np.maximum(y,0));l=s.max(-1,keepdims=True);return s+(GR[int(t*30)%9]*.0055)[...,None]*np.clip(l*6,0,1)*(1.15-.8*l)
if __name__=='__main__':
    if sys.argv[1]=='img':
        for s in sys.argv[3:]: y=image(float(s));cv2.imwrite(f'{sys.argv[2]}/{float(s):06.3f}.png',(sdr(np.maximum(y,0))[...,::-1]*255).round().astype('uint8'))
        sys.exit()
    out,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r','120','-i','-','-vf',f'scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_inp,format=yuv420p10le,pad={FW}:{FH}:0:{Y0-1}:black','-c:v','libx265','-tag:v','hvc1','-preset','fast','-crf','13','-x265-params','log-level=error:pools=1:frame-threads=1:keyint=120:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1','-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc',out],stdin=subprocess.PIPE)
    for i in range(i0,i1): t=(i+.5)/FPS;p.stdin.write((finir(image(t),t).clip(0,1)*65535+.5).astype('uint16').tobytes())
    p.stdin.close();sys.exit(p.wait())
