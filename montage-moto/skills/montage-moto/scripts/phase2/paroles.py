# Paroles rouge sang à léger contour noir : petite ligne + mot fort en grand, en perspective le long de la route
# python paroles.py A B sortie.mp4 (lit fond/s_A.mp4), ou python paroles.py 0 0 o/%05d.png i,j,k (lit bg/)
import sys,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from edl import *;from words import G,M0,SIDE
cv2.setNumThreads(1);W,H=1440,810;PH_=420
SM,BG=78,158;HOR=128
FT=lambda s:ImageFont.truetype('font/anton.ttf',s)
fs,fb=FT(SM),FT(BG)
def glyph(ch,f,pad=60):
  w=int(f.getlength(ch))+2*pad;bb=f.getbbox('H');h=bb[3]-bb[1]+2*pad+40
  im=Image.new('L',(w,h),0);ImageDraw.Draw(im).text((pad,pad+20-bb[1]),ch,font=f,fill=255);return np.asarray(im).astype('float32')/255,pad,pad+20,bb[3]-bb[1]
# the tank flashes keep the CORVUXX lettering free of text
TK=[CUT[k]/FPS for k,n in enumerate(S) if n[0] in('tk1','end')]
def stop(ts,end): return min([c for c in TK if ts<c<end]+[end])
LN=[]
for q,(end,L) in enumerate(G):
  f1=next((i for i,w in enumerate(L) if w[2]),0);rows=([L[:f1]] if f1 else [])+[L[f1:]]
  hs=fs.getbbox('H');hs=hs[3]-hs[1];hb=fb.getbbox('H');hb=hb[3]-hb[1];y=70;it=[];wmax=0;R_=[]
  for row in rows:
    big=any(w[2] for w in row);base=y+(hb if big else hs);x=0;r_=[]
    for w,t,s in row:
      f=fb if s else fs;tx=w.upper() if s else w;tr=1.5 if s else 2.6;n=0
      for a,ch in enumerate(tx):
        if ch!=' ':
          g,px,py,hh=glyph(ch,f);xk=x+f.getlength(tx[:a+1])-f.getlength(ch)+tr*a
          r_.append([g,xk-px,base-hh-py,t-M0,n,s,xk+f.getlength(ch)/2,base-hh/2]);n+=1
      x+=f.getlength(tx)+tr*(len(tx)-1)+(30 if s else 24)
    wr=x-24;wmax=max(wmax,wr);R_.append((r_,wr));y=base+26
  sd=SIDE[q%len(SIDE)]
  for r_,wr in R_:
    o={'L':0,'R':wmax-wr,'C':(wmax-wr)/2}[sd]
    for g in r_: g[1]+=o;g[6]+=o;it.append(g)
  _t=min(g[3] for g in it);LN.append((it,_t,stop(_t,end-M0),wmax,y-26,sd))
def mat(w,h,sd,u,ex):
  # panel -> picture: near edge at the frame side, far edge shrinking towards the horizon
  n,f=(1.0,.80) if sd!='C' else (1.,1.);wd=w*(.93 if sd!='C' else 1)
  if sd=='L': X0,X1,a,b=78,78+wd,n,f
  elif sd=='R': X0,X1,a,b=W-78-wd,W-78,f,n
  else: X0,X1,a,b=(W-wd)/2,(W+wd)/2,1,1
  oy=0 if sd!='C' else 40
  P=np.float32([[X0,HOR+(70-HOR)*a+oy],[X1,HOR+(70-HOR)*b+oy],[X1,HOR+(h-HOR)*b+oy],[X0,HOR+(h-HOR)*a+oy]])
  z=1+.035*u+.55*ex**2;c=np.float32([W/2,HOR if sd!='C' else 220]);P=c+(P-c)*z
  return cv2.getPerspectiveTransform(np.float32([[40,70],[40+w,70],[40+w,h],[40,h]]),P.astype('float32'))
eo=lambda p:1-(1-p)**3
def put(L,g,x,y,z,cx,cy,a):
  # scale about the letter centre
  A=np.float32([[z,0,40+cx+(x-cx)*z],[0,z,cy+(y-cy)*z]]);h,w=g.shape
  x0,y0=int(A[0,2])-1,int(A[1,2])-1;x1,y1=x0+int(w*z)+3,y0+int(h*z)+3;A[0,2]-=x0;A[1,2]-=y0
  m=cv2.warpAffine(g,A,(x1-x0,y1-y0))*a
  X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x1,L.shape[1]),min(y1,L.shape[0])
  if X1>X0 and Y1>Y0: L[Y0:Y1,X0:X1]=np.maximum(L[Y0:Y1,X0:X1],m[Y0-y0:Y1-y0,X0-x0:X1-x0])
BLOOD=np.float32([24,14,186]);KO=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
KE=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))
def text(o,i):
  t=i/FPS
  for it,ts,end,w,h,sd in LN:
    if not ts-.03<=t<end: continue
    C=np.zeros((PH_,W,1),'float32')[...,0];R=C.copy();d=1 if sd!='R' else -1
    for g,x,y,tw,n,s,cx,cy in it:
      p=(t-(tw-.03)-n*(.016 if s else .010))/(.20 if s else .15)
      if p<=0: continue
      p=min(p,1);e=eo(p)
      if s:
        put(R,g,x+d*46*(1-e),y,.55+.45*e+.07*np.sin(np.pi*p),cx+d*46*(1-e),cy,min(1,p*2.2))
      else: put(C,g,x+d*30*(1-e),y,.6+.4*e,cx+d*30*(1-e),cy,min(1,p*2))
    ex=np.clip(1-(end-t)/.13,0,1);u=(t-ts)/(end-ts);al=1-ex**1.5
    M=mat(w,h,sd,u,ex);wp=lambda a,M=M:cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_LINEAR)
    if ex>0: # leaves past the camera, with its own short blur
      Ms=[mat(w,h,sd,u,min(1,ex+k*.09)) for k in(-1,-.5,0,.5,1)];wp=lambda a:sum(cv2.warpPerspective(a,m,(W,H)) for m in Ms)/5
    c,r=wp(C),wp(R);m=np.maximum(c,r)
    ol=np.clip(cv2.GaussianBlur(np.maximum(cv2.dilate(r,KO),cv2.dilate(c,KE)),(0,0),.7),0,1)   # thin black outline
    sm=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA);sh=cv2.resize(np.clip(cv2.GaussianBlur(sm,(0,0),7)*.35,0,.28),(W,H))
    k=lambda a:a[...,None]*al
    o=o*(1-k(sh));o=o*(1-k(ol));o=o*(1-k(m))+BLOOD*k(m)
  return o
if __name__=='__main__':
  a,b_,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
  if len(sys.argv)>4:
    for k in sys.argv[4].split(','): cv2.imwrite(out%int(k),np.clip(text(cv2.imread('bg/%05d.png'%int(k)).astype('float32'),int(k))+.5,0,255).astype('uint8'))
    sys.exit()
  c=cv2.VideoCapture('fond/s_%05d.mp4'%a);X=np.zeros((2560,W,3),'uint8')
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1440x2560','-r','120','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-threads','1','-g','120','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
  for i in range(a,b_):
    ok,f=c.read();assert ok,i
    X[875:875+H]=np.clip(text(f.astype('float32'),i)+.5,0,255).astype('uint8');p.stdin.write(X.tobytes())
  p.stdin.close();sys.exit(p.wait())
