# Phase 1 : place du casque pour chaque phrase -> w/edges.json (a lancer avant comp.py)
import json,cv2,numpy as np
from montage import *
W,H=1440,810; out=[]
for g in G:
    t0=min(r[1] for r in g['L']+g['Rr'])-M0; t1=min(g['end']-M0,CUT[-1]/FPS); L=[];Rr=[]
    if g.get('B'): out.append([0,W]); continue
    for t in np.linspace(t0+.05,t1-.05,5):
        i=int(t*FPS);k=shot(i);c=cv2.VideoCapture(f'w/m{SH[k]}.mkv');c.set(1,i-CUT[k]);ok,m=c.read()
        if not ok: print("not yet",i); continue
        M=cv2.getRotationMatrix2D((W*.5,H*.02),0,Z0[SH[k]]+.02)@np.array([[.75,0,0],[0,.75,0],[0,0,1]]);a=cv2.warpAffine(m[...,0],M,(W,H))
        x=np.where((a[60:330,100:1300]>128).sum(0)>25)[0]+100; r=a[60:330]; cx=W//2
        # widest run through the helmet
        _,lb,st,_c=cv2.connectedComponentsWithStats((r>128).astype('uint8'))
        if len(st)<2: print("empty matte",i); continue
        j=1+np.argmax(st[1:,4]); xs=np.where((lb==j).sum(0)>40)[0]
        if len(xs)<2: print("thin",i); continue
        L.append(int(xs[0]));Rr.append(int(xs[-1]))
    if not L: L,Rr=[590],[870]
    out.append([int(np.percentile(L,25)),int(np.percentile(Rr,75))]); print(g['L'][0][0],g['Rr'][0][0],L,Rr)
json.dump(out,open('w/edges.json','w'))
