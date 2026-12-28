# Phase 1 : python comp.py debut fin sortie.mp4   (ou dossier/%05d.png pour des images fixes)
import sys,os,json,cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
from montage import *   # copier montage_exemple.py en montage.py et le remplir
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; step=int(sys.argv[4]) if len(sys.argv)>4 else 1
W,H=1440,810; FW,FH=1440,2560; Y0=(FH-H)//2
COL=[np.float32([252,252,252]),np.float32([24,10,176]),np.float32([10,8,8])]
FT=POLICES      # montage.py : police de base + police des mots forts, nouvelles a chaque projet
from functools import lru_cache
@lru_cache(None)
def F(s,n='base'): return ImageFont.truetype(FT[n],s)
edges=np.load('w/edges.npy')
items=[]
class Word:
    def __init__(o,t,f,x,y,t0,end,col,fx,goth,vs=1.):      # y = haut des capitales
        o.t0,o.end,o.col,o.fx,o.n=t0,end,col,fx,len(t); bb=f.getbbox('H'); o.h=bb[3]-bb[1]; o.x,o.y,o.w=x,y,f.getlength(t); o.cx,o.cy=x+o.w/2,y+o.h/2; o.L=[]
        pad=int(o.h*.45)+6
        for k,c in enumerate(t):
            a=f.getlength(t[:k+1])-f.getlength(c); wd=int(f.getlength(c))+2*pad; im=Image.new('L',(wd,int(o.h*1.9)+2*pad),0)
            ImageDraw.Draw(im).text((pad,pad+o.h*.45-bb[1]),c,font=f,fill=255)
            A_i=np.asarray(im).astype('float32')/255; A_i=cv2.resize(A_i,None,fx=1,fy=vs,interpolation=cv2.INTER_CUBIC).clip(0,1) if vs>1.01 else A_i
            o.L.append((A_i,x+a-pad,y-(pad+o.h*.45)*vs,x+a+f.getlength(c)/2,c))
        o.h=o.h*vs; o.cy=y+o.h/2
