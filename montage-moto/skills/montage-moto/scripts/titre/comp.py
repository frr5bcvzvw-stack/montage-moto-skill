# LOSER - python comp.py sortie.mp4 i0 i1   |   python comp.py img t1 t2 ...
import cv2,numpy as np,subprocess,sys,glob,os,functools,runpy
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FW,FH,FPS=1440,810,1440,2560,120; Y0=(FH-H)//2; HERE=os.path.dirname(os.path.abspath(__file__))
MAT=runpy.run_path(HERE+'/plans.py')['MAT']
V={os.path.basename(f)[:-4]:np.memmap(f,'uint16','r').reshape(-1,H,W,3) for f in glob.glob('w/*.raw')}
A={n:np.memmap(f'w/{n}.mat','uint8','r').reshape(-1,H,W) for n in MAT if os.path.exists(f'w/{n}.mat')}
Y=np.float32([.2627,.678,.0593])
def hdr(h):      # couleur d'ecran (#rrggbb) -> signal HLG BT.2020, blanc papier a 75 %
    c=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]); l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    l=np.array([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]])@l; d=l*.203; y=float(d@Y); e=d*(max(y,1e-6)**(1/1.2-1))
    return np.float32(np.where(e<=1/12,np.sqrt(3*e),.17883277*np.log(np.maximum(12*e-.28466892,1e-6))+.55991073))
BORD,NOIR,BLANC,SANG=hdr('#5f0a1b'),hdr('#000000'),hdr('#f4efe9'),hdr('#c0101c')
# --- etalonnage cinema : pellicule douce, ombres petrole, hautes lumieres dorees, grain fin
_x=np.linspace(0,1,65536); _cx=[0,.03,.10,.20,.35,.50,.65,.80,.90,1]; _cy=[.006,.022,.072,.168,.338,.508,.66,.79,.858,.91]
from math import factorial
def _pchip(x,X,Y):
    X,Y=np.array(X),np.array(Y); h=np.diff(X); d=np.diff(Y)/h; m=np.r_[d[0],[2/(1/a+1/b) for a,b in zip(d[:-1],d[1:])],d[-1]]; k=np.clip(np.searchsorted(X,x)-1,0,len(h)-1); t=(x-X[k])/h[k]
    return (1+2*t)*(1-t)**2*Y[k]+t*(1-t)**2*h[k]*m[k]+t*t*(3-2*t)*Y[k+1]+t*t*(t-1)*h[k]*m[k+1]
COURBE=_pchip(_x,_cx,_cy).astype('float32')
_r=np.random.default_rng(7); GRAIN=[]
for _ in range(9):
    g=cv2.GaussianBlur(_r.normal(0,1,(H,W)).astype('float32'),(0,0),.75); GRAIN.append(g/g.std())
OM,HL=np.float32([-.009,.002,.009]),np.float32([.013,.002,-.019])
def plan(n,q,z=1.0,grain=True):
    v=V[n]; i=int(np.clip(round(q*FPS),0,len(v)-1)); x=COURBE[v[i]]; l=(x@Y)[...,None]; c=x-l
    R_,G_,B_=x[...,:1],x[...,1:2],x[...,2:]; bl=np.clip((B_-np.maximum(R_,G_))*7,0,1); ve=np.clip((G_-np.maximum(R_,B_))*9,0,1)
    fr=np.clip((np.minimum(G_,B_)-R_)*6,0,1); c=c*(.92-.14*bl-.22*ve-.30*fr); c[...,1:2]+=.003*bl; c[...,:1]+=.014*ve                                  # ciel vers le petrole, verts vers l'olive
    so=np.clip(1-l/.42,0,1)**1.3*np.clip(l/.05,0,1); hi=np.clip((l-.46)/.34,0,1)**1.2*(1-.75*bl)
    x=l+c+OM*so+HL*hi
    if z!=1: x=cv2.warpAffine(x,np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H*.42]]),(W,H),flags=cv2.INTER_CUBIC)
    if grain: x=x+GRAIN[int(q*24)%9][...,None]*(.0062*np.clip(l*5,0,1)*(1.15-.7*l))
    return np.clip(x,0,1)
