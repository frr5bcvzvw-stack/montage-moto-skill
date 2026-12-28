# phone screen corners from the edges of its bright map, seeded by the bike pose
import sys;sys.path.insert(0,'.')
import cv2,numpy as np;from edl import *;from bike import PH1
from scipy.ndimage import gaussian_filter1d,median_filter
cv2.setNumThreads(1);k=int(sys.argv[1]);z=np.load(f'tr/b{k}.npz');J=z['J'];q=z['R'];g=~np.isnan(q[:,0]);q=np.stack([np.interp(J,J[g],q[g,c]) for c in range(6)],1).reshape(-1,2,3)
MAP=np.float32([[479,610],[750,560],[822,976],[566,1030]])
c=cv2.VideoCapture(f'w/{S[k][1]}.mp4');c.set(1,int(J[0]))
def line(u,v):  # v = a*u+b, robust
  if len(u)<14: return None
  m=np.ones(len(u),bool)
  for th in(12,5,3):
    if m.sum()<10: return None
    a=np.polyfit(u[m],v[m],1);m=np.abs(np.polyval(a,u)-v)<th
  return a if m.sum()>=max(10,.35*len(u)) else None
Q=np.full((len(J),8),np.nan);HQ=Q.copy();NI=np.zeros(len(J),int)
sf=cv2.SIFT_create(1500,contrastThreshold=.01);bf=cv2.BFMatcher();ref=cv2.imread('ref1.png',0)
HEAD=np.float32([[438,478],[500,440],[720,425],[765,480],[775,556],[470,606]]);FOOT=np.float32([[560,985],[820,925],[830,985],[570,1040]])
rm=np.zeros(ref.shape,'uint8');cv2.fillPoly(rm,[HEAD.astype(int)],255);cv2.fillPoly(rm,[FOOT.astype(int)],255);RP,RD=sf.detectAndCompute(ref,rm);RP=np.float32([p.pt for p in RP])
def head(f,a):
  P=cv2.transform(PH1[None],np.float32(a))[0];x0,y0=np.maximum(P.min(0)-120,0).astype(int);x1,y1=np.minimum(P.max(0)+120,[1920,1080]).astype(int)
  if y1-y0<40: return None,0
  p,d=sf.detectAndCompute(cv2.cvtColor(f[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY),None)
  if d is None or len(d)<8: return None,0
  p=np.float32([q.pt for q in p])+[x0,y0];pr=cv2.transform(RP[None],np.float32(a))[0];m=[]
  for M in bf.knnMatch(RD,d,k=3):
    for x in M[:1]:
      if (len(M)<2 or x.distance<.86*M[1].distance) and np.hypot(*(p[x.trainIdx]-pr[x.queryIdx]))<150: m.append(x)
  if len(m)<6: return None,0
  A=np.float32([RP[x.queryIdx] for x in m]);B=np.float32([p[x.trainIdx] for x in m]);h,i=cv2.estimateAffinePartial2D(A,B,ransacReprojThreshold=4,maxIters=5000,confidence=.999)
  if h is None or i.sum()<6 or not .4<np.hypot(h[0,0],h[1,0])<2: return None,0
  return cv2.transform(PH1[None],h.astype('float32'))[0].ravel(),int(i.sum())
for n in range(len(J)):
  ok,f=c.read();h,NI[n]=head(f,q[n]);HQ[n]=np.nan if h is None else h;P=cv2.transform(MAP[None],np.float32(q[n]))[0]
  x0,y0=np.maximum(P.min(0)-110,0).astype(int);x1,y1=np.minimum(P.max(0)+110,[1920,1080]).astype(int)
  if y1-y0<50 or x1-x0<80: continue
  r=f[y0:y1,x0:x1].astype('int16');m=((r[...,2]>172)&(r[...,1]>125)&(r[...,0]>125)&(r[...,2]>=r[...,0]-12)).astype('uint8')
  m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)));m=cv2.morphologyEx(cv2.copyMakeBorder(m,40,40,40,40,0),cv2.MORPH_CLOSE,np.ones((31,31)))[40:-40,40:-40]
  nl,L,st,_=cv2.connectedComponentsWithStats(m)
  if nl<2: continue
  b=1+int(np.argmax(st[1:,4]))
  if st[b,4]<3500: continue
  m=L==b;ys=np.where(m.sum(1)>30)[0];xs=np.where(m.sum(0)>6)[0]
  if len(ys)<20 or len(xs)<60: continue
  l=m.argmax(1)[ys];rr=m.shape[1]-1-m[:,::-1].argmax(1)[ys];t=m.argmax(0)[xs];s=slice(8,max(9,len(ys)-30))
  A=line(ys[s].astype(float),l[s].astype(float));B_=line(ys[s].astype(float),rr[s].astype(float));w=len(xs);C=line(xs[w//8:-w//8].astype(float),t[w//8:-w//8].astype(float))
  if A is None or B_ is None or C is None: continue
  X=lambda a:(lambda y:np.array([a[0]*y+a[1],y]))((C[0]*a[1]+C[1])/(1-C[0]*a[0]))
  tl,tr=X(A),X(B_);W=np.hypot(*(tr-tl));sc=W/276
  if not .45<sc<2.2: continue
  dl=np.array([A[0],1])/np.hypot(A[0],1);dr=np.array([B_[0],1])/np.hypot(B_[0],1)
  Q[n]=np.array([tl-dl*130*sc,tr-dr*116*sc,tr+dr*424*sc,tl+dl*432*sc]).ravel()+np.tile([x0,y0],4)
P0=np.stack([cv2.transform(PH1[None],np.float32(a))[0].ravel() for a in q])
hv=~np.isnan(HQ[:,0]);lv=~np.isnan(Q[:,0]);near=hv&lv&(np.abs(np.nan_to_num(Q-HQ)).max(1)<34)
# header fit gives the place; the edges refine it wherever both agree
F=np.where(near[:,None],Q*.6+HQ*.4,HQ);only=lv&~hv;F[only]=Q[only]
o=F-P0;ok=~np.isnan(o[:,0])&(np.abs(np.nan_to_num(o)).max(1)<190)
def fill(o,ok): return np.stack([np.interp(J,J[ok],o[ok,i]) for i in range(8)],1)
if ok.sum()>5:
  # work on the measured place itself: the phone shakes apart from the handlebar
  y=P0+fill(o,ok);md=np.stack([median_filter(y[:,i],7) for i in range(8)],1);good=ok&(np.abs(y-md).max(1)<13)
  o=gaussian_filter1d(P0+fill(F-P0,good),.8,axis=0)-P0 if good.sum()>5 else y-P0
else: o[:]=0;good=ok
np.savez(f'tr/h{k}.npz',J=J,Q=(P0+o).reshape(-1,4,2));print('tel',S[k][0],len(J),'bandeau',int(hv.sum()),'bords',int(lv.sum()),'accord',int(near.sum()),'gardes',int(good.sum()),'plus long trou',int(np.diff(np.r_[J[0],J[good],J[-1]]).max()),flush=True)
