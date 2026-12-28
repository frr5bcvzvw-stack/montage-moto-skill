# Story « Nouveau reel » : python story.py clip.mp4 TEMPS X sortie.png   (voir STORY.md)
import cv2,glob,os,subprocess,sys,numpy as np,onnxruntime as ort
from PIL import Image,ImageDraw,ImageFont
CLIP,T0,XL,OUT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
os.makedirs('nb',exist_ok=True); [os.remove(f) for f in glob.glob('nb/f_*.png')]
# marge de 110 px a gauche et 100 a droite pour la fusion
HDR='format=yuv420p10le,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=gbr:r=pc,format=rgb48'
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(T0),'-i',CLIP,'-frames:v','40','-vf',f'crop=1560:2160:{XL-110}:0,{HDR}','nb/f_%02d.png'],check=True)
F=sorted(glob.glob('nb/f_*.png')); sharp=[cv2.Laplacian(cv2.imread(f,0)[380:900,480:1050],cv2.CV_64F).var() for f in F]
R=5+int(np.argmax(sharp[4:-5])); print('image la plus nette',R)
def options():
    o=ort.SessionOptions(); o.enable_cpu_mem_arena=False; return o
# 1. fusion des images voisines
L=lambda i:cv2.imread(f'nb/f_{i:02d}.png',-1).astype('float32')/65535
g8=lambda x:(cv2.cvtColor(np.sqrt(x),cv2.COLOR_BGR2GRAY)*255).astype('uint8')
r=L(R); gr=g8(r); h,w=gr.shape; yy,xx=np.mgrid[0:h,0:w].astype('float32'); d=cv2.DISOpticalFlow_create(2)
S=r.copy(); W=np.ones((h,w,1),'float32')
for i in [R+k for k in (-4,-3,-2,-1,1,2,3,4,5)]:
    x=L(i); f=d.calc(gr,g8(x),None); a=cv2.remap(x,xx+f[...,0],yy+f[...,1],cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    e=cv2.GaussianBlur(abs(a-r).max(2),(0,0),2.0); q=np.exp(-(e/.018)**2)[...,None]*(.9 if abs(i-R)<3 else .7)
    S+=a*q; W+=q
full=(S/W).clip(0,1).astype('float32')
# 2. agrandissement
im=full[:,110:1460]; h,w=im.shape[:2]
s=ort.InferenceSession('m/x4d.onnx',options());n=s.get_inputs()[0].name
T,ST=256,212; xs=sorted({min(x,w-T) for x in range(0,w,ST)}); ys=sorted({min(y,h-T) for y in range(0,h,ST)})
S=np.zeros((h*2,w*2,3),'float32');Q=np.zeros((h*2,w*2,1),'float32')
r=np.minimum(np.arange(512)+1,512-np.arange(512)).astype('float32'); r=np.clip((r-12)/60,1e-4,1); q=(r[:,None]*r[None])[...,None]
for y in ys:
  for x in xs:
    t=im[y:y+T,x:x+T]; z=s.run(None,{n:t[...,::-1].transpose(2,0,1)[None].copy()})[0][0].transpose(1,2,0)[...,::-1]
    z=cv2.resize(z,(512,512),interpolation=cv2.INTER_AREA); S[y*2:y*2+512,x*2:x*2+512]+=z*q; Q[y*2:y*2+512,x*2:x*2+512]+=q
  print('agrandissement',y,'/',h,flush=True)
S/=Q; b=cv2.resize(im,(w*2,h*2),interpolation=cv2.INTER_CUBIC); lo=lambda a:cv2.GaussianBlur(a,(0,0),24)
S+=lo(b)-lo(S)                       # garder exactement les couleurs d'origine
sr=cv2.resize(S,(2160,3456),interpolation=cv2.INTER_AREA).clip(0,1); cv2.imwrite('nb/sr.png',(sr*65535).astype('uint16'))
# 3. detourage, couleurs, texte
W,H=2160,3840; Y=H-3456
src=(full*255).astype('uint8')
s=ort.InferenceSession('m/birefnet_lite.onnx',options()); x=cv2.resize(src,(1024,1024),interpolation=3)[...,::-1].astype('float32')/255
r=s.run(None,{s.get_inputs()[0].name:((x-[.485,.456,.406])/[.229,.224,.225]).astype('float32').transpose(2,0,1)[None]})[-1][0,0]
al=cv2.resize(1/(1+np.exp(-r)),(1560,2160),interpolation=cv2.INTER_CUBIC)[:,110:1460].astype('float32')
al=cv2.resize(al,(W,3456),interpolation=cv2.INTER_CUBIC)
al=cv2.ximgproc.guidedFilter(sr,al,10,1e-4) if hasattr(cv2,'ximgproc') else al
al=np.clip((al-.12)/.76,0,1)[...,None]
# grade : meme reglage partout, pull garde gris, ombres du pilote relevees
u=sr**.88; y=(u@np.float32([.10,.62,.28]))[...,None]
cool=np.clip((u[...,:1]-u[...,2:3])/.07,0,1)*np.clip((.62-y)/.24,0,1)*al
low=np.clip((np.arange(3456,dtype='float32')[:,None,None]/2-600)/60,0,1); u=y+(u-y)*(1.12-(.35+.72*low)*cool); u=np.clip(u*.97,0,1); u=u*(1-.12)+(u*u*(3-2*u))*.12
yy=np.arange(3456,dtype='float32')[:,None,None]/2
def place(a): z=np.zeros((H,W,3),'float32'); z[Y:]=a; return z
top=np.clip(yy/330,0,1); top=top*top*(3-2*top); bot=1-.62*np.clip((yy-900)/520,0,1)
P=place(u*(top*.94+.0)*bot); A=np.zeros((H,W,1),'float32'); A[Y:]=al
def text(t,width,ytop,maxh=9999):
    f=20
    F=lambda s:ImageFont.truetype('font/anton.ttf',s)
    while F(f+2).getlength(t)<=width and F(f+2).getbbox('H')[3]-F(f+2).getbbox('H')[1]<=maxh: f+=2
    f=F(f);b=f.getbbox('H');im=Image.new('L',(W,H),0);ImageDraw.Draw(im).text(((W-f.getlength(t))/2,ytop-b[1]),t,font=f,fill=255)
    print(t,f.size,'bas',ytop+b[3]-b[1]);m=np.asarray(im).astype('float32')[...,None]/255
    sh=np.clip(cv2.GaussianBlur(m,(0,0),16)*.4+cv2.GaussianBlur(m,(0,0),68)*.55,0,.65)[...,None];return m,sh
WHITE=np.float32([250,250,250])/255; RED=np.float32([22,14,184])/255
m,sh=text('NOUVEAU',2000,530); B=P*(1-sh*.8); B=B*(1-m)+RED*m
O=B*(1-A)+P*A
m,sh=text('RÉEL',1380,2430); O=O*(1-sh); O=O*(1-m)+WHITE*m
O+=np.random.default_rng(1).normal(0,.008,(H,W,1))
cv2.imwrite(OUT,(O.clip(0,1)*255).round().astype('uint8'))