def mat(n,q):
    a=A[n]; a=a[int(np.clip(round(q*FPS),0,len(a)-1))].astype('float32')/255; a=np.clip((a-.10)/.82,0,1); 
    if n=='T': a[:,1345:]=0
    return a
def uni(c): return np.broadcast_to(c,(H,W,3)).astype('float32').copy()
def mix(b,c,m): m=m[...,None]; return b*(1-m)+c*m
ex=lambda q,k: np.exp(-k*max(q,0)); cl=lambda x:float(np.clip(x,0,1)); ss=lambda x:cl(x)**2*(3-2*cl(x))
# --- lettres de LOSER : la police change en rafale
POL="BowlbyOne RubikGlitch UnifrakturCook DelaGothicOne Monoton AlfaSlabOne NewRocker RubikMonoOne FascinateInline GasoekOne PressStart2P Shrikhand BungeeInline Syne FasterOne Limelight RubikWetPaint Chango Bangers BungeeShade".split()
@functools.lru_cache(None)
def fnt(n,s):
    f=ImageFont.truetype(f'font/{n}.ttf',s)
    if n=='Syne': f.set_variation_by_axes([800])
    return f
@functools.lru_cache(None)
def gly(ch,n):   # lettre ramenee a 600 px de haut, largeur tenue
    f=fnt(n,640); b=f.getbbox(ch); im=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4)); ImageDraw.Draw(im).text((2-b[0],2-b[1]),ch,font=f,fill=255)
    bb=im.getbbox(); im=im.crop(bb); w=int(np.clip(600*im.width/im.height,330,600)); return cv2.copyMakeBorder(np.asarray(im.resize((w,600),Image.LANCZOS)).astype('float32')/255,3,3,3,3,cv2.BORDER_CONSTANT)
TIC=.7225/8
def police(q,k=0):  # rafale tres rapide sur le coup (24/s) puis double-croche
    i=int(q/.042) if q<.30 else 7+int((q-.30)/TIC); return POL[(i*7+k*3)%len(POL)]
def pose(g,cx,cy,h,sx=1.,sy=1.,rot=0.):
    k=h/600; gh,gw=g.shape; c,s=np.cos(np.radians(rot)),np.sin(np.radians(rot)); a,b,d,e=k*sx*c,-k*sy*s,k*sx*s,k*sy*c
    M=np.float32([[a,b,cx-a*gw/2-b*gh/2],[d,e,cy-d*gw/2-e*gh/2]]); return cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_AREA if k*max(sx,sy)<.9 else cv2.INTER_LINEAR)
def let(ch,q,cx,cy,h,k=0,**o): return pose(gly(ch,police(q,k)),cx,cy,h,**o)
XS=[170,445,720,995,1270]
def mot(t,T,cy,h,xs=XS,chute=None):   # LOSER entier, une lettre par temps T[i]
    m=np.zeros((H,W),'float32'); e=.12 if chute else .3
    for i,ch in enumerate('LOSER'):
        q=t-T[i]
        if q<0: continue
        y,r=cy,0.
        if chute and t>chute[i]: p=t-chute[i]; y+=2600*p*p; r=(-1)**i*95*p
        if y<H+h: g=gly(ch,police(q,i)); w=g.shape[1]*h/600; m=np.maximum(m,pose(g,xs[i],y,h,sx=min(1,262/w)*(1+e*ex(q,16)),sy=1+e*ex(q,16),rot=r))
    return m
