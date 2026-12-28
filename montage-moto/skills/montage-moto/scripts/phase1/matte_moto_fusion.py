# Remplit les images entre deux masques de matte_moto.py (flux optique)
import cv2,numpy as np,glob,subprocess,sys
P=sys.argv[1]   # nom du plan, ex. B
f=sorted(glob.glob(f'w/m{P}_???.png'));ks=[int(x[-7:-4]) for x in f];m=[cv2.imread(x,0) for x in f]
c=cv2.VideoCapture(f'w/{P}.mp4')
# carry each key mask to the frames between with optical flow, blending from both sides
N=int(c.get(7));g=[];cv2.setNumThreads(2)
for i in range(N): g.append(cv2.resize(cv2.cvtColor(c.read()[1],cv2.COLOR_BGR2GRAY),(480,270),interpolation=cv2.INTER_AREA))
d=cv2.DISOpticalFlow_create(1);yy,xx=np.mgrid[0:270,0:480].astype('float32')
def move(k,i):
  if ks[k]==i:return m[k].astype('float32')
  fl=d.calc(g[i],g[ks[k]],None);mx=cv2.resize((xx+fl[...,0]+.5)*4-.5,(1920,1080));my=cv2.resize((yy+fl[...,1]+.5)*4-.5,(1920,1080))
  return cv2.remap(m[k],mx,my,1,borderMode=cv2.BORDER_REPLICATE).astype('float32')
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt gray -s 1920x1080 -r 120 -i - -c:v ffv1 w/m{P}.mkv'.split(),stdin=subprocess.PIPE)
for i in range(N):
  k=min(i//5,len(ks)-1);k2=min(k+1,len(ks)-1);w=(i-ks[k])/5 if k2>k else 0
  p.stdin.write((move(k,i)*(1-w)+(move(k2,i)*w if w else 0)).clip(0,255).astype('uint8').tobytes())
p.stdin.close();p.wait();print(P,N)
