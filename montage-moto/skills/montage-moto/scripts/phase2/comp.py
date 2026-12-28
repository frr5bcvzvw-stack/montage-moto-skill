import sys,os,json,subprocess;sys.path.insert(0,'.')
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter1d
from edl import *;from words import G,M0;from bike import POLY1,PH1,PH2
cv2.setNumThreads(1)
a,b_,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3];only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
W,H=1440,810;FW,FH=1440,2560;Y0=(FH-H)//2
CREAM=np.float32([214,247,255]);RED=np.float32([38,26,212])
yy,xx=np.mgrid[0:H,0:W].astype('float32')
ss=lambda x,a,b:(lambda p:p*p*(3-2*p))(np.clip((x-a)/(b-a),0,1))
NAMES=[s[0] for s in S];TANK={'tk1','tk2','tk3','end'};INTRO={'g1','g2'}
class Track:
  def __init__(s,k):
    s.n=NAMES[k];s.ok=os.path.exists(f'tr/b{k}.npz')
    if s.ok:
      z=np.load(f'tr/b{k}.npz');s.J=z['J'];q=z['R'].copy();g=~np.isnan(q[:,0])
      for c in range(6): q[:,c]=np.interp(s.J,s.J[g],q[g,c])
      # drop lone outliers, then smooth very lightly
      from scipy.ndimage import median_filter
      ref=np.float32([1100,700,1]);y=np.stack([q[:,:3]@ref,q[:,3:]@ref],1);m=median_filter(y,(9,1));bad=np.abs(y-m).max(1)>25
      if bad.any() and not bad.all():
        for c in range(6): q[:,c]=np.interp(s.J,s.J[~bad],q[~bad,c])
      s.A=gaussian_filter1d(q,1.0,axis=0).reshape(-1,2,3)
    s.h=np.load(f'tr/h{k}.npz')['Q'] if os.path.exists(f'tr/h{k}.npz') else None
    s.P={}
    f=f'tr/p{k}.json'
    if os.path.exists(f): s.P={int(i):v for i,v in json.load(open(f)).items()}
    s.ks=sorted(s.P)
  def aff(s,j): return s.A[int(np.clip(j-s.J[0],0,len(s.J)-1))]
  def plates(s,j):
    # detections of the neighbouring sampled frames, linked and interpolated
    def good(d): return d[2]/d[3]>1.25 and 12<d[2]<330 and d[3]<130 and d[1]<700
    if not s.ks: return []
    k0=max([k for k in s.ks if k<=j],default=s.ks[0]);k1=min([k for k in s.ks if k>=j],default=s.ks[-1]);o=[]
    near=lambda p,L:min((q for q in L if abs(q[0]-p[0])<2.0*p[2]+25 and abs(q[1]-p[1])<1.5*p[2]+20 and .5<q[2]/p[2]<2),key=lambda q:abs(q[0]-p[0])+abs(q[1]-p[1]),default=None)
    A=[d for d in s.P[k0] if good(d)];Bq=[d for d in s.P[k1] if good(d)];w=0 if k1==k0 else (j-k0)/(k1-k0)
    for p in A:
      q=near(p,Bq)
      if q: o.append([p[i]*(1-w)+q[i]*w for i in range(4)])
      else:
        # lost in the next sample: follow its past motion
        pp=near(p,[d for d in s.P.get(k0-3,[]) if good(d)]);v=[(p[i]-pp[i])/3 if pp else 0 for i in range(4)];o.append([p[i]+v[i]*(j-k0) for i in range(4)])
    for q in Bq:
      if near(q,A) is None:
        nn=near(q,[d for d in s.P.get(k1+3,[]) if good(d)]);v=[(nn[i]-q[i])/3 if nn else 0 for i in range(4)];o.append([q[i]-v[i]*(k1-j) for i in range(4)])
    # bridge a gap of one or two missed samples
    for g in (1,2):
      for p in [d for d in s.P.get(k0-3*g,[]) if good(d)]:
        q=near(p,[d for d in s.P.get(k0+3,[]) if good(d)])
        if q and near(p,A) is None:
          w2=(j-(k0-3*g))/(3+3*g);o.append([p[i]*(1-w2)+q[i]*w2 for i in range(4)])
    return o
