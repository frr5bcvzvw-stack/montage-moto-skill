# ENCORE - python comp.py sortie.mp4 i0 i1 | python comp.py img dossier t1 t2 ... (t = temps de sortie)
import sys,os,functools,subprocess,cv2,numpy as np
H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_,H_+'/../coul']
from PIL import Image,ImageDraw,ImageFont
from plans import P,T0,FIN
from profils import analyse,applique
cv2.setNumThreads(1);W,H,FPS=1440,810,120;FW,FH=1440,2560;Y0=(FH-H)//2;f32=np.float32
M2020=np.array([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]])
def hdr(h):
    c=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]);l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);return f32((M2020@l)**(1/2.4)*.90)
BLEU,BLANC,NOIR=hdr('#1c3cff'),hdr('#ececea'),hdr('#101012')
cl=lambda x:float(np.clip(x,0,1));ss=lambda x:cl(x)**2*(3-2*cl(x));ex=lambda q,k:float(np.exp(-k*max(q,0)))
V={n:np.memmap(f'w/{n}.raw','uint16','r').reshape(-1,H,W,3) for n,p in P.items() if p[2]==2 and os.path.exists(f'w/{n}.raw')}
A={n:np.memmap(f'w/{n}.mat','uint8','r').reshape(-1,H,W) for n in V if os.path.exists(f'w/{n}.mat')}
@functools.lru_cache(2)
def sr(n): return np.load(f'sr/{n}.npy',mmap_mode='r')
L709=((np.arange(256)/255)**2.2).astype('float32')
def vers_hlg(x8f):                       # extrait 1 (SDR) -> meme espace que l'extrait 2
    return (np.clip((x8f/255)**2.2@M2020.T.astype('float32'),0,1)**(1/2.4)*.93).astype('float32')
_dis=cv2.DISOpticalFlow_create(1)
@functools.lru_cache(2)
def flux(n,i):
    a,b=[cv2.resize(cv2.cvtColor(sr(n)[k],cv2.COLOR_RGB2GRAY),(720,405),interpolation=cv2.INTER_AREA) for k in (i,i+1)]
    up=lambda f:cv2.resize(cv2.GaussianBlur(f,(0,0),2),(W,H))*2
    return up(_dis.calc(a,b,None)),up(_dis.calc(b,a,None)),sr(n)[i].astype('float32'),sr(n)[i+1].astype('float32')
