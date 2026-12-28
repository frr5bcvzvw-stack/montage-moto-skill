# Story avec une photo envoyée par l'utilisateur : python story_photo.py photo.jpg sortie.png [y_photo] [x_reel] [y_reel]
import sys,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=2160,3840;ar=sys.argv;Y=int(ar[3]) if len(ar)>3 else 960;XR=int(ar[4]) if len(ar)>4 else 90;YR=int(ar[5]) if len(ar)>5 else 1090
f=cv2.imread(ar[1]).astype('float32')/255
h=round(f.shape[0]*W/f.shape[1]);c=lambda a:cv2.resize(a,(W,h),interpolation=cv2.INTER_LANCZOS4)
u=np.clip(c(f),0,1);u=np.clip(u+.3*(u-cv2.GaussianBlur(u,(0,0),1.6)),0,1)
y=(u@np.float32([.10,.62,.28]))[...,None];k=y*.75+y*y*(3-2*y)*.25;v=np.clip(u*(k+.002)/(y+.002),0,1)
yy=np.arange(h,dtype='float32')[:,None,None];ss=lambda a,b:(lambda t:t*t*(3-2*t))(np.clip((yy-a)/(b-a),0,1))
bot=1-ss(H-Y-330,H-Y-5);P=np.zeros((H,W,3),'float32')
n=min(h,H-Y);P[Y:Y+n]=(v*(ss(0,230)*(.62+.38*ss(300,900)))*bot)[:n]
def text(t,width,x,ytop):
  F=lambda s:ImageFont.truetype('font/anton.ttf',s);q=20
  while F(q+2).getlength(t)<=width:q+=2
  q=F(q);b=q.getbbox('H');im=Image.new('L',(W,H),0);ImageDraw.Draw(im).text((x if x else (W-q.getlength(t))/2,ytop-b[1]),t,font=q,fill=255);print(t,ytop,ytop+b[3]-b[1]);m=np.asarray(im).astype('float32')/255
  return m[...,None],np.clip(cv2.GaussianBlur(m,(0,0),16)*.4+cv2.GaussianBlur(m,(0,0),68)*.55,0,.65)[...,None]
CREAM=np.float32([214,247,255])/255;RED=np.float32([26,16,196])/255
m,s=text('NOUVEAU',2000,0,420);B=P*(1-s*.8);B=B*(1-m)+RED*m;O=B
m,s=text('RÉEL',520,XR,YR);O=O*(1-s);O=O*(1-m)+CREAM*m
O+=np.random.default_rng(1).normal(0,.006,(H,W,1));O=(O.clip(0,1)*255).round().astype('uint8')
cv2.imwrite(ar[2],O)
