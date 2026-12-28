# bash look.sh PLANCHE.jpg 700,1900 2500,3000 : images fixes avec paroles, une liste par processus
o=$1;shift;mkdir -p bg o
for l in "$@"; do (python comp.py 0 0 bg/%05d.png $l && python paroles.py 0 0 o/%05d.png $l) & done; wait
python - "$o" "$@" <<'P'
import cv2,numpy as np,sys
f=sorted(int(i) for l in sys.argv[2:] for i in l.split(','));I=[cv2.resize(cv2.imread('o/%05d.png'%x),(960,540),interpolation=cv2.INTER_AREA) for x in f]
[cv2.putText(a,str(x),(8,530),0,.7,(0,255,0),2) for a,x in zip(I,f)]
if len(I)%2: I.append(I[-1]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]))
P