_c=PH1.mean(0);PX=_c+(PH1-_c)*np.float32([1.10,1.045])
def hide(f,m,sig,dim=1):
  # soft blur that never pulls in what surrounds the hidden area
  ys,xs=np.where(m>.004)
  if not len(ys): return f
  p=int(sig*2);y0,y1,x0,x1=max(0,ys.min()-p),ys.max()+p,max(0,xs.min()-p),xs.max()+p
  c=f[y0:y1,x0:x1].astype('float32');w=m[y0:y1,x0:x1];bl=cv2.GaussianBlur(c*w[...,None],(0,0),sig)/(cv2.GaussianBlur(w,(0,0),sig)[...,None]+1e-3)
  if dim<1: bl=(bl+(bl.mean(2,keepdims=True)-bl)*.35)*dim
  f=f.copy();f[y0:y1,x0:x1]=np.clip(c*(1-w[...,None])+bl*w[...,None],0,255);return f
def quadmask(q,er=14,sh=(1080,1920)):
  m=np.zeros(sh,'uint8');cv2.fillConvexPoly(m,q.astype(int),255);m=cv2.GaussianBlur(m,(0,0),er*.5).astype('float32')/255;return np.clip((m-.42)/.35,0,1)
ap=lambda A,q:cv2.transform(q[None].astype('float32'),np.float32(A))[0]
DG=np.float32([[1022,768],[1232,768],[1226,842],[1014,842]])
def private(f,T,j):
  if T.ok:
    A=T.aff(j)
    if T.n in INTRO:
      m=quadmask(ap(A,PH2),10);l=cv2.GaussianBlur(f.max(2),(0,0),5).astype('float32');f=hide(f,m*np.clip((l-48)/35,0,1),11,.8)
    else:
      Q=(T.h[int(np.clip(j-T.J[0],0,len(T.J)-1))] if T.h is not None else ap(A,PH1)).astype('float32');c_=Q.mean(0);mp=quadmask(c_+(Q-c_)*1.035,12);lm=cv2.GaussianBlur(f.min(2),(0,0),1.5).astype('float32');mp=np.maximum(mp,quadmask(c_+(Q-c_)*np.float32([1.20,1.07]),8)*np.clip((lm-118)/30,0,1));f=hide(f,mp,15,.50);f=hide(f,quadmask(ap(A,DG),8),15)
  P=T.plates(j)
  if P:
    m=np.zeros(f.shape[:2],'uint8');sg=3
    for x,y,w,h in P: cv2.rectangle(m,(int(x-w*.60-2),int(y-h*.68-2)),(int(x+w*.60+2),int(y+h*.68+2)),255,-1);sg=max(sg,w*.13)
    f=hide(f,cv2.GaussianBlur(m,(0,0),2.2).astype('float32')/255,sg)
  return f
