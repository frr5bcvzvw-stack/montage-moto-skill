# Phase 1 : python comp.py debut fin sortie.mp4   (ou dossier/%05d.png pour des images fixes)
import sys,os,json,cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
from montage import *   # copier montage_exemple.py en montage.py et le remplir
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; step=int(sys.argv[4]) if len(sys.argv)>4 else 1
W,H=1440,810; FW,FH=1440,2560; Y0=(FH-H)//2
CREAM=np.float32([214,247,255]); RED=np.float32([22,14,172])
F=lambda s:ImageFont.truetype('font/anton.ttf',s)
edges=json.load(open('w/edges.json'))
items=[]
def word(t,f,x,y,t0,end,red,d,rw):              # y = top of capitals
    bb=f.getbbox('H'); im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((x,y-bb[1]),t,font=f,fill=255)
    m=np.asarray(im).astype('float32')/255; idx=np.zeros(W,'float32'); px=x
    for k,c in enumerate(t):
        q=x+f.getlength(t[:k+1]); idx[int(max(0,px)):int(max(0,q))+1]=k; px=q
    idx[int(max(0,min(W-1,px))):]=len(t)-1
    sh=np.clip(cv2.GaussianBlur(m,(0,0),7)*.40+cv2.GaussianBlur(m,(0,0),26)*.55,0,.6)
    items.append((t0,end,m,sh,(x+f.getlength(t)/2,y+(bb[3]-bb[1])/2),red,idx,len(t)))
for k,g in enumerate(G):
    hl,hr=edges[k]; end=g['end']-M0
    for side,rows in (('L',g['L']),('R',g['Rr'])):
        if not rows: continue
        if g.get('B')==1: x0,x1,ytop,hmax=48,900,60,290
        elif g.get('B')==2: x0,x1,ytop,hmax=60,W-60,70,300
        else: x0,x1=(34,hl+30) if side=='L' else (hr-30,W-96); ytop,hmax=None,(330 if len(rows)==1 else 205)
        ch=lambda f:f.getbbox('H')[3]-f.getbbox('H')[1]; fs=[]
        for t,_,_ in rows:
            s=60
            while F(s+2).getlength(t)<=x1-x0 and ch(F(s+2))<=hmax: s+=2
            fs.append(F(s))
        gap=24; tot=sum(map(ch,fs))+gap*(len(fs)-1); y=ytop if ytop else max(48,232-tot/2)
        for (t,ts,red),f in zip(rows,fs):
            w=f.getlength(t); row=rows.index((t,ts,red)); x=max(20,(x1-w-45*row) if side=='L' else x0+45*row) if not g.get('B') else x0+(0 if g['B']==1 else (x1-x0-w)/2)
            word(t,f,x,y,ts-M0,end,red,1 if side=='L' else -1,0); y+=ch(f)+gap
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
def grade(g,i,t):
    s=SH[shot(i)]; g=LUT[s][g]; 
    if i<DROP:
        y=255*np.clip((g@np.float32([.02,.40,.58]))[...,None]*1.12/255,0,1)**.80                    # red-filter black and white: deeper sky
        return np.repeat(y,3,2)*np.float32([1.0,.985,.965])*(1+.07*env(t,kicks,.10))
    g=255*(g/255)**.90; y=(g@np.float32([.10,.62,.28]))[...,None]; v=y/255
    # shaded cloth and helmet pick up the sky's blue: hold that back, leave sky and trees rich
    cool=np.clip((g[...,:1]-g[...,2:3])/40,0,1)*np.clip((165-y)/60,0,1)
    o=y+(g-y)*(1.40-1.0*cool)
    o=o+np.float32([5,2,-4])*(1-v)**2*np.minimum(1,v*6)+np.float32([-6,2,5])*v**1.2
    fl=.75*np.exp(-((i-DROP)/FPS)/.13)
    return np.clip(o,0,255)*(1+fl+.07*env(t,kicks,.10))+fl*30
INTRO=288; ui=None
def player(i,bg):
    global ui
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
yy,xx=np.mgrid[0:H,0:W].astype('float32'); vig=(1-.22*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2,0,1))[...,None]
p=None
if out.endswith('.mp4'):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{FW}x{FH}','-r','120','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','2','-g','120','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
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
    t=i/FPS; M=warpM(*cam(t,i),.75); z,dx,dy,_=cam(t,i)
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); al=cv2.warpAffine(m[...,0],M,(W,H)).astype('float32')/255
    al=np.clip((al-.06)/.88,0,1)[...,None]; g=grade(g,i,t)*vig; bg=g; X=layers(i)
    if X:
        A,Li=X; wrap=cv2.GaussianBlur(1-al,(0,0),9)[...,None]*al; bg=over(screen(g,Li*.42),A); g=screen(g,Li*.42*wrap)
    tx=bg
    for ts,end,tm,sh,(cx,cy),red,idx,n in items:
        if not ts-.03<=t<end: continue
        q=t-ts+.03; let=np.clip((q-idx*min(.035,.16/n))/.07,0,1); ex=np.clip((end-t)/.06,0,1)
        zz=(1+.10*2**(-q/.045))*(1+(z/Z0[SH[k]]-1)*.55); A2=np.float32([[zz,0,cx-cx*zz+dx*.5],[0,zz,cy-cy*zz+dy*.5]])
        T=cv2.warpAffine(tm*let[None],A2,(W,H))[...,None]*ex; S=cv2.warpAffine(sh*let[None],A2,(W,H))[...,None]*ex
        tx=tx*(1-S); tx=tx*(1-T)+(RED if red else CREAM)*T
    if i<INTRO: tx=player(i,tx)
    o=tx*(1-al)+g*al
    F_=np.zeros((FH,FW,3),'uint8'); F_[Y0:Y0+H]=np.clip(o,0,255).astype('uint8')
    if p: p.stdin.write(F_.tobytes())
    else: cv2.imwrite(out%i,F_[Y0:Y0+H])
if p: p.stdin.close(); p.wait()