eo=lambda p:1-(1-np.clip(p,0,1))**3
def back(p,s=1.7): p=np.clip(p,0,1)-1; return p*p*((s+1)*p+s)+1
def rnd(*a): return np.random.default_rng(abs(hash(a))%2**32)
def letter(o,k,q,t):            # -> dx,dy,sx,sy,rot(deg),alpha pour la lettre k ; q = temps depuis le mot
    fx,n,h=o.fx,o.n,o.h; st=min(.035,.16/n); a=np.clip((q-k*st)/.07,0,1); c=k-(n-1)/2; off=o.L[k][3]-o.cx
    if fx=='doux': p=eo((q-k*.03)/.28); return 0,14*(1-p),1,1,0,p
    if fx=='etire': p=eo(q/max(.35,o.end-o.t0)); return off*.16*(p-.6),0,1,1,0,a
    if fx=='resserre': p=eo(q/.5); return off*.55*(1-p),0,1,1,0,np.clip(q/.25,0,1)
    if fx=='tombe':
        z=np.clip((q-.24-k*.03)/.36,0,1); r=rnd(o.t0,k).uniform(-1,1); return 0,h*.16*z*z*(1+.5*r),1,1,9*r*eo(z*1.2),a
    if fx=='tape': return 0,0,1,1,0,float(q>=k*.055)
    if fx=='monte': p=eo((q-k*.018)/.22); return 0,h*.75*(1-p),1,1,0,p
    if fx=='joint': p=back(q/.24,1.2); return (-1 if k<n/2 else 1)*h*1.0*(1-p),0,1,1,0,np.clip(q/.08,0,1)
    if fx=='choc':
        p=np.clip(q/.10,0,1); z=1+1.1*(1-p)**2; e=np.exp(-max(0,q-.10)/.09)*(q>.10); return off*(z-1)+7*e*np.sin(q*95),5*e*np.sin(q*120+1),z,z,0,np.clip(q/.06,0,1)
    if fx=='tampon':
        p=np.clip(q/.11,0,1); z=1+1.4*(1-p)**2; r=-7+13*(1-p); ca,sa=np.cos(np.radians(r)),np.sin(np.radians(r)); return off*z*ca-off,off*z*sa,z,z,-r,np.clip(q/.07,0,1)
    if fx=='coeur':
        z=1+sum(.13*np.exp(-((q-b_)/.055)**2) for b_ in (.22,.38,.72,.88)); return off*(z-1),0,z,z,0,a
    if fx=='vitesse': p=eo((q-k*.02)/.20); return 620*(1-p),0,1,1,0,np.clip(q/.05,0,1)
    if fx=='flou': p=eo(q/.35); z=1+.18*(1-p); return off*(z-1),0,z,z,0,np.clip(q/.2,0,1)
    if fx=='glitch':
        r=rnd(int(t*24),k); g=(q<.16)or(.26<q<.33); return (r.uniform(-16,16) if g else 0),(r.uniform(-9,9) if g else 0),1,1,0,(float(r.random()>.2) if g else 1)
    if fx=='tremble': r=rnd(int(t*40),k); e=1-.55*np.clip(q/.7,0,1); return r.uniform(-3.4,3.4)*e,r.uniform(-3.4,3.4)*e,1,1,r.uniform(-2.2,2.2)*e,a
    if fx=='arrache':
        z=np.clip((q-.86-k*.028)/.24,0,1); return 60*z*z,-h*1.3*z**1.6,1,1,-38*z,a*(1-z**2)
    if fx=='neon': r=rnd(int(t*30)); on=1 if q>.42 or (.05<q<.10) or (.17<q<.27) else .10; return 0,0,1,1,0,on
    if fx=='pique': p=np.clip((q-k*.035)/.09,0,1); return 0,-h*1.5*(1-p)**2+h*.07*np.exp(-max(0,q-k*.035-.09)/.05)*(p>=1),1,1+.35*(1-p),0,float(p>0)
    if fx=='vague': p=back((q-k*.03)/.20); return 0,h*.55*(1-p)-h*.09*np.sin(max(0,q-.25)*9-k*.75)*np.clip((q-.2)*4,0,1)*np.exp(-max(0,q-.25)/.6),1,1,0,np.clip((q-k*.03)/.06,0,1)
    if fx=='pop': p=back((q-k*.045)/.17,2.6); p=max(p,.01); return 0,0,p,p,0,float(q>k*.045)
    if fx=='tourne': p=eo((q-k*.045)/.26); z=max(.02,abs(np.cos((1-p)*np.pi/2*1.98))) if p<1 else 1; return 0,0,z,1,0,float(q>k*.045)
    if fx=='essaie':
        if q<.16: p=.45*np.sin(np.pi*q/.16)
        elif q<.36: p=.70*np.sin(np.pi*(q-.16)/.20)
        else: p=back((q-.36-k*.012)/.22,1.6)
        return 0,h*1.02*(1-p),1,1,0,1
    z=1+.10*2**(-max(q,0)/.045); return off*(z-1),0,z,z,0,a    # base : lettres de gauche a droite
