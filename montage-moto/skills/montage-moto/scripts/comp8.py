import os,sys,cv2,json,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
step=int(sys.argv[4]) if len(sys.argv)>4 else 1
NOIR=os.environ.get('TEXTE')=='noir'   # black letters on a light halo instead of white on a shadow
A0=4.0; FPS=120; W,H=1440,810; FW,FH=1440,2560; Y0=(FH-H)//2
L=json.load(open('s/lyrics2.json')); edges=json.load(open('w/edges2.json'))
def font(sz,wg):
    f=ImageFont.truetype('m/Cinzel.ttf',sz); f.set_variation_by_axes([wg]); return f
def fit(txt,maxw,maxs,wg):
    s=maxs
    while font(s,wg).getlength(txt)>maxw: s-=1
    return font(s,wg)
SH=[(0,'w/src.mp4','w/matte.mkv',1.0),(656,'w/s2.mp4','w/ms2.mkv',1.30),(1307,'w/s3.mp4','w/ms3.mkv',1.0),(1946,'w/s4.mp4','w/ms4.mkv',1.0),(2556,)]
INTRO=288                                # frames before 0: iPhone player, same take as shot 0
def shot(i): return max([0]+[k for k in range(4) if SH[k][0]<=i])
ui=None
def player(i,bg):                        # frosted glass panel rendered by reels/src/IphonePlayer.jsx
    global ui
    n=i+INTRO
    if ui is None: ui=cv2.VideoCapture('w/ui.mp4'); ui.set(cv2.CAP_PROP_POS_FRAMES,n)
    while int(ui.get(cv2.CAP_PROP_POS_FRAMES))<n: ui.grab()
    ok,f=ui.read(); assert ok,n
    f=f.astype('float32'); k,w,m=f[:H],f[H:2*H],f[2*H:3*H]/255
    al=np.clip(1-(w-k)/255,0,1); s=cv2.resize(bg,(W//4,H//4),interpolation=cv2.INTER_AREA)
    gl=cv2.resize(cv2.GaussianBlur(s,(0,0),6),(W,H))*.80
    sh=cv2.GaussianBlur(cv2.resize(m[...,:1],(W//4,H//4)),(0,0),6)[...,None]; sh=cv2.resize(sh,(W,H))[...,None]
    bg=bg*(1-.30*sh*(1-m)); bg=bg*(1-m)+gl*m
    return bg*(1-al)+k

ML,MR=44,1440-62
items=[]
for k,l in enumerate(L):
    end=min(r[1] for r in L[k+1]['L']+L[k+1]['R'])-.037 if k+1<len(L) else 99
    hl,hr=edges[k]
    for side in 'LR':
        rows=l[side]; x0,x1=(ML,hl+16) if side=='L' else (hr-16,MR)
        fs=[fit(t,x1-x0,150 if big else 74,700 if big else 600) for t,_,big in rows]
        hs=[f.getbbox('E')[3]-f.getbbox('E')[1] for f in fs]; gap=26 if len(rows)<3 else 33
        sc=1.0 if len(rows)<3 else .86; fs=[fit(t,x1-x0,int((150 if big else 74)*sc),700 if big else 600) for t,_,big in rows]; hs=[f.getbbox('E')[3]-f.getbbox('E')[1] for f in fs]
        y=(208 if len(rows)>2 else 200)-(sum(hs)+gap*(len(hs)-1))/2
        for (t,ts,big),f,h in zip(rows,fs,hs):
            w=f.getlength(t); x=x1-w if side=='L' else x0
            im=Image.new('L',(W,H),0); ImageDraw.Draw(im).text((x,y-f.getbbox('E')[1]),t,font=f,fill=255)
            m=np.asarray(im).astype('float32')/255
            sh=cv2.GaussianBlur(m,(0,0),10)*.55 if not NOIR else np.clip(cv2.GaussianBlur(m,(0,0),5)*.75+cv2.GaussianBlur(m,(0,0),20)*1.0,0,.88)
            items.append((ts,end,m,sh,(x+w/2,y+h/2),1 if side=='L' else -1,big)); y+=h+gap
strong=[9.47,14.89,21.56]; light=[4.70,5.71,7.40,11.56,12.60,13.02,14.27,16.14,16.97,18.22,19.27,19.68,20.22,24.11]
DROP=656
kicks=[11.56,12.60,13.02,14.27,16.14,16.97,18.22,19.27,19.68,24.11]
# per shot after the drop: saturation, shadow tint, highlight tint (BGR), whole picture alike
LOOK={1:(1.75,(9,2,-7),(-13,-4,15)),2:(1.75,(13,5,-9),(-3,-4,8)),3:(1.75,(15,6,-10),(-9,-5,15))}
def grade(g,i,t):
    y=(g@np.float32([.10,.62,.28]))[...,None]; v=y/255
    if i<DROP:
        s=v*v*(3-2*v); return np.repeat((v*.55+s*.45)*255*1.02,3,2)
    sat,sh,hi=LOOK[shot(i)]
    o=y+(g*np.float32([.96,1.0,1.0])-y)*sat
    o=o+np.float32(sh)*(1-v)**2*np.minimum(1,v*6)+np.float32(hi)*v**1.3
    fl=.75*np.exp(-((i-DROP)/FPS)/.13)
    return np.clip(o,0,255)*(1+fl+.09*env(t,kicks,.12))+fl*30
# --- word motion: one 'energetic' personality -----------------------------
# in: out of the helmet, ease-out-expo, small overshoot; out: back behind it, accelerating
def expo(q): return 1-2.0**(-10*q) if q<1 else 1.0
def back(q,s): q=q-1; return 1+(s+1)*q**3+s*q*q
def motion(t,ts,end,d,big):
    dur=.24 if big else .18; dist=84 if big else 46
    q=np.clip((t-ts+.035)/dur,0,1); a=np.clip((t-ts+.035)/.06,0,1)
    x=d*dist*(1-expo(q)); k=1+(.16 if big else .08)*(1-back(q,2.4 if big else 1.4))
    x-=d*min(6*max(0,t-ts),9)                                     # ambient: slow outward drift
    p=np.clip((t-(end-.10))/.10,0,1)                               # exit, shorter than the entrance
    x+=d*70*p**3; a*=1-p**2; k*=1-.05*p*p
    sa=a*np.clip((t-ts-.015)/.12,0,1)                              # shadow lands 50 ms after the word
    return x,k,a,sa
def env(t,ts,d): return sum(np.exp(-(t-s)/d) for s in ts if 0<=t-s<1)
def cam(t):
    i=int(round((t-A0)*FPS)); k=shot(i); p=(i-SH[k][0])/650
    z=(1.03+.05*p)*SH[k][3]+.055*env(t,strong,.16)+.022*env(t,light,.13)
    e=env(t,strong,.11); q=t*2*np.pi
    return z,9*e*np.sin(q*13),7*e*np.sin(q*17+1),.35*e*np.sin(q*11)
def warpM(z,dx,dy,rot,s):
    M=cv2.getRotationMatrix2D((W*.5,H*.12),rot,z); M[:,2]+=(dx,dy)
    return M@np.array([[s,0,0],[0,s,0],[0,0,1]]) 
# --- drop effect rendered by Remotion + Three.js + GSAP (reels/src/DropFx.jsx)
FXN=408; fx=None
def layers(i):
    global fx
    n=i-DROP
    if not 0<=n<FXN: return None
    if fx is None: fx=cv2.VideoCapture('w/fx.mp4'); fx.set(cv2.CAP_PROP_POS_FRAMES,n)
    while int(fx.get(cv2.CAP_PROP_POS_FRAMES))<n: fx.grab()
    ok,f=fx.read(); assert ok,n
    f=np.maximum(f.astype('float32')-3,0); out=[]
    for Z,sg,gn in ((f[:H],0,1.35),(f[H:2*H],1.2,1.35)):
        h=cv2.GaussianBlur(cv2.resize(Z,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2)
        out.append((cv2.GaussianBlur(Z,(0,0),sg) if sg else Z)*gn+1.1*cv2.resize(h,(W,H)))
    fade=min(1,(FXN-n)/60); return out[0]*fade,out[1]*fade,f[2*H:]*fade,float(np.exp(-n/FPS/.75))*fade
def over(p,Z):                       # sparks stay orange even on a bright sky
    a=np.clip(Z[...,2:3]/255,0,1); return p*(1-.55*a)+np.minimum(Z,255)*np.float32([.9,.95,1])*.9
def screen(p,l): return p+l*np.clip(1-p/250,0,1)
def bloom(g,k):
    h=cv2.resize(np.clip(g,0,255),(W//4,H//4),interpolation=cv2.INTER_AREA); y=h.mean(2,keepdims=True); h=h*np.clip((y-120)/110,0,1)
    h=cv2.GaussianBlur(h,(0,0),7)*.55+cv2.GaussianBlur(h,(0,0),26)*.45
    return screen(g,k*cv2.resize(h,(W,H))*np.float32([.70,.92,1.10]))
cur=-1; cur0=None
p=None
if out.endswith('.mp4'):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{FW}x{FH}','-r','120','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','2','-g','120','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype('float32'); vig=(1-.10*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2,0,1))[...,None]
# grade: same curve on the whole picture
u=np.arange(256)/255.; s_=u*u*(3-2*u); lut=(np.clip((lambda v:v*.85+v*v*(3-2*v)*.15)(np.clip(u*1.10,0,1)**.84),0,1)*255).astype('uint8')
for i in range(a,b):
    k=shot(i)
    if (k,i<0)!=cur0:
        cur0=(k,i<0); cur=k; c=cv2.VideoCapture('w/s0.mp4' if i<0 else SH[k][1]); mc=cv2.VideoCapture('w/ms0.mkv' if i<0 else SH[k][2])
        for q in (c,mc): q.set(cv2.CAP_PROP_POS_FRAMES,i+INTRO if i<0 else i-SH[k][0])
    ok,f=c.read(); ok2,m=mc.read()
    assert ok and ok2,i
    if (i-a)%step: continue
    t=A0+i/FPS; M=warpM(*cam(t),.75)
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    al=cv2.warpAffine(m[...,0],M,(W,H),flags=cv2.INTER_LINEAR).astype('float32')/255
    al=np.clip((al-.06)/.88,0,1)[...,None]
    g=cv2.LUT(g,lut).astype('float32'); g=grade(g,i,t)
    dip=1-.22*env(t,strong[1:],.07); g=g*vig*dip
    bg=g; B=None; X=layers(i)
    if X:
        A,B,Li,gk=X; g=bloom(g,.55*gk)
        wrap=cv2.GaussianBlur(1-al,(0,0),9)[...,None]*al           # light spills over the rider's edges
        bg=over(screen(g,Li*.95),A); g=screen(g,Li*.9*wrap)
    T=np.zeros((H,W),'float32'); Sh=T.copy(); z,dx,dy,_=cam(t)
    for ts,end,tm,sh,(cx,cy),d,big in items:
        if ts-.035<=t<end:
            _,k0,op,sop=motion(t,ts,end,d,big); beat=1+(z/SH[cur][3]-1)*(.55 if big else .30)
            xs=[motion(t-u,ts,end,d,big)[0] for u in (0,1/360,2/360)]
            if max(xs)-min(xs)<.6: xs=xs[:1]                      # motion blur only while it travels
            zz=k0*beat; lay=np.zeros((H,W),'float32')
            for xo in xs: lay+=cv2.warpAffine(tm,np.float32([[zz,0,cx-cx*zz+dx*.5+xo],[0,zz,cy-cy*zz+dy*.5]]),(W,H))/len(xs)
            T=np.maximum(T,lay*op); Sh=np.maximum(Sh,cv2.warpAffine(sh,np.float32([[zz,0,cx-cx*zz+dx*.5+xs[0]*.6],[0,zz,cy-cy*zz+dy*.5+3]]),(W,H))*sop)
    if NOIR: tx=bg+np.maximum(np.float32([232,240,246])-bg,0)*Sh[...,None]; tx=tx*(1-T[...,None])+np.float32([14,12,12])*T[...,None]
    else: tx=bg*(1-Sh[...,None]); tx=tx*(1-T[...,None])+np.float32([246,250,252])*T[...,None]
    if i<0: tx=player(i,tx)
    o=tx*(1-al)+g*al
    if B is not None: o=over(o,B)
    F=np.zeros((FH,FW,3),'uint8'); F[Y0:Y0+H]=np.clip(o,0,255).astype('uint8')
    if p: p.stdin.write(F.tobytes())
    else: cv2.imwrite(out%(i+INTRO),F[Y0:Y0+H])
if p: p.stdin.close(); p.wait()