# --- paroles
@functools.lru_cache(None)
def txt(s,h,f='DelaGothicOne',w=0):
    F=fnt(f,400); b=F.getbbox(s); im=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4)); ImageDraw.Draw(im).text((2-b[0],2-b[1]),s,font=F,fill=255); k=h/(F.getbbox('H')[3]-F.getbbox('H')[1])
    return cv2.copyMakeBorder(np.asarray(im.resize((w or round(im.width*k),round(im.height*k)),Image.LANCZOS)).astype('float32')/255,2,2,2,2,cv2.BORDER_CONSTANT)
def pt(g,x,y,sx=1.,sy=1.,cx=.5,cy=1.):   # x,y : coin haut gauche ; echelle autour d'un point
    gh,gw=g.shape; M=np.float32([[sx,0,x+gw*cx*(1-sx)],[0,sy,y+gh*cy*(1-sy)]]); return cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_LINEAR)
def elast(q): return 1-np.exp(-9*q)*np.cos(22*q)
def dur(t,a,b): return cl((t-a)/.03)*cl((b-t)/.08)
def tranches(im,d,n=7,g=3):
    o=im.copy(); hs=H//n+1; r=np.random.default_rng(g)
    for i in range(n): o[i*hs:(i+1)*hs]=np.roll(im[i*hs:(i+1)*hs],int(d*r.uniform(-1,1)),axis=1)
    return o
def boite(b,im,x0,y0,x1,y1):
    x0,x1=int(np.clip(x0,0,W)),int(np.clip(x1,0,W)); y0,y1=int(np.clip(y0,0,H)),int(np.clip(y1,0,H))
    if x1>x0 and y1>y0: b[y0:y1,x0:x1]=im[y0:y1,x0:x1]
    return b
def mini(im,x0,y0,x1,y1,b):
    x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); w,h=x1-x0,y1-y0; k=max(w/W,h/H); r=cv2.resize(im,(round(W*k),round(H*k)),interpolation=cv2.INTER_AREA); ox=(r.shape[1]-w)//2; oy=(r.shape[0]-h)//2; b[y0:y1,x0:x1]=r[oy:oy+h,ox:ox+w]; return b