GX,GY=np.meshgrid(np.arange(W,dtype='float32'),np.arange(H,dtype='float32'))
def brut(n,q):
    _,_,s,d,v=P[n]
    if s==2: a=V[n];return a[int(np.clip(round(q*v*FPS),0,len(a)-1))].astype('float32')/65535
    x=q*v*30;N=len(sr(n));i=int(np.clip(np.floor(x),0,N-2));u=f32(np.clip(x-i,0,1));fa,fb,a,b=flux(n,i)
    if n in 'gl': return vers_hlg(a if u<.5 else b)     # gestes rapides : pas d'image inventee, sinon les doigts se dedoublent
    if u<.02: return vers_hlg(a)
    wa=cv2.remap(a,GX-fa[...,0]*u,GY-fa[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);wb=cv2.remap(b,GX-fb[...,0]*(1-u),GY-fb[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return vers_hlg(wa*(1-u)+wb*u)
@functools.lru_cache(None)
def mes(n): d=P[n][1]-P[n][0];return analyse([brut(n,d*k) for k in (.1,.5,.9)])
def mat(n,q):
    if n not in A: return None
    a=A[n];return np.clip((a[int(np.clip(round(q*FPS),0,len(a)-1))].astype('float32')/255-.08)/.84,0,1)
# passages de voitures (cote, premiere et derniere image) : plaques floutees derriere le pilote, bords doux
AUTO=dict(s=[('D',25,72),('D',192,245),('G',22,135)],k=[('G',-20,200)],h=[('D',28,82),('D',132,220)],f=[('D',-20,16),('D',148,220)],o=[('D',98,145)],v=[('D',100,158),('D',222,260)],d=[('D',40,120),('G',-20,120)],i=[('G',-20,130)])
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
def plan(n,q,z=1.):
    a=mat(n,q);x=brut(n,q)
    if a is not None: x=plaques(n,q,x,a)
    x=applique(x,'DARK',mes(n),force=1. if P[n][2]==2 else .5,sujet=a,grain=int(q*24))
    if z!=1:
        M=f32([[z,0,(1-z)*W*.45],[0,z,(1-z)*H*.35]]);x=cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_CUBIC)
        if a is not None: a=cv2.warpAffine(a,M,(W,H))
    return x,a
# --- place libre de chaque cote du casque, fixe pendant tout le plan
@functools.lru_cache(None)
def trou(n,y,h):
    a=A[n];I=[];J=[]
    for k in np.linspace(0,min(len(a)-1,int((P[n][1]-P[n][0])*FPS)),9).astype(int):
        m=a[k]>120;s=m[110:240].sum(0).astype('float32');s[:380]=0;s[1120:]=0;c=int((s*np.arange(W)).sum()/max(s.sum(),1));l=m[max(0,int(y-h/2)):int(y+h/2)].any(0);i=j=c
        while i>0 and l[i]: i-=1
        while j<W-1 and l[j]: j+=1
        I.append(i);J.append(j)
    return int(np.percentile(I,20)),int(np.percentile(J,80))
@functools.lru_cache(None)
def police(k,s):
    f=ImageFont.truetype(f'font/{k}.ttf',s)
    if k=='syne': f.set_variation_by_axes([800])
    return f
@functools.lru_cache(None)
def txt(k,t,h,lm=0,ext=1.):                 # mot en masque, hauteur de capitale h, largeur limitee a lm
    f=police(k,300);b=f.getbbox(t);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,font=f,fill=255);r=f.getbbox('H');q=h/(r[3]-r[1]);w=im.width*q*ext
    return np.asarray(im.resize((int(min(w,lm) if lm else w),int(im.height*q)),Image.LANCZOS),'float32')/255,(r[3]+r[1])/2*q-(b[1]-4)*q   # et ligne du milieu des capitales
def pose(z,c,m):
    m=m[...,None];return z*(1-m)+c*m
def zone(z,c,g,x,y,op=1.):                     # colle un masque g, coin haut gauche (x,y) au demi-pixel pres
    gh,gw=g.shape;x0,y0=int(np.floor(x)),int(np.floor(y));fx,fy=x-x0,y-y0
    g=cv2.warpAffine(g,f32([[1,0,fx],[0,1,fy]]),(gw+1,gh+1));a,b,c_,d=max(x0,0),max(y0,0),min(x0+gw+1,W),min(y0+gh+1,H)
    if c_<=a or d<=b: return
    g=g[b-y0:d-y0,a-x0:c_-x0,None]*op;C=c if c.ndim==1 else c[b:d,a:c_];z[b:d,a:c_]=z[b:d,a:c_]*(1-g)+C*g
K=[1.18,4.08,8.70,10.41,13.31,17.93,19.66,22.53,25.05,28.89,31.76]
batt=lambda t:max([ex(t-k,11) for k in K if t>=k] or [0.])
# --- style REPETITION
@functools.lru_cache(None)
def bande(t,h):
    g,_=txt('sge',t+'   ',h*3);w=police('sge',300).getlength(t+'  ')/g.shape[1];g=np.pad(g,((14,14),(0,70)));n=np.ones((13,13),'uint8');e=np.clip(cv2.dilate(g,np.ones((11,11)))-cv2.erode(g,np.ones((5,5))),0,1)
    r=lambda x:cv2.resize(x,(x.shape[1]//3,x.shape[0]//3),interpolation=cv2.INTER_AREA);e,g=r(e),r(g);return np.hstack([e]*6),np.hstack([g]*6),e.shape[1]
def repetition(z,g0,n,t,mot,hit,entree,G,D,sortie=99,tg=None,td=None,fond=None):
    h=80;yy=[58,158,258,358,458];l=cv2.GaussianBlur(cv2.resize(g0@f32([.26,.68,.06]),(180,101),interpolation=cv2.INTER_AREA),(0,0),5);l=cv2.resize(l,(W,H))
    k=np.clip((.40-l)/.10,0,1)[...,None];enc=NOIR*(1-k)+BLANC*k;E,P_,per=bande(mot,h)
    if fond is not None: enc=np.broadcast_to(BLANC,(H,W,3))
    for r,y in enumerate(yy):
        if r==2: continue
        q=t-entree-abs(r-2)*.045
        if q<0: continue
        s=1 if r%2 else -1;x=-per+(s*(70*q-520*ex(q,9)-(40*batt(t)))+r*171)%per;gh=E.shape[0];op=cl(q/.10)*cl((sortie-t)/.10)
        zone(z,enc,E,x-per,y-gh/2,op)
        u=t-hit-abs(r-2)*.055;f=cl(u/.02)*ex(u-.05,13) if u>0 else 0      # vague bleue sur le mot
        if f>.02: zone(z,BLEU,P_,x-per,y-gh/2,f*op)
    i,j=trou(n,yy[2],h);tg=hit if tg is None else tg;td=hit if td is None else td
    for m,t0,c in ((G,tg,0),(D,td,1)):
        q=t-t0
        if q<0 or not m: continue
        lim=(i-44) if not c else (W-112-j);g,mi=txt('sge',m,h*1.12,lim-6);k=1+.35*ex(q,15)+.05*batt(t);gg=cv2.resize(g,None,fx=1,fy=k,interpolation=cv2.INTER_LINEAR)
        x=(i+4-g.shape[1]) if not c else j-4
        x+=(-1 if not c else 1)*26*ex(q,16);zone(z,BLEU,gg,x,yy[2]-mi*k,cl(q/.025)*cl((sortie-t)/.10))
    return z
# --- style COLLAGE : lettres decoupees
KF=['ultra','elite','sge','syne','ultra','sge','elite'];CC=[(BLEU,BLANC),(NOIR,BLANC),(BLANC,NOIR),(BLANC,BLEU)]
@functools.lru_cache(None)
def papier(ch,s,w,h):                         # (image RVB, masque) d'un morceau de papier, agrandi x1,5
    r=np.random.default_rng(s*7919+ord(ch[0]));fd,en=CC[s%4];w2,h2=int(w*1.5),int(h*1.5*r.uniform(.93,1.12));g,mi=txt(KF[(s*3+ord(ch[0]))%7],ch,h*.93,int(w2*.78))
    e=int(h*.10);p=[(r.integers(0,e),r.integers(0,e)),(w2+r.integers(0,e),r.integers(0,e)),(w2+r.integers(0,e),h2+r.integers(0,e)),(r.integers(0,e),h2+r.integers(0,e))]
    S=(h2+e+6,w2+e+6);im=Image.new('L',(S[1]*2,S[0]*2));ImageDraw.Draw(im).polygon([(int(a*2+6),int(b*2+6)) for a,b in p],fill=255);m=np.asarray(im.resize((S[1],S[0]),Image.LANCZOS),'float32')/255
    t=cv2.GaussianBlur(r.normal(0,1,S).astype('float32'),(0,0),1.2);t2=cv2.GaussianBlur(r.normal(0,1,S).astype('float32'),(0,0),9);pa=fd*(1+.035*(t/t.std())+.02*(t2/t2.std()))[...,None]
    zz=pa.astype('float32');y,x=int(S[0]/2-mi),int(S[1]/2-g.shape[1]/2);gg=np.zeros(S,'float32');y=max(y,0);q=g[:S[0]-y,:S[1]-x];gg[y:y+q.shape[0],x:x+q.shape[1]]=q
    zz=pose(zz,en*(1+.02*(t/t.std()))[...,None],gg).astype('float32');return zz,m
def lettre(z,ch,s,cx,cy,w,h,rot,k,op=1.):
    im,m=papier(ch,s,w,h);gh,gw=m.shape;r=np.hypot(gh,gw)*k/3+8;x0,y0=int(cx-r),int(cy-r);n=int(2*r)+8;c,s_=np.cos(np.radians(rot))*k/1.5,np.sin(np.radians(rot))*k/1.5
    M=f32([[c,-s_,cx-x0-c*gw/2+s_*gh/2],[s_,c,cy-y0-s_*gw/2-c*gh/2]]);I=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR
    mm=cv2.warpAffine(m,M,(n,n),flags=I);ii=cv2.warpAffine(im,M,(n,n),flags=I,borderMode=cv2.BORDER_REPLICATE)
    a,b,c2,d=max(x0,0),max(y0,0),min(x0+n,W),min(y0+n,H)
    if c2<=a or d<=b: return
    o=cv2.GaussianBlur(cv2.warpAffine(mm,f32([[1,0,5+10*(k-1)],[0,1,6+12*(k-1)]]),(n,n)),(0,0),2.5);S=(slice(b-y0,d-y0),slice(a-x0,c2-x0));Z=z[b:d,a:c2]
    Z*=(1-.45*op*o[S][...,None]);q=mm[S][...,None]*op;Z[:]=Z*(1-q)+ii[S]*q
def decoupe(m):                               # l'apostrophe reste avec sa lettre
    o=[]
    for c in m:
        if c=="'": o[-1]+=c
        else: o.append(c)
    return o
def collage(z,n,t,mots,sortie=99,fin=None):       # mots : (texte, cote 0/1, rang, debut, fin de la voix)
    gs=0
    for m,co,rg,t0,t1 in mots:
        y,h=((150,132),(326,122))[rg];i,j=trou(n,y,h);a,b=((42,i-6) if co==0 else (j+6,W-108));m=decoupe(m);L=len(m);p=min((b-a)/L,124);x0=(b-p*L) if co==0 else a;h=min(h,p*1.75)
        for e,ch in enumerate(m):
            gs+=1
            if ch==' ': continue
            td=t0+(t1-t0)*e/max(L,1);q=t-td
            if q<0: continue
            r=np.random.default_rng(gs*31+ord(ch[0]));rot=r.uniform(-8,8);cx,cy=x0+p*(e+.5),y+r.uniform(-9,9);st=np.random.default_rng(int(t*8)*97+gs);rot+=st.uniform(-1.3,1.3);cx+=st.uniform(-1,1);cy+=st.uniform(-1,1)
            k=1+.55*ex(q,24)+.045*batt(t);rot+=r.choice([-1,1])*16*ex(q,20);op=cl(q/.02)*cl((sortie-t)/.06)
            if fin:
                v=t-fin[1]-r.uniform(0,.12)
                if v>0:
                    if fin[0]=='chute': cy+=2600*v*v;rot+=r.uniform(-220,220)*v
                    if fin[0]=='envol': cy-=260*v*v+50*v;cx+=(1 if co else -1)*40*v+14*np.sin(v*6+gs);rot+=r.uniform(-60,60)*v
                    if fin[0]=='cache': u=ss(v/.20);cx+=((i+j)/2-cx)*u;cy+=(210-cy)*u
            if ''.join(m)=='CŒUR': d=(t-t0)%.58;k*=1+.13*ex(d,9)
            lettre(z,ch,gs+e//4,cx,cy,p*1.04,h,rot,k,op)
    return z
def image(ts):
    t=ts+T0;n=next((k for k,p in P.items() if p[0]<=t<p[1]),'v');q=t-P[n][0];z=1+.03*ex(q,9) if any(abs(P[n][0]-k)<.03 for k in K) else 1.;g,a=plan(n,q,z)
    if a is None:
        if t<.85: g=g*ss((t-T0)/.25)
        return g
    o=g.copy();m=a[...,None];noir=None
    for k0 in (1.18,):                           # un seul eclat bleu, derriere le pilote
        if 0<=t-k0<.3: u=.85*ex(t-k0,14);o=o*(1-u)+BLEU*u
    if n=='c': collage(o,n,t,[('TES',0,0,3.80,3.95),('YEUX',1,0,3.98,4.20),('TON',0,1,4.40,4.54),('CŒUR',1,1,4.60,4.82)])
    if n=='d': repetition(o,g,n,t,'MENTENT',5.10,5.05,'MENTENT','MENTENT')
    if n=='f':
        if t<6.98: collage(o,n,t,[('PLUS',0,0,6.55,6.60),('LÀ',1,0,6.60,6.68)],sortie=6.98)
        else: repetition(o,g,n,t,'MANQUE',7.50,7.0,'MANQUE','MANQUE')
    if n=='h': collage(o,n,t,[('UNE',0,0,9.60,9.72),('MINUTE',1,0,9.78,10.05)])
    if n=='i': collage(o,n,t,[('GOÛTS',0,0,10.52,10.76),('DE LUXE',1,0,10.80,11.06)])
    if n=='k':
        if t<13.27: collage(o,n,t,[('JE',0,0,12.76,12.84),('VEUX',1,0,12.88,13.04)])
        else: repetition(o,g,n,t,'MEILLEUR',13.31,13.27,'LE','MEILLEUR')
    if n=='m': collage(o,n,t,[('TES',0,0,16.14,16.28),('ENVIES',1,0,16.34,16.64)])
    if n=='n': collage(o,n,t,[('TU TE',0,0,17.14,17.32),('CACHES',1,0,17.36,17.56)],fin=('cache',17.66))
    if n=='o' and t>18.1: repetition(o,g,n,t,'SENSIBLES',18.70,18.10,'FEMMES','SENSIBLES',sortie=19.45,tg=18.38)
    if n=='p': collage(o,n,t,[('TIRER',0,0,20.24,20.46),('DESSUS',1,0,20.50,20.68),('SANS',0,1,20.72,20.92),('HÉSITER',1,1,20.98,21.24)])
    if n=='q': collage(o,n,t,[("T'INQUIÈTE",0,0,21.96,22.34),('PAS',1,0,22.46,22.56)])
    if n=='s': collage(o,n,t,[("C'EST",0,0,25.28,25.38),('FINI',1,0,25.40,25.62)],fin=('chute',25.80))
    if n=='u': collage(o,n,t,[('BESOIN',0,0,28.22,28.50),("D'AIR",1,0,28.72,28.95)],fin=('envol',29.15))
    if n=='v' and t>30.4:
        u=0.
        if t>=31.76: u=1.;o[:]=0;g=g*0
        repetition(o,g,n,t,'CETTE NUIT',31.36,30.4,'CETTE','NUIT',tg=30.92,fond=1 if u else None)
    o=o*(1-m)+g*m
    return o*(1-ss((t-32.05)/.45))
if __name__=='__main__':
    if sys.argv[1]=='img':
        for s in sys.argv[3:]: cv2.imwrite(f'{sys.argv[2]}/{float(s):06.2f}.png',(image(float(s))[...,::-1].clip(0,1)*65535).astype('uint16'))
        sys.exit()
    out,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r','120','-i','-','-vf',f'scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_inp,format=yuv420p10le,pad={FW}:{FH}:0:{Y0-1}:black','-c:v','libx265','-tag:v','hvc1','-preset','fast','-crf','14','-x265-params','log-level=error:pools=1:frame-threads=1:keyint=120:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1','-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc',out],stdin=subprocess.PIPE)
    for i in range(i0,i1): p.stdin.write((image(i/FPS).clip(0,1)*65535+.5).astype('uint16').tobytes())
    p.stdin.close();sys.exit(p.wait())
