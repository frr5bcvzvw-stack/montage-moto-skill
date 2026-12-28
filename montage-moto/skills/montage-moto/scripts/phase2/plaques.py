import sys;sys.path.insert(0,'.')
from plate import *
k=int(sys.argv[1]);v=S[k][1];a=int(src(CUT[k],k)[0]);b=int(src(CUT[k+1]-1,k)[0])+3
c=cv2.VideoCapture(f'w/{v}.mp4');c.set(1,a);D={}
for j in range(a,b+1):
  ok,f=c.read()
  if not ok:break
  if (j-a)%3==0: D[j]=det(f)
json.dump(D,open(f'tr/p{k}.json','w'));print('plaques',S[k][0],len(D),flush=True)
