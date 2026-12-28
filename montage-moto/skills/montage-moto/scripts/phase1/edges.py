# bord gauche et droit du pilote a chaque hauteur, pour chaque phrase -> w/edges.npy
import cv2,numpy as np
from montage import *
W,H=1440,810; out=[]
for g in G:
    t0=min(r[1] for r in g['L']+g['Rr'])-M0; t1=min(g['end']-M0,CUT[-1]/FPS); L=[];Rr=[]
    for t in np.linspace(t0+.05,t1-.05,7):
        i=int(t*FPS);k=shot(i);c=cv2.VideoCapture(f'w/m{SH[k]}.mkv');c.set(1,i-CUT[k]);ok,m=c.read()
        if not ok: continue
        r=W/m.shape[1];M=cv2.getRotationMatrix2D((W*.5,H*.02),0,Z0[SH[k]]+.02)@np.array([[r,0,0],[0,r,0],[0,0,1]]);a=(cv2.warpAffine(m[...,0],M,(W,H))>110).astype('uint8')
        a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((9,9)));_,lb,st,_c=cv2.connectedComponentsWithStats(a)
        if len(st)<2: continue
        a=lb==1+np.argmax(st[1:,4]);any_=a.any(1);L.append(np.where(any_,a.argmax(1),W//2));Rr.append(np.where(any_,W-1-a[:,::-1].argmax(1),W//2))
    if not L: print('pas encore',(g['L']+g['Rr'])[0][0]);L,Rr=[np.full(H,590)],[np.full(H,870)]
    out.append([np.percentile(L,8,axis=0),np.percentile(Rr,92,axis=0)])
np.save('w/edges.npy',np.array(out))
