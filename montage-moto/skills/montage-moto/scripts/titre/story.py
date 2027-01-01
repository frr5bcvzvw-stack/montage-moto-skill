import cv2,numpy as np,subprocess,glob,os,onnxruntime as ort
from PIL import Image,ImageDraw,ImageFont
os.makedirs('st',exist_ok=True)
X=1245; TM='format=yuv420p10le,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=gbr:r=pc,format=rgb48'
subprocess.run(['ffmpeg','-v','error','-y','-ss','91.55','-i','src/g1.bin','-frames:v','16','-vf',TM,'st/f_%02d.png'],check=True)
F=sorted(glob.glob('st/f_*.png')); sh=[cv2.Laplacian(cv2.imread(f,0)[150:900,1500:2300],cv2.CV_64F).var() for f in F]; r=int(np.argmax(sh)); im=cv2.imread(F[r],-1).astype('float32')/65535
s=ort.InferenceSession('m/rvm_resnet50_fp32.onnx',providers=['CPUExecutionProvider']); z=np.zeros((1,1,1,1),'float32'); x=cv2.resize(im,(1920,1080),interpolation=3)[...,::-1].transpose(2,0,1)[None].copy(); rec=[z]*4
for _ in range(4): o=s.run(['pha','r1o','r2o','r3o','r4o'],{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([.3],'float32')}); rec=o[1:]
al=cv2.resize(o[0][0,0],(3840,2160),interpolation=cv2.INTER_CUBIC)
W,H=2160,3840; h=3456; cr=lambda a:cv2.resize(a[:,X:X+1350],(W,h),interpolation=cv2.INTER_LANCZOS4)
p=cr(im).clip(0,1); p=p+.35*(p-cv2.GaussianBlur(p,(0,0),2.2)); a=cr(al).clip(0,1); a=np.clip((a-.1)/.8,0,1)[...,None]
p=np.clip(p,0,1)**.86; l=(p@np.float32([.1,.62,.28]))[...,None]; g=np.clip((np.arange(h,dtype='float32')[:,None,None]-1230)/160,0,1)*a; p=l+(p-l)*(1-.68*g); l=(p@np.float32([.1,.62,.28]))[...,None]; c=p-l; bl=np.clip((p[...,:1]-np.maximum(p[...,1:2],p[...,2:]))*5,0,1); c=c*(.86-.30*bl); c[...,1:2]+=.012*bl
p=l+c+np.float32([.012,.004,-.012])*np.clip(1-l/.4,0,1)*np.clip(l/.05,0,1)+np.float32([-.022,.003,.016])*np.clip((l-.5)/.4,0,1); gr=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,(h,W)).astype('float32'),(0,0),1.1); p=p+gr[...,None]/gr.std()*.011*np.clip(l*6,0,1)
yy=np.arange(h,dtype='float32')[:,None,None]; t=np.clip(yy/620,0,1); p=p*t*t*(3-2*t)*(1-.55*np.clip((yy-1900)/1000,0,1))
P=np.zeros((H,W,3),'float32'); P[H-h+150:]=p[:-150]; A=np.zeros((H,W,1),'float32'); A[H-h+150:]=(a*np.clip((yy-60)/200,0,1))[:-150]
def text(t,w,y):
    k=20
    while ImageFont.truetype('font/Anton.ttf',k+2).getlength(t)<=w: k+=2
    f=ImageFont.truetype('font/Anton.ttf',k); m=Image.new('L',(W,H)); b=f.getbbox('H'); ImageDraw.Draw(m).text(((W-f.getlength(t))/2,y-b[1]),t,font=f,fill=255); return np.asarray(m).astype('float32')[...,None]/255
m=text('NOUVEAU',2000,530); O=P*(1-m)+np.float32([22,14,184])/255*m; O=O*(1-A)+P*A
m=text('RÉEL',1380,2430); S=np.clip(cv2.GaussianBlur(m,(0,0),40)*.5,0,.6)[...,None]; O=O*(1-S); O=O*(1-m)+np.float32([250,250,250])/255*m
cv2.imwrite('out/STORY_NOUVEAU_REEL.png',(O.clip(0,1)*255).round().astype('uint8')); cv2.imwrite('an/st.jpg',cv2.resize((O.clip(0,1)*255).astype('uint8'),(720,1280),interpolation=3)); print(r)