yg,xg=np.mgrid[0:H,0:W].astype('float32')
def render(o,q,t,A2):            # masque du mot (H,W) et couleur
    T=np.zeros((H,W),'float32')
    for k,(im,lx,ly,lcx,ch_) in enumerate(o.L):
        if ch_==' ': continue
        dx,dy,sx,sy,r,a=letter(o,k,q,t)
        if a<=0: continue
        cx,cy=lcx,o.cy; ca,sa=np.cos(np.radians(-r)),np.sin(np.radians(-r))
        m=np.float32([[ca*sx,-sa*sy,cx+dx+ca*sx*(lx-cx)-sa*sy*(ly-cy)],[sa*sx,ca*sy,cy+dy+sa*sx*(lx-cx)+ca*sy*(ly-cy)],[0,0,1]]); m=(A2@m)[:2]
        x0,y0=(m[:,:2]@np.float32([[0,im.shape[1],0,im.shape[1]],[0,0,im.shape[0],im.shape[0]]])+m[:,2:]).min(1); x1,y1=(m[:,:2]@np.float32([[0,im.shape[1],0,im.shape[1]],[0,0,im.shape[0],im.shape[0]]])+m[:,2:]).max(1)
        x0,y0,x1,y1=max(0,int(x0)),max(0,int(y0)),min(W,int(x1)+2),min(H,int(y1)+2)
        if x1<=x0 or y1<=y0: continue
        m=m.copy(); m[:,2]-=(x0,y0); T[y0:y1,x0:x1]=np.maximum(T[y0:y1,x0:x1],cv2.warpAffine(im,m,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR if sx>.6 else cv2.INTER_AREA)*a)
    C=COL[o.col]; fx=o.fx; px,py=(A2@np.float32([o.cx,o.cy,1]))[:2]; hw,hh=o.w/2,o.h/2
    if fx in('monte','essaie'): T*=(yg<py+hh*(1.55 if fx=='monte' else 1.35))
    if fx=='echo':
        for e in (3,2,1):
            z=np.clip((q-.10*e)/.08,0,1)*np.clip(1-(q-.10*e)/.55,0,1); T=np.maximum(T,z*(.55-.13*e)*np.roll(T,(int(e*o.h*.30),int(e*10)),(0,1))) if z>0 else T
    if fx=='vitesse':
        v=int(150*(1-eo(q/.24)))|1
        if v>2: T=cv2.blur(T,(v,1))*(1+v/160)
    if fx=='flou':
        v=16*(1-eo(q/.35)); T=cv2.GaussianBlur(T,(0,0),v) if v>.6 else T
    if fx=='fend':                                          # entaille en biais : les deux moities glissent
        d=(yg-py)+(xg-px)*.20; z=eo((q-.24)/.12); s=o.h*.055*z; up=np.roll(T,(int(-s*.3),int(-s)),(0,1))*(d<-2.2*z); dn=np.roll(T,(int(s*.3),int(s)),(0,1))*(d>=2.2*z); T=np.maximum(up,dn)
        fl=np.clip((q-.20)/.07,0,1); ln=np.clip(1.6-abs(d)/1.5,0,1)*(xg<px-hw-40+(2*hw+80)*fl)*(xg>px-hw-40)*np.exp(-max(0,q-.30)/.16)*(q>.20)
        C=C*(1-ln[...,None])+255*ln[...,None]; T=np.maximum(T,ln)
    if fx=='infecte':                                       # le rouge envahit les lettres blanches
        n1=np.sin(xg*.045+yg*.021)+np.sin(xg*.019-yg*.052+1.3)+.6*np.sin(xg*.11+yg*.09); f=np.clip(((px-hw+(2*hw+160)*np.clip((q-.12)/.55,0,1))-xg+n1*22)/14,0,1)[...,None]; C=COL[0]*(1-f)+C*f
    if fx=='barre':
        z=eo((q-.30)/.14)*(q>.30); ln=(abs(yg-py-(xg-px)*-.03-o.h*.12)<o.h*.045)*(xg>px-hw-18)*(xg<px-hw-18+(2*hw+36)*z); C=C*(1-ln[...,None])+252*ln[...,None]; T=np.maximum(T,ln.astype('float32'))
    return np.clip(T,0,1),C
def place(rows,side,hl,hr,box):     # tailles et positions : chaque ligne s'arrete au bord du pilote a sa hauteur
    ch=lambda f:f.getbbox('H')[3]-f.getbbox('H')[1]; cap=box[3] if box else {1:290,2:190}.get(len(rows),135); gap=32; mix=len(rows)>1 and any(r[3]=='fort' for r in rows); caps=[(cap*1.35 if r[3]=='fort' else cap*.62) if mix else cap*(1.2 if r[3]=='fort' else 1) for r in rows]; hs=list(caps); dn=[.24 if r[3]=='fort' and 'J' in r[0] else .17 if any(c in r[0] for c in 'çgpqyj,') else 0 for r in rows]
    for it in range(6):
        y=box[2] if box else max(56,(232 if len(rows)>1 else 185)-(sum(hs)+gap*(len(rows)-1))/2); res=[]
        for j,(t,ts,col,fn,fx) in enumerate(rows):
            y0,y1=int(max(0,y-10)),int(min(H-1,y+hs[j]*1.12))
            if box: x0,x1=box[0],box[1]
            elif side=='L': x0,x1=40,min(hl[y0:y1].min()+(-4 if fn=='fort' else 8),W-60)
            else: x0,x1=max(hr[y0:y1].max()+(16 if fn=='fort' else -8),60),W-56
            s=36; lim=caps[j]
            while F(s+2,fn).getlength(t)<=x1-x0 and ch(F(s+2,fn))<=lim: s+=2
            f=F(s,fn); w=f.getlength(t); vs=float(np.clip(lim/ch(f),1,1.38)) if fn=='fort' else 1.; res.append((t,f,x0 if (box or side=='R') else max(24,x1-w),y,ts,col,fx,fn,vs)); hs[j]=ch(f)*vs; y+=hs[j]*(1+dn[j])+gap
    return res
