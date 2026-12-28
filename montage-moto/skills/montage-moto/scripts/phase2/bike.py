# bike pose in every used frame, relative to one annotated reference frame
import sys;sys.path.insert(0,'.')
import cv2,json;from edl import *
from scipy.ndimage import gaussian_filter1d,median_filter
cv2.setNumThreads(1);sift=cv2.SIFT_create(2500,contrastThreshold=.015)
POLY1=np.float32([[-60,790],[230,760],[440,735],[446,480],[500,452],[720,432],[765,480],[805,690],[900,650],[950,598],[1100,560],[1250,578],[1440,592],[1690,612],[1900,700],[2100,900],[2100,1300],[-60,1300]])
PH1=np.float32([[460,482],[736,446],[822,976],[566,1030]]);PH2=np.float32([[540,105],[690,68],[772,388],[632,418]])
def feat(g,m=None):
  h=cv2.resize(g,(960,540),interpolation=cv2.INTER_AREA);p,d=sift.detectAndCompute(cv2.createCLAHE(3,(8,8)).apply(h),None if m is None else cv2.resize(m,(960,540)))
  return np.float32([q.pt for q in p]).reshape(-1,2)*2,d
def refm(n,polys,ex):
  g=cv2.imread(f'ref{n}.png',0);m=np.zeros(g.shape,'uint8')
  for p in polys: cv2.fillPoly(m,[p.astype(int)],255)
  for p in ex: cv2.fillPoly(m,[p.astype(int)],0)
  return feat(g,m)
if __name__=='__main__':
  k=int(sys.argv[1]);n=2 if S[k][0] in('g1','g2') else 1
  if n==1: P,DR=refm(1,[POLY1],[np.float32([[485,620],[755,560],[815,970],[570,1022]]),np.float32([[1000,760],[1240,760],[1230,900],[1000,900]]),np.float32([[-60,700],[320,700],[320,1300],[-60,1300]])])
  else: P,DR=refm(2,[np.float32([[530,60],[720,50],[800,180],[1300,120],[1500,380],[1380,560],[1340,1080],[720,1080],[610,620],[600,420]])],[np.float32([[560,170],[715,140],[770,385],[640,415]])])
  v=S[k][1];a=int(src(CUT[k],k)[0]);b=int(src(CUT[k+1]-1,k)[0])+3
  c=cv2.VideoCapture(f'w/{v}.mp4');c.set(1,a);bf=cv2.BFMatcher();R=[];J=[];C=[]
  for j in range(a,b+1):
    ok,f=c.read()
    if not ok:break
    J.append(j)
    p,d=feat(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY));h=None;ni=0
    if d is not None and len(d)>10:
      m=[x for x,y in bf.knnMatch(DR,d,k=2) if x.distance<.75*y.distance]
      if len(m)>=8:
        A=P[[x.queryIdx for x in m]];B_=p[[x.trainIdx for x in m]]
        h,i=cv2.estimateAffine2D(A,B_,ransacReprojThreshold=14,maxIters=4000,confidence=.999)
        ni=0 if h is None else int(i.sum())
        if h is not None:
          s=np.linalg.svd(h[:,:2])[1]
          if ni<9 or s[0]>2.2 or s[1]<.35 or s[0]/s[1]>1.6 or np.linalg.det(h[:,:2])<0: h=None
    R.append(np.full(6,np.nan) if h is None else h.ravel());C.append(ni if h is not None else 0)
  R=np.array(R);C=np.array(C);ok=C>0
  np.savez(f'tr/b{k}.npz',J=J,R=R,C=C);print('moto',S[k][0],len(J),'trouvees',int(ok.sum()),'points min/med',C.min(),int(np.median(C)),flush=True)