beats=[D+b*n for n in range(0,int((T-D)/b)+1)];vocal=[t-M0 for _,L in G for _,t,r in L if r]
env=lambda t,ts,d:sum(np.exp(-(t-s)/d) for s in ts if 0<=t-s<8*d)
def cam(i,k,T,j):
  t=i/FPS;u=(i-CUT[k])/(CUT[k+1]-CUT[k]);n=S[k][0]
  if n in INTRO:
    z=1.05+.05*u;pz=ss(t,4.62,5.0)**2;z+=.9*pz if n=='g2' else 0;return z,0,0,.6*np.sin(t*.9)-3*pz*(n=='g2')
  e=env(t,[D],.16);z=1.10+.05*u+.035*env(t,beats[::2],.11)+.12*e+.10*env(t,[TUN] if TUN else [],.2)
  dx=dy=ro=0
  if T.ok:
    # take out the fast shake only; the slow head movement stays
    q=T.A@np.float32([1100,700,1]);r=np.degrees(np.arctan2(T.A[:,1,0],T.A[:,0,0]));w=max(3,.10*FPS*src(i,k)[1])
    sm=lambda y:gaussian_filter1d(y,w,axis=0,mode='nearest');c=int(np.clip(j-T.J[0],0,len(T.J)-1))
    dx,dy=np.clip((sm(q)-q)[c]*.75*.8,-34,34);ro=float(np.clip((r-sm(r))[c]*.7,-2.2,2.2))
  s=1+.6*e;q=2*np.pi*t;am=1.5+9*e+3.5*env(t,beats[::2],.12)
  return z,dx+am*np.sin(q*9.1)*.8,dy+am*np.sin(q*11.7+1),ro+.10*am*np.sin(q*6.3)*.5+(.9*np.sin(np.pi*u)*(1 if k%2 else -1))
def M_(z,dx,dy,rot,cy):
  M=cv2.getRotationMatrix2D((W*.5,H*cy),rot,z);M[:,2]+=(dx,dy);return M@np.array([[.75,0,0],[0,.75,0],[0,0,1.]])
dis=cv2.DISOpticalFlow_create(1)
def field(f0,f1,T,j):
  # motion of the world relative to the bike, per source frame, on a half-size grid
  g=lambda f:cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(480,270),interpolation=cv2.INTER_AREA)
  cl=cv2.createCLAHE(3,(8,8));fl=dis.calc(cl.apply(g(f0)),cl.apply(g(f1)),None)*2   # two frames apart: *4 px, /2
  fl=cv2.GaussianBlur(fl,(0,0),7)
  if T.ok:
    A0,A1=np.vstack([T.aff(j),[0,0,1]]),np.vstack([T.aff(j+2),[0,0,1]]);X=(A1@np.linalg.inv(A0))[:2]
    y,x=np.mgrid[0:270,0:480].astype('float32')*4
    rel=np.stack([X[0,0]*x+X[0,1]*y+X[0,2]-x,X[1,0]*x+X[1,1]*y+X[1,2]-y],-1).astype('float32')/2
  else: rel=np.zeros((270,480,2),'float32')
  return fl,rel
def bikemask(T,j):
  m=np.zeros((270,480),'uint8')
  if T.ok: cv2.fillPoly(m,[(ap(T.aff(j),POLY1)/4).astype(int)],255)
  return cv2.GaussianBlur(m,(0,0),2.5).astype('float32')/255
def smear(img,vx,vy,n):
  acc=np.zeros((H,W,3),'float32');ws=0
  for s in np.linspace(-.5,.5,n).tolist():
    w=1-.5*abs(s*2)**2;acc+=w*cv2.remap(img,(xx-vx*s).astype("float32"),(yy-vy*s).astype("float32"),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);ws+=w
  return acc/ws