for k,g in enumerate(G):
    hl,hr=edges[k]
    for side,rows in (('L',g['L']),('R',g['Rr'])):
        if rows:
            for t,f,x,y,ts,col,fx,fn,vs in place(rows,side,hl,hr,g.get('box')): items.append(Word(t,f,x,y,ts-M0,g['end']-M0,col,fx,fn=='fort',vs))
if __name__=='__main__' and os.environ.get('LISTE'): [print(f'{o.t0:6.2f} h{o.h:4d} x{o.x:5.0f}-{o.x+o.w:5.0f} y{o.y:4.0f} {"".join(l[4] for l in o.L)}') for o in items]
strong=[DROP/FPS]+[c/FPS for c in CUT[1:-1] if c>DROP]; light=[v-M0 for v in LIGHT]
kicks=light
def env(t,ts,d): return sum(np.exp(-(t-s)/d) for s in ts if 0<=t-s<1)
def cam(t,i):
    k=shot(i); s=SH[k]; p=(i-CUT[k])/600; z=Z0[s]+.045*p+.06*env(t,strong,.16)+.018*env(t,light,.12); e=env(t,strong[:1],.13); q=t*2*np.pi
    return z,10*e*np.sin(q*13),8*e*np.sin(q*17+1),.35*e*np.sin(q*11)
def warpM(z,dx,dy,rot,s):
    M=cv2.getRotationMatrix2D((W*.5,H*.02),rot,z); M[:,2]+=(dx,dy); return M@np.array([[s,0,0],[0,s,0],[0,0,1]])
# one curve for the whole picture: highlights pulled down, deep blacks, helmet kept readable
u=np.arange(256)/255.
def curve(v,s): x=v*EXPO[s]; x=x*(1-.16*x); return np.clip(x*.62+x*x*(3-2*x)*.38,0,1)
LUT={s:(curve(u,s)*255).astype('float32') for s in SH}
yy,xx=np.mgrid[0:H,0:W].astype('float32'); vig=(1-.22*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2,0,1))[...,None]
def grade(g,i,t,al=None):
    s=SH[shot(i)]; g=LUT[s][g]; 
    if i<DROP:
        y=255*np.clip((g@np.float32([.02,.40,.58]))[...,None]*1.12/255,0,1)**.80                    # red-filter black and white: deeper sky
        return np.repeat(y,3,2)*np.float32([1.0,.985,.965])*(1+.07*env(t,kicks,.10))
    if s in MOTO: g=g*np.float32([.92,.985,1.04])        # vue sur la moto : retirer la dominante bleue
    g=255*(g/255)**.90; y=(g@np.float32([.10,.62,.28]))[...,None]; v=y/255
    # shaded cloth and helmet pick up the sky's blue: hold that back, leave sky and trees rich
    cool=np.clip((g[...,:1]-g[...,2:3])/40,0,1)*np.clip((165-y)/60,0,1)
    o=y+(g-y)*(1.40-1.0*cool)
    o=o+np.float32([5,2,-4])*(1-v)**2*np.minimum(1,v*6)+np.float32([-6,2,5])*v**1.2
    if al is not None:
        lum=o.mean(2,keepdims=True); sky=np.clip((lum-95)/60,0,1)*np.clip((40-(o.max(2,keepdims=True)-o.min(2,keepdims=True)))/22,0,1)*(1-al)*np.clip((560-yy[...,None])/160,0,1)
        dep=(yy/560)[...,None].clip(0,1); teinte=np.float32([1.13,.97,.74])*(1-dep)+np.float32([1.16,1.08,.98])*dep; o=o*(1-sky)+o*teinte*(.96+.20*dep)*sky
        gr=o.mean(2,keepdims=True); o=o+(gr-o)*.5*al*np.clip((o[...,:1]-o[...,2:3])/12,0,1)
        ch_=o-o.mean(2,keepdims=True); veg=np.clip((o[...,2:3]-o[...,:1]-4)/22,0,1)*(1-al); o=o+veg*(ch_*.55+np.float32([-7,1,13]))
    fl=.75*np.exp(-((i-DROP)/FPS)/.13)
    return np.clip(o,0,255)*(1+fl+.07*env(t,kicks,.10))+fl*30
