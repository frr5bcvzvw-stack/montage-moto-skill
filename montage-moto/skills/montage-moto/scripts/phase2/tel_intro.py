# Écran du téléphone sur un plan d'intro, suivi image par image vers l'avant : python tel_intro.py K J0
# J0 : image source où le contour PH2 de bike.py est bien calé (avant, la position de la moto suffit)
import sys;sys.path.insert(0,'.')
import cv2,numpy as np;from edl import *;from bike import PH2
from scipy.ndimage import gaussian_filter1d,median_filter
k,j0=int(sys.argv[1]),int(sys.argv[2]);z=np.load(f'tr/b{k}.npz');J=z['J'];q=z['R'];g=~np.isnan(q[:,0]);q=np.stack([np.interp(J,J[g],q[g,c]) for c in range(6)],1)
# même nettoyage que dans comp.py : points isolés retirés, léger lissage
r=np.float32([1100,700,1]);y=np.stack([q[:,:3]@r,q[:,3:]@r],1);bad=np.abs(y-median_filter(y,(9,1))).max(1)>25
if bad.any() and not bad.all(): q=np.stack([np.interp(J,J[~bad],q[~bad,c]) for c in range(6)],1)
q=gaussian_filter1d(q,1.0,axis=0).reshape(-1,2,3)
Q=np.stack([cv2.transform(PH2[None],np.float32(a))[0] for a in q]);s=j0-J[0];c=cv2.VideoCapture(f'w/{S[k][1]}.mp4');c.set(1,j0);g=cv2.cvtColor(c.read()[1],6);p0=Q[s].copy();lk=dict(winSize=(31,31),maxLevel=4)
Q[:s]=np.nan   # avant J0, comp.py garde la position lissée de la moto
for n in range(s+1,len(J)):
  ok,f=c.read()
  if not ok:break
  f=cv2.cvtColor(f,6);m=np.zeros(g.shape,'uint8');ce=p0.mean(0);cv2.fillConvexPoly(m,(ce+(p0-ce)*1.03).astype(int),255)
  p=cv2.goodFeaturesToTrack(g,300,.005,6,mask=m);p2,a,_=cv2.calcOpticalFlowPyrLK(g,f,p,None,**lk);b,d,_=cv2.calcOpticalFlowPyrLK(f,g,p2,None,**lk)
  o=(a[:,0]&d[:,0]).astype(bool)&(np.abs(b-p).max((1,2))<1);h,i=cv2.estimateAffine2D(p[o],p2[o],ransacReprojThreshold=1.5)
  p0=cv2.transform(p0[None],h.astype('float32'))[0];Q[n]=p0;g=f
np.savez(f'tr/h{k}.npz',J=J,Q=Q);print('tel intro',S[k][0],len(J)-s)