rng=np.random.default_rng(5);GR=[cv2.GaussianBlur(rng.standard_normal((H+64,W+64)).astype('float32'),(0,0),.8) for _ in range(4)]
vig=(1-.34*ss(np.hypot((xx/W-.5)*1.0,(yy/H-.52)*.9),.28,.72))[...,None]
def grade(g,i,n):
  t=i/FPS;v=g/255.
  y=(v@np.float32([.10,.62,.28]))[...,None]
  if n in INTRO:
    # held back: quiet, darker, little colour, until the drop
    v=y+(v-y)*.62;v=np.clip(v,0,1)**1.05*.98;v=v*np.float32([1.03,1.0,.96]);return np.clip(v,0,1)*255*vig
  v=np.clip(v*(1.42 if n in TANK else 1.16),0,1.15);v=v/(1+.10*v*v)
  y=(v@np.float32([.10,.62,.28]))[...,None];c=np.clip(y,0,1);c=c*.42+c*c*(3-2*c)*.58
  v=v*(c+.002)/(y+.002);y=c
  red=np.clip((v[...,2:3]-np.maximum(v[...,1:2],v[...,:1]))*4,0,1)
  # source has a violet cast: neutralise, then teal in the shadows and warm light on top
  v=v*np.float32([.93,1.0,1.0])
  sh=(1-ss(y,.0,.52));hi=ss(y,.38,.92)
  tint=np.float32([.030,.012,-.030])*sh*np.minimum(1,y*9)+np.float32([-.060,.004,.044])*hi
  v=y+(v-y)*(1.22+.45*red)+tint*(1-.8*red)
  v=v*(1+red*np.float32([-.40,-.08,.12]))   # the tank letters lean magenta in the source: back to a true red
  return np.clip(v,0,1.2)*255*vig
F=ImageFont.truetype('font/anton.ttf',86);SP=F.getlength(' ')*1.45;items=[]
for q,(end,L) in enumerate(G):
  tot=sum(F.getlength(w) for w,_,_ in L)+SP*(len(L)-1);x=(W-tot)/2
  for w,t,r in L:
    m=Image.new('L',(W,200),0);bb=F.getbbox('H');ImageDraw.Draw(m).text((x,60-bb[1]),w,font=F,fill=255);m=np.asarray(m).astype('float32')/255
    items.append((q,t-M0,end-M0,m,np.clip(cv2.GaussianBlur(m,(0,0),5)*.5+cv2.GaussianBlur(m,(0,0),20)*.8,0,.62),r,x+F.getlength(w)/2,F.getlength(w)));x+=F.getlength(w)+SP
def text(o,i,k):
  t=i/FPS;y0=236
  for q,ts,end,m,sh,r,cx,wd in items:
    if not ts-.02<=t<end: continue
    p=1-2**(-(t-ts+.02)/.035);ex=np.clip((end-t)/.07,0,1);z=1+.16*(1-p);w=ss(np.arange(W,dtype='float32'),cx-wd/2-60+(wd+120)*p-60,cx-wd/2-60+(wd+120)*p);w=1-w if p<.995 else np.ones(W,'float32')
    A=np.float32([[z,0,cx-cx*z],[0,z,96-96*z]]);T=cv2.warpAffine(m*w,A,(W,200))[...,None]*ex;Sx=cv2.warpAffine(sh*w,A,(W,200))[...,None]*ex
    o[y0:y0+200]=o[y0:y0+200]*(1-Sx)*(1-T)+(RED if r else CREAM)*T
  return o
