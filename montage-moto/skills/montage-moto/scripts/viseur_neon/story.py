import sys;sys.path.insert(0,'py');from comp import *
SW,SH=2160,3840
x=np.load('hd/B0124.npy').astype('float32')/65535
import comp;comp.W,comp.H=1920,1080
s=mesure([x]);y=grade(x,s);y=allume(y,x,1.45);im=sdr(np.maximum(y,0))
im=cv2.resize(im,(SW,1215),interpolation=cv2.INTER_LANCZOS4).clip(0,1);im=cl(im+(im-gb(im,1.6))*.5)
c=np.zeros((SH,SW,3),'float32');c[:]=f32([.018,.019,.024]);y0=1330
# photo a bord blanc, legerement inclinee
b=34;k=np.full((1215+2*b,SW+2*b,3),.93,'float32');k[b:-b,b:-b]=im;h_,w_=k.shape[:2]
A=cv2.getRotationMatrix2D((w_/2,h_/2),3.2,.90);A[0,2]+=SW/2-w_/2;A[1,2]+=y0+1215/2-h_/2
q=cv2.warpAffine(k,A,(SW,SH),flags=cv2.INTER_AREA if 0 else cv2.INTER_CUBIC).clip(0,1);a=cv2.warpAffine(np.ones((h_,w_),'float32'),A,(SW,SH),flags=cv2.INTER_LINEAR)[...,None]
def neon_txt(t,z,cx,cy,col,ang):
    f=ImageFont.truetype('font/TiltNeon.ttf',z);I=Image.new('L',(SW,SH));d=ImageDraw.Draw(I);d.text((cx,cy),t,font=f,fill=255,anchor='mm',stroke_width=5);I=I.rotate(ang,center=(cx,cy),resample=Image.BICUBIC);m=np.asarray(I,'float32')/255
    l=(m**1)[...,None];e=petit(m,8);H_=sum(cv2.resize(gb(e,r),(SW,SH))*g for r,g in((3,.55),(11,.55),(36,.60)))[...,None];return l,H_,f32(col)
L=[neon_txt('NOUVEAU',430,1080,870,(1.,.05,.07),3.2),neon_txt('RÉEL',640,1080,3010,(1.,.97,.95),3.2)]
# la lumiere des lettres touche le fond et la photo
for l,h,col in L: c=c+h*col*.55
o=c*(1-a)+q*a
for l,h,col in L: o=o+h*col*.10*a
for l,h,col in L:
    co=np.clip(gb(l[...,0],7)-.62,0,1)[...,None]*2.2;o=o*(1-l)+(col*(1-co*.0)+co*.55*f32([1,.75,.72]))*l
g=np.random.default_rng(1).normal(0,.008,(SH,SW,1)).astype('float32');cv2.imwrite('story_nouveau_reel.png',((cl(o+g))[...,::-1]*255).round().astype('uint8'))