INTRO=DEB+288; ui=None      # DEB (montage.py) : images retirees au debut
def player(i,bg):
    global ui; i-=DEB
    if ui is None: ui=cv2.VideoCapture('w/ui.mp4'); ui.set(1,i)
    while int(ui.get(1))<i: ui.grab()
    ok,f=ui.read(); assert ok,i
    f=f.astype('float32'); k,w,m=f[:H],f[H:2*H],f[2*H:]/255; al=np.clip(1-(w-k)/255,0,1)
    gl=cv2.resize(cv2.GaussianBlur(cv2.resize(bg,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),6),(W,H))*.80
    sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m[...,:1],(W//4,H//4)),(0,0),6),(W,H))[...,None]
    bg=bg*(1-.30*sh*(1-m)); bg=bg*(1-m)+gl*m; return bg*(1-al)+k
FXN=408; fx=None
def layers(i):
    global fx
    n=i-DROP
    if not 0<=n<FXN or not os.path.exists('w/fx.mp4'): return None
    if fx is None: fx=cv2.VideoCapture('w/fx.mp4'); fx.set(1,n)
    while int(fx.get(1))<n: fx.grab()
    ok,f=fx.read(); assert ok,n
    f=np.maximum(f.astype('float32')-3,0); A=f[:H]; h=cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H))
    fade=min(1,(FXN-n)/60); return (A*1.35+1.1*h)*fade,f[2*H:]*fade
screen=lambda p,l:p+l*np.clip(1-p/250,0,1)
def over(p,Z): q=np.clip(Z[...,2:3]/255,0,1); return p*(1-.55*q)+np.minimum(Z,255)*np.float32([.9,.95,1])*.9
p=None
if out.endswith('.mp4'):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{FW}x{FH}','-r','120','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','2','-g','120','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
# plaques : detections de det.py (1 image sur 4), reliees et floutees dans l'image source
PL={}
def plates(sh,j,f,m):
    if sh not in PL:
        p=f'tr/pl_{sh}.json'; 
        while not os.path.exists(p): import time; time.sleep(3)   # jamais de rendu sans les plaques reperees
        PL[sh]={int(k):v for k,v in json.load(open(p)).items()} if os.path.exists(p) else {}
    D=PL[sh]; a=j//4*4; z=a+4; A=[d for d in D.get(a,[]) if d[4]>.18]; B=[d for d in D.get(z,[]) if d[4]>.18]; out=[]; w=(j-a)/4; used=set()
    for d in A:
        n=[(abs(e[0]-d[0])+abs(e[1]-d[1]),q) for q,e in enumerate(B) if abs(e[0]-d[0])<130 and abs(e[1]-d[1])<110 and .5<e[2]/d[2]<2]
        if n: q=min(n)[1]; used.add(q); out.append([d[r]*(1-w)+B[q][r]*w for r in range(4)])
        else: out.append(d[:4])
    out+=[e[:4] for q,e in enumerate(B) if q not in used]
    for x,y,bw,bh in out:
        bw,bh=max(bw,16)*1.30,max(bh,8)*1.45; x0,x1,y0,y1=int(max(0,x-bw)),int(min(1920,x+bw)),int(max(0,y-bh*1.3)),int(min(1080,y+bh*1.3))
        if x1-x0<6 or y1-y0<6 or bw>420 or bw<bh*1.05: continue
        r=m.shape[1]/1920; mm=m[int(y0*r):int(y1*r)+1,int(x0*r):int(x1*r)+1,0]
        if mm.size and mm.mean()>150 and sh not in PLAQUE_SURE: continue              # sur le pilote : fausse alerte
        c=f[y0:y1,x0:x1].astype('float32'); gy,gx=np.mgrid[y0:y1,x0:x1]; k=(np.clip((bw/2-abs(gx-x))/4+1,0,1)*np.clip((bh/2-abs(gy-y))/3+1,0,1))[...,None].astype('float32')
        if sh in PLAQUE_SURE and mm.size: k=k*(1-np.clip((cv2.resize(mm,(x1-x0,y1-y0)).astype('float32')/255-.5)/.4,0,1))[...,None]    # place verifiee a la main : flou derriere la manche
        sg=max(4,bh*.34); f=f.copy(); f[y0:y1,x0:x1]=np.clip(c*(1-k)+cv2.GaussianBlur(c,(0,0),sg,borderType=cv2.BORDER_REPLICATE)*k,0,255).astype('uint8')
    return f
