# look.sh OUT list1 list2 list3
o=$1;shift;rm -f o/*.png
for l in "$@"; do python comp.py 0 0 o/%05d.png $l & done; wait
python -c "
import cv2,numpy as np,glob
f=sorted(glob.glob('o/*.png'));I=[cv2.resize(cv2.imread(x),(960,540),interpolation=cv2.INTER_AREA) for x in f]
[cv2.putText(a,x[-9:-4],(8,530),0,.7,(0,255,0),2) for a,x in zip(I,f)]
if len(I)%2: I.append(I[-1]*0)
cv2.imwrite('$o',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]))"