cache={}
def frame(i):
  k=shot(i);n=NAMES[k];t=i/FPS
  if cache.get('k')!=k: cache.clear();cache.update(k=k,T=Track(k),c=cv2.VideoCapture(f'w/{S[k][1]}.mp4'),B={},pos=-1)
  T=cache['T'];sj,sp=src(i,k);j=int(sj);fr=sj-j;c=cache['c'];B_=cache['B']
  if cache['pos']<0 or j>cache['pos']+200 or j<cache['pos']-3 : 
    if j not in B_: c.set(1,j);cache['pos']=j-1;B_.clear()
  while cache['pos']<j+2:
    ok,f=c.read()
    if not ok: B_[cache['pos']+1]=B_[cache['pos']]
    else: B_[cache['pos']+1]=f
    cache['pos']+=1
  for q in [q for q in B_ if q<j-1]: del B_[q]
  f0=B_[j];f=private(f0,T,j)
  z,dx,dy,ro=cam(i,k,T,j);M=M_(z,dx,dy,ro,.34 if n not in TANK|INTRO else .5)
  g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR if z*.75>.7 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
  fl,rel=field(f0,B_[j+2],T,j);bm=bikemask(T,j)
  up=np.array([[4,0,1.5],[0,4,1.5],[0,0,1.]]);Mu=M@up;wa=lambda q:cv2.warpAffine(q,Mu[:2] if Mu.shape[0]==3 else Mu,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
  L=M[:,:2]
  if n in INTRO: sht=1.0
  elif n in TANK: sht=1.6
  else: sht=1.2+1.5*sp                                             # open shutter, in source frames
  world=(fl-rel)*(1-bm[...,None]) if n not in INTRO|TANK else fl*1.0
  v=wa(world.astype('float32'))@L.T.astype('float32')*sht
  mg=np.hypot(v[...,0],v[...,1]);lim=150/np.maximum(mg,150);v*=lim[...,None]
  v+=(wa((fl).astype('float32'))@L.T.astype('float32'))*0
  # radial pull towards the horizon: strong at the edges, on the cuts and at the drop
  cx,cy=W*.52,H*.16;rd=ss(np.hypot((xx-cx)/W,(yy-cy)/W),.10,.62);bmW=wa(bm)
  age=(i-CUT[k])/FPS;left=(CUT[k+1]-i)/FPS
  if n in INTRO: r=.34*ss(t,4.62,4.98)**2 if n=='g2' else 0;rd=np.ones_like(rd)*.7 if r else rd;keep=1
  elif n in TANK: r=.05*np.exp(-age/.04);keep=1
  else:
    r=.014+.014*sp+.20*np.exp(-age/.05)+.14*np.exp(-left/.035)*(n!='crv')+.04*env(t,beats[::2],.08);keep=1-bmW*(1-.55*min(1,np.exp(-age/.05)+np.exp(-left/.035)))
  r=min(r,.34);vx=v[...,0]+(xx-cx)*r*rd*keep;vy=v[...,1]+(yy-cy)*r*rd*keep
  # fractional source time is folded into the same warp, so slow parts stay fluid
  full=wa(fl.astype('float32'))@L.T.astype('float32')*fr
  if fr>.02: g=cv2.remap(g,(xx-full[...,0].astype('float32')*(1-bmW)-(wa(np.asarray(rel*np.ones((270,480,1)),'float32'))@L.T.astype('float32'))[...,0]*fr*bmW).astype("float32"),(yy-full[...,1].astype('float32')*(1-bmW)-(wa(np.asarray(rel*np.ones((270,480,1)),'float32'))@L.T.astype('float32'))[...,1]*fr*bmW).astype("float32"),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
  mx=float(np.percentile(np.hypot(vx,vy),98));g=smear(g,vx.astype('float32'),vy.astype('float32'),int(np.clip(mx/4.5,1,30))|1) if mx>1 else g.astype('float32')
  o=grade(g,i,n)
  if n not in INTRO:
    bl=cv2.GaussianBlur(cv2.resize(np.maximum(o-165,0),(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),5);o=o+cv2.resize(bl,(W,H))*np.float32([.22,.32,.48])
    fl_=.42*np.exp(-(t-D)/.10)*(t>=D)+(.55*np.exp(-(t-TUN)/.12)*(t>=TUN) if TUN else 0);o=o*(1+fl_+.05*env(t,beats[::2],.09))+fl_*np.float32([26,30,34])
  o=text(o,i,k)
  o+=GR[i//2%4][(i*7)%60:(i*7)%60+H,(i*13)%60:(i*13)%60+W][...,None]*2.6
  if t<.35: o*=ss(t,0,.35)
  if t>T_-.35: o*=1-ss(t,T_-.35,T_-.03)
  return np.clip(o,0,255).astype('uint8')
T_=T
if only is not None:
  for i in only: cv2.imwrite(out%i,frame(i))
else:
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{FW}x{FH}','-r','120','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-g','120','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE);X=np.zeros((FH,FW,3),'uint8')
  for i in range(a,b_): X[Y0:Y0+H]=frame(i);p.stdin.write(X.tobytes())
  p.stdin.close();sys.exit(p.wait())