cur=None
def src(i): k=shot(i); return SRC[SH[k]](i-CUT[k]) if SH[k] in SRC else i-CUT[k]
for i in range(a,b):
    if step>1 and (i-a)%step and cur is not None:
        if shot(i)==cur: continue
    k=shot(i)
    if k!=cur: cur=k; c=cv2.VideoCapture(f'w/{SH[k]}.mp4'); mc=cv2.VideoCapture(f'w/m{SH[k]}.mkv'); j0=src(i); [q.set(1,j0) for q in (c,mc)]; pos=j0-1
    j=src(i)
    while pos<j-1: c.grab(); mc.grab(); pos+=1
    if pos<j: ok,f=c.read(); ok2,m=mc.read(); pos+=1; assert ok and ok2,(i,j,ok,ok2)
    f0=plates(SH[k],j,f,m)
    t=i/FPS; M=warpM(*cam(t,i),.75); z,dx,dy,_=cam(t,i)
    g=cv2.warpAffine(f0,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); al=cv2.warpAffine(m[...,0],warpM(*cam(t,i),W/m.shape[1]),(W,H)).astype('float32')/255
    al=np.clip((al-.06)/.88,0,1)[...,None]; g=grade(g,i,t,al)*vig; bg=g; X=layers(i)
    if X:
        A,Li=X; wrap=cv2.GaussianBlur(1-al,(0,0),9)[...,None]*al; bg=over(screen(g,Li*.42),A); g=screen(g,Li*.42*wrap)
    tx=bg
    for o in items:
        if not o.t0-.03<=t<o.end: continue
        q=t-o.t0+.03; ex=float(np.clip((o.end-t)/.06,0,1)); zz=1+(z/Z0[SH[k]]-1)*.55; A2=np.float32([[zz,0,o.cx-o.cx*zz+dx*.5],[0,zz,o.cy-o.cy*zz+dy*.5],[0,0,1]])
        T,C=render(o,q,t,A2); T=T[...,None]*ex; q4=cv2.resize(T,(W//4,H//4),interpolation=cv2.INTER_AREA)
        S=cv2.resize(np.clip(cv2.GaussianBlur(q4,(0,0),1.8)*.40+cv2.GaussianBlur(q4,(0,0),6.5)*.55,0,.6),(W,H))[...,None]*(.75 if o.col==2 else 1)
        tx=tx*(1-S)+(255*S if o.col==2 else 0); tx=tx*(1-T)+C*T
    o=tx*(1-al)+g*al
    if i<INTRO: o=player(i,o)
    o*=np.clip((CUT[-1]-i)/50,0,1)
    F_=np.zeros((FH,FW,3),'uint8'); F_[Y0:Y0+H]=np.clip(o,0,255).astype('uint8')
    if p: p.stdin.write(F_.tobytes())
    else: cv2.imwrite(out%i,F_[Y0:Y0+H])
if p: p.stdin.close(); p.wait()