def punch(q,a=.05): return 1+a*ex(q,9)
# --- intro : un grattement de guitare = une lettre (attaques mesurees sur le son)
G1=[.243,1.357,1.552,1.721,1.915]; G2=[4.247,4.440,4.627,5.214,5.368]; G3=[6.813,7.148,7.355,7.522,7.708]; XI=[150,435,720,1005,1290]
def lettre(i,t,T=G1,h=540,cy=H/2,fige=None):   # chaque lettre a son entree, puis reste a sa place
    q=t-T[i]
    if q<0: return None
    g=gly('LOSER'[i],police(fige if fige is not None else q,i)); k=min(1,272/(g.shape[1]*h/600)); x=XI[i]; e=ex(q,17)
    for u in T[i+1:]:
        if t>=u: k*=1+.035*ex(t-u,14); h*=1+.035*ex(t-u,14)                                     # le mot entier tressaute a chaque grattement suivant
    if T is not G1 or i==0: return pose(g,x,cy,h,sx=k*(1+.9*e),sy=1+.9*e)                       # claque
    if i==1: return pose(g,x,cy-230*ex(q,30),h,sx=k,rot=-55*ex(q,30))                                        # tombe en tournant
    if i==2: m=pose(g,x,cy,h,sx=k); d=int(170*ex(q,30)); a,b=m[:H//2],m[H//2:]; o=np.zeros_like(m); o[:H//2,d:]=a[:,:W-d]; o[H//2:,:W-d]=b[:,d:]; return o   # deux moities qui se rejoignent
    if i==3:                                                                                    # trois barres tirees l'une apres l'autre
        m=pose(g,x,cy,h,sx=k); o=np.zeros_like(m)
        for n in range(3): y0,y1=int(H/2-h/2-20+n*(h+40)/3),int(H/2-h/2-20+(n+1)*(h+40)/3); u=cl((q+.03-n*.02)/.05); o[max(y0,0):y1,:int(x-170+340*u)]=m[max(y0,0):y1,:int(x-170+340*u)]
        return o
    return pose(g,x,cy,h,sx=k*max(.03,abs(np.cos(min(.35+q/.14,1)*np.pi*1.5+np.pi/2))) if q<.14 else k)   # se retourne
def intro(t):
    if t<G1[0]: return uni(NOIR)
    if t<4.247:
        inv=t>=3.139; o=uni(NOIR if inv else BORD); m=np.zeros((H,W),'float32')
        if not inv:
            for i,u in enumerate(G1):                                                           # la colonne de la lettre s'eclaire sur le coup
                q=t-u
                if 0<=q<.3: x0,x1=int(XI[i]-142),int(XI[i]+142); o[:,max(x0,0):x1]+=(SANG-BORD)*ex(q,15)
        for i in range(5):
            l=lettre(i,t,fige=(3.47-G1[i]) if t>3.47 else None)
            if l is not None: m=np.maximum(m,l)
        o=mix(o,SANG if inv else NOIR,m)
        return tranches(o,240*ex(t-3.139,17),9,4) if 0<=t-3.139<.17 else o
    if t<6.081:                                                                                 # 2e phrase : chaque lettre devient une fenetre sur la route
        v=plan('O',t-4.247); o=uni(BORD); n=np.zeros((H,W),'float32'); w=n.copy()
        for i,u in enumerate(G2):
            if t>=u: w=np.maximum(w,lettre(i,t,G2,600))
            else: n=np.maximum(n,pose(gly('LOSER'[i],POL[(3*i+1)%len(POL)]),XI[i],H/2,540,sx=min(1,272/(gly('LOSER'[i],POL[(3*i+1)%len(POL)]).shape[1]*.9))))
        o=mix(o,NOIR,n); return o*(1-w[...,None])+v*w[...,None]
    if t<6.40: return plan('E2',t-6.081+.4,punch(t-6.081,.05))                                    # accord : plein ecran
    return uni(NOIR)                                                                            # le son se tait, l'image aussi
def image(t):
    if t<6.813: return intro(t)
    if t<10.03:                                  # titre complet derriere le pilote
        q=t-6.80; D=250; T=G3
        f,c=(BORD,NOIR) if t<8.21 else (NOIR,SANG) if t<8.60 else (SANG,NOIR) if t<8.96 else (BORD,NOIR); b=mix(uni(f),c,mot(t,T,175,290))
        Mv=np.float32([[.86,0,W*.07],[0,.86,D]]); a=cv2.warpAffine(mat('T',q),Mv,(W,H)); v=cv2.warpAffine(plan('T',q),Mv,(W,H)) if t>=7.148 else uni(NOIR)
        o=b*(1-a[...,None])+v*a[...,None]
        for h0 in (8.21,8.60,8.96):
            if 0<=t-h0<.16: o=tranches(o,190*ex(t-h0,18),9,int(h0*100))
        if t>9.20:                               # volets qui se ferment dans le silence
            for j in range(6):
                u=ss((t-9.20-j*.045)/.20); x=j*W//6; w=int(u*(W//6)+.5); o[:,(x if j%2 else x+W//6-w):(x+w if j%2 else x+W//6)]=NOIR
            if t>9.70: u=ss((t-9.70)/.3); o[H//2-2:H//2+2,int(W/2*(1-u)):int(W/2*(1+u))+1]=SANG
        return o
    if t<10.76:                                  # le groupe entre : l'image s'ouvre depuis la ligne
        v=plan('PB',t-10.03,punch(t-(10.38 if t>10.38 else 10.03),.045)); u=1-ex(t-10.03,26); h=int(H/2*u)+2; return boite(uni(NOIR),v,0,H//2-h,W,H//2+h) if u<.995 else v
    if t<11.33:
        v=plan('PC',t-10.76,punch(t-(11.11 if t>11.11 else 10.76),.045))
        if t>11.15: u=1-ex(t-11.15,16); v=boite(v,plan('A',t-11.15),W/2-W*.5*u,0,W/2+W*.5*u,H)
        return v
    if t<14.40:
        q=t-11.15; v=plan('A',q); a=mat('A',q); return paroles_a(t,v,a)
    if t<18.34:
        q=t-14.40; v=plan('B',q,punch(q,.03) if q<.4 else 1); a=mat('B',q); o=paroles_b(t,v,a)
        for h0,f,c in ((18.01,BORD,NOIR),(18.21,SANG,NOIR)):
            if 0<=t-h0<.10: o=uni(f)*(1-a[...,None])+c*a[...,None]
        return o
    if t<19.79:                                  # quatre lames, une par note
        v=plan('D1',t-18.34,punch(t-18.34,.04)); w=None
        for j,h0 in zip((1,3,0,2),(18.69,19.07,19.27,19.45)):
            if t>=h0:
                if w is None: w=plan('D2',t-18.69)
                u=1-ex(t-h0,15); x=j*W//4; h=int(H*u); v=boite(v,w,x,0 if j%2 else H-h,x+W//4,h if j%2 else H)
        return v
    if t<20.52: return plan('D3',t-19.79,punch(t-19.79,.04))
    if t<22.0:
        v=plan('D4',t-20.52,punch(t-20.52,.04)) if t<21.5 else None
        if t>=20.88:
            w=plan('D5',t-20.88); k=.42+.10*(1-ex(t-20.88,10)); k=k if t<21.28 else k+(1-k)*(1-ex(t-21.28,16))
            if k>.985 or v is None: return w
            x0,y0=int(W*(1-k)/2),int(H*(1-k)/2); v=v*.55 if k<.9 else v; v[max(y0-5,0):H-y0+5,max(x0-5,0):W-x0+5]=SANG; v=mini(w,x0,y0,W-x0,H-y0,v)
        return v
    if t<22.71:
        q=t-22.0; v=plan('D6',q,punch(q,.04) if q<.4 and not .17<q<.31 else 1); a=mat('D6',q)
        return uni(BORD)*(1-a[...,None])+v*a[...,None] if .19<=q<.30 else v
    if t<23.44: return plan('D7',t-22.71,punch(t-22.71,.04))
    if t<24.20:
        v=plan('D8',t-23.44,punch(t-23.44,.04)); return tranches(v,260*ex(t-23.80,12),8,5) if 23.80<=t<24.1 else v
    if t<24.52: return plan('D9',t-24.20,punch(t-24.20,.04))
    o=None
    if t<26.25:                                  # grille : une case par coup, puis fondu
        o=plan('G',t-24.52)
        cw,chh=W//3,H//2; g=o.copy()
        for j,(h0,ch) in enumerate(zip((24.52,24.88,25.08,25.26,25.44,25.63),'LOSER*')):
            if t<h0: continue
            x,y=(j%3)*cw,(j//3)*chh; q=t-h0
            if ch=='*': mini(g,x,y,x+cw,y+chh,o)
            else:
                f,c=((BORD,NOIR),(NOIR,SANG))[j%2]; o[y:y+chh,x:x+cw]=f; m=let(ch,q,x+cw/2,y+chh/2,300,k=j,sx=1+.5*ex(q,16),sy=1+.5*ex(q,16)); m[:,:x]=0; m[:,x+cw:]=0; m[:y]=0; m[y+chh:]=0; o=mix(o,c,m)
    if t<25.75: return o
    q=t-25.75; v=fin(t,plan('F',q),mat('F',q))
    if o is not None: u=ss(q/.45); v=o*(1-u)+v*u
    return v*(1-ss((t-29.25)/.6))+NOIR*ss((t-29.25)/.6)
def paroles_a(t,v,a):
    o=v
    for s,t0,x,y,h,c,w in (("I",12.05,55,45,140,NOIR,110),("HAD",12.50,205,45,140,NOIR,400),("TO",12.88,920,45,140,NOIR,290),("TELL",13.15,55,215,200,SANG,550),("YA",13.52,920,215,200,SANG,430)):
        q=t-t0
        if q<0: continue
        g=txt(s,h,w=w); e=elast(q); m=pt(g,x,y,1+.35*ex(q,10),max(e,.02))
        if c is SANG:                            # traine d'echos
            for j in (3,2,1): r=q-j*.07; o=mix(o,SANG*(1-.0*j),.16*pt(g,x,y+j*34*min(1,max(r,0)*9),1,max(elast(max(r,0)),.02))*(r>0))
        o=mix(o,c,m*.96)
    return o*(1-a[...,None])+v*a[...,None]
def paroles_b(t,v,a):
    o=v
    f1=dur(t,14.40,15.06)
    if f1>0:
        q=t-14.45; 
        if q>0: o=mix(o,NOIR,pt(txt("IT'S",180,w=530),45,110,1,max(elast(q),.02))*f1)
        q=t-14.72
        if q>0: o=mix(o,SANG,pt(txt("NOW",190,('DelaGothicOne','GasoekOne','Chango','BowlbyOne')[int(q/.06)%4],w=440),945,95,1+.8*ex(q,14),1+.8*ex(q,14),.5,.5)*f1)
    f2=dur(t,15.10,16.95)
    if f2>0:
        q=t-15.10; o=mix(o,NOIR,pt(txt("OR",180,w=380),150,110,1,max(elast(q),.02))*f2)
        q=t-15.45
        if q>0:
            g=txt("NEVER",165,w=460); m=pt(g,940,120,1,1)*cl(q/.03); d=900*max(q-.75,0)**1.6+60*ex(q,14)      # le mot se dechire en tranches et s'en va
            n=9; hs=max(1,g.shape[0]//n+1); r=np.random.default_rng(2)
            for i in range(n): y=120+i*hs; k=int(d*(1 if i%2 else -.5)*(.6+.8*r.random())); s=np.roll(m[y:y+hs],k,1); s[:,:max(k,0)]=0; s[:,W+min(k,0):]=0; m[y:y+hs]=s
            o=mix(o,SANG,m*f2)
    return o*(1-a[...,None])+v*a[...,None]
def fin(t,v,a):
    o=v; q=t-25.87
    if q>0: o=mix(o,NOIR,pt(txt("I'M A",120,w=480),50,290,1,max(elast(q),.02))*cl((28.46-t)/.1))
    L=26.32
    if t>L: o=mix(o,SANG,mot(t,[L]*5 if t>L+.25 else [L,L+.05,L+.10,L+.15,L+.20],130,215,chute=[28.46,28.64,28.82,29.0,29.18]))
    q=t-27.75
    if q>0: o=mix(o,BLANC,pt(txt("BABE",130,w=430),940,270,1,max(elast(q),.02))*cl((28.9-t)/.1))
    return o*(1-a[...,None])+v*a[...,None]
if __name__=='__main__':
    if sys.argv[1]=='img':
        for s in sys.argv[2:]: cv2.imwrite(f'im/{float(s):06.2f}.png',(image(float(s))[...,::-1].clip(0,1)*65535).astype('uint16'))
        sys.exit()
    out,i0,i1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r','120','-i','-','-vf',f'scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_inp,format=yuv420p10le,pad={FW}:{FH}:0:{Y0-1}:black','-c:v','libx265','-tag:v','hvc1','-preset','fast','-crf','14','-x265-params','log-level=error:pools=1:frame-threads=1:keyint=120:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1','-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc',out],stdin=subprocess.PIPE)
    rng=np.random.default_rng(i0)
    for i in range(i0,i1): p.stdin.write((image(i/FPS).clip(0,1)*65535+.5).astype('uint16').tobytes())
    p.stdin.close(); sys.exit(p.wait())
