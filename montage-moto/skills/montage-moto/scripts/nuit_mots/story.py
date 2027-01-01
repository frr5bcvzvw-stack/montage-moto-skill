import sys,cv2,subprocess,numpy as np,onnxruntime as ort
sys.path[:0]=['py','../coul'];import comp as C;from essais import sdr
from PIL import Image,ImageDraw,ImageFont
T,CX=float(sys.argv[1]),int(sys.argv[2]);f32=np.float32;w4,h4=3840,2160
r=subprocess.run(f'ffmpeg -v error -ss {T} -i ../clip2/v.bin -frames:v 1 -vf scale=in_color_matrix=bt2020:in_range=tv,format=rgb48le -f rawvideo -'.split(),capture_output=True).stdout;x=np.frombuffer(r,'uint16').reshape(h4,w4,3).astype('float32')/65535
s=ort.InferenceSession('../m/rvm.onnx',providers=['CPUExecutionProvider']);q=[np.zeros((1,1,1,1),'float32')]*4;i=cv2.resize(sdr(x).astype('float32'),(1920,1080),interpolation=3).transpose(2,0,1)[None]
for _ in range(4): o=s.run(['pha','r1o','r2o','r3o','r4o'],dict(src=i,r1i=q[0],r2i=q[1],r3i=q[2],r4i=q[3],downsample_ratio=f32([.35])));q=o[1:]
a=np.clip((cv2.resize(o[0][0,0],(w4,h4),interpolation=2)-.1)/.8,0,1)
L,K,g,_=C.lampes(7.9,'G');C.W,C.H=w4,h4;C.YY,C.XX=np.mgrid[0:h4,0:w4].astype('float32');fd,su,al,_=C.nuit(x,a,0,'E');z=lambda m:cv2.resize(m,(w4,h4),interpolation=cv2.INTER_CUBIC).clip(0)
fd=fd+z(L)+z(K);su=su*1.35;c=slice(CX,CX+1350);p=sdr((fd*(1-al[...,None])+su*al[...,None]).clip(0,1))[:,c].astype('float32');a=al[:,c]
W,H,h=2160,3840,3456;p=cv2.resize(p,(W,h),interpolation=4).clip(0,1)**.86;a=np.clip(cv2.resize(a,(W,h),interpolation=2),0,1)[...,None]
yy=np.arange(h,dtype='float32')[:,None,None];t=np.clip(yy/420,0,1);p=p*t*t*(3-2*t)*(1-.5*np.clip((yy-2000)/1000,0,1));D=int(sys.argv[3]);P=np.zeros((H,W,3),'float32');P[H-h+D:]=p[:h-D];A=np.zeros((H,W,1),'float32');A[H-h+D:]=(a*np.clip((yy-40)/160,0,1))[:h-D]
def text(t,w,y):
    k=20
    while ImageFont.truetype('font/anton.ttf',k+2).getlength(t)<=w:k+=2
    f=ImageFont.truetype('font/anton.ttf',k);m=Image.new('L',(W,H));b=f.getbbox('H');ImageDraw.Draw(m).text(((W-f.getlength(t))/2,y-b[1]),t,font=f,fill=255);return np.asarray(m).astype('float32')[...,None]/255
n,e=text('NOUVEAU',2000,530),text('RÉEL',1380,2430);S=np.clip(cv2.GaussianBlur(e,(0,0),40)*.5,0,.6)[...,None]
O=P*(1-n)+f32([196,16,24])/255*n;O=O*(1-A)+P*A;O=O*(1-S);O=O*(1-e)+f32([245,245,243])/255*e;O=(O.clip(0,1)*255).round().astype('uint8')[...,::-1];cv2.imwrite('STORY.png',O);cv2.imwrite('st.jpg',cv2.resize(O,(720,1280),interpolation=3))
