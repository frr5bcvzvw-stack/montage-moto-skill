import sys,cv2,subprocess,numpy as np,onnxruntime as ort
sys.path[:0]=['py','../coul'];import comp as C;from essais import sdr
from PIL import Image,ImageDraw,ImageFont
T,CX=float(sys.argv[1]),int(sys.argv[2]);f32=np.float32;w4,h4=3840,2160
r=subprocess.run(f'ffmpeg -v error -ss {T} -i ../clip2/v.bin -frames:v 1 -vf scale=in_color_matrix=bt2020:in_range=tv,format=rgb48le -f rawvideo -'.split(),capture_output=True).stdout;x=np.frombuffer(r,'uint16').reshape(h4,w4,3).astype('float32')/65535
s=ort.InferenceSession('../m/rvm.onnx',providers=['CPUExecutionProvider']);q=[np.zeros((1,1,1,1),'float32')]*4;i=cv2.resize(sdr(x).astype('float32'),(1920,1080),interpolation=3).transpose(2,0,1)[None]
for _ in range(4): o=s.run(['pha','r1o','r2o','r3o','r4o'],dict(src=i,r1i=q[0],r2i=q[1],r3i=q[2],r4i=q[3],downsample_ratio=f32([.35])));q=o[1:]
a=np.clip((cv2.resize(o[0][0,0],(w4,h4),interpolation=2)-.1)/.8,0,1)
t0=16.95;n='Q'
lo=cv2.resize(x,(1440,810),interpolation=3);la=cv2.resize(a,(1440,810),interpolation=3)
C.P['Q']=C.P['Q'][:5]+(1,);C.tete=lambda n:(np.array([0,1.]),np.array([TX,TX]),np.array([TY,TY]))
TX=int((la[110:240,380:1120].sum(0)*np.arange(380,1120)).sum()/la[110:240,380:1120].sum());TY=float(np.argmax(la[:,TX]>.5))
fd,su,al,_=C.nuit(lo,la,t0,n);o1=C.hlg(fd*(1-al[...,None])+su*al[...,None]);z=lambda m:cv2.resize(m,(w4,h4),interpolation=cv2.INTER_CUBIC)
l4=x@C.Y;det=np.clip((l4+.03)/(z(lo@C.Y)+.03),.5,1.8)[...,None];det=1+(det-1)*a[...,None]          # details fins du 4K
fd=su=(z(o1)*det).clip(0,1);al=a;c=slice(CX,CX+1350);p=sdr((fd*(1-al[...,None])+su*al[...,None]).clip(0,1))[:,c].astype('float32');a=al[:,c]
W,H,h=2160,3840,3456;p=(cv2.resize(p,(W,h),interpolation=4)-.022).clip(0,1);p=(p*1.5/(1+.5*p))**.92;a=np.clip(cv2.resize(a,(W,h),interpolation=2),0,1)[...,None]
yy=np.arange(h,dtype='float32')[:,None,None];t=np.clip(yy/420,0,1);p=p*t*t*(3-2*t)*(1-.5*np.clip((yy-2000)/1000,0,1));D=int(sys.argv[3]);P=np.zeros((H,W,3),'float32');P[H-h+D:]=p[:h-D];A=np.zeros((H,W,1),'float32');A[H-h+D:]=(a*np.clip((yy-40)/160,0,1))[:h-D]
def text(t,w,y,pol,ec=0):
    k=20;L=lambda f:f.getlength(t)+ec*k*(len(t)-1)
    while L(ImageFont.truetype(f'font/{pol}.ttf',k+2))<=w:k+=2
    f=ImageFont.truetype(f'font/{pol}.ttf',k);m=Image.new('L',(W,H));b=f.getbbox('H');X=(W-L(f))/2;d=ImageDraw.Draw(m)
    for c in t: d.text((X,y-b[1]),c,font=f,fill=255);X+=f.getlength(c)+ec*k
    return np.asarray(m).astype('float32')[...,None]/255
e,n=text('RÉEL',1640,830,'rocker'),text('NOUVEAU',1330,360,'russo',.16)
S=np.clip(cv2.GaussianBlur(n,(0,0),40)*.5,0,.6)[...,None];hl=cv2.GaussianBlur(e,(0,0),60)[...,None]
O=P+f32([150,10,18])/255*hl*.35;O=O*(1-e)+f32([206,18,26])/255*e;O=O*(1-A)+P*A;O=O*(1-S);O=O*(1-n)+f32([245,245,243])/255*n;O=(O.clip(0,1)*255).round().astype('uint8')[...,::-1];cv2.imwrite('STORY_2.png',O);cv2.imwrite('st.jpg',cv2.resize(O,(720,1280),interpolation=3))
