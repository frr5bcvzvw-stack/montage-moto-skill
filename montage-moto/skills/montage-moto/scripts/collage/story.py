import sys,cv2,numpy as np,onnxruntime as ort
sys.path.insert(0,'coul');from profils import *;from essais import sdr
from PIL import Image,ImageDraw,ImageFont
X=1530;W,H=2160,3840;h=3456;f32=np.float32
x=cv2.imread('s1.png',-1)[...,::-1].astype('float32')/65535
o=ort.SessionOptions();o.intra_op_num_threads=2;s=ort.InferenceSession('m/rvm.onnx',o,providers=['CPUExecutionProvider']);r=[np.zeros((1,1,1,1),'float32')]*4;i=cv2.resize(sdr(x).astype('float32'),(1920,1080),interpolation=3).transpose(2,0,1)[None]
for _ in range(4): q=s.run(['pha','r1o','r2o','r3o','r4o'],dict(src=i,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=f32([.35])));r=q[1:]
a=np.clip((cv2.resize(q[0][0,0],(3840,2160),interpolation=2)-.1)/.8,0,1)
c=slice(X,X+1350);p=sdr(applique(x,'DARK',analyse([x]),sujet=a)[:,c]).astype('float32')
p=cv2.resize(p,(W,h),interpolation=4);p=np.clip(p+.3*(p-cv2.GaussianBlur(p,(0,0),2.2)),0,1)**.88;a=np.clip(cv2.resize(a[:,c],(W,h),interpolation=2),0,1)[...,None]
yy=np.arange(h,dtype='float32')[:,None,None];t=np.clip(yy/520,0,1);p=p*t*t*(3-2*t)*(1-.5*np.clip((yy-2000)/1000,0,1))
D=int(sys.argv[1]);P=np.zeros((H,W,3),'float32');P[H-h+D:]=p[:h-D];A=np.zeros((H,W,1),'float32');A[H-h+D:]=(a*np.clip((yy-60)/200,0,1))[:h-D]
def text(t,w,y):
    k=20
    while ImageFont.truetype('font/anton.ttf',k+2).getlength(t)<=w:k+=2
    f=ImageFont.truetype('font/anton.ttf',k);m=Image.new('L',(W,H));b=f.getbbox('H');ImageDraw.Draw(m).text(((W-f.getlength(t))/2,y-b[1]),t,font=f,fill=255);return np.asarray(m).astype('float32')[...,None]/255
n,e=text('NOUVEAU',2000,530),text('RÉEL',1380,2430);S=np.clip(cv2.GaussianBlur(e,(0,0),40)*.5,0,.6)[...,None]
for nom,col in (('rouge',[184,14,22]),('bleu',[28,60,255])):
    O=P*(1-n)+f32(col)/255*n;O=O*(1-A)+P*A;O=O*(1-S);O=O*(1-e)+f32([245,245,243])/255*e;O=(O.clip(0,1)*255).round().astype('uint8')[...,::-1];cv2.imwrite(f'STORY_{nom}.png',O);cv2.imwrite(f'st_{nom}.jpg',cv2.resize(O,(540,960),interpolation=3))
