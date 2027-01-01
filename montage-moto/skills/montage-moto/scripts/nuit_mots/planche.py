import cv2,glob,sys,numpy as np
sys.path.insert(0,'../coul');from essais import sdr
d,o,nc,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);L=[]
for f in sorted(glob.glob(d+'/*.png')):
    x=(sdr(cv2.imread(f,-1)[...,::-1].astype('float32')/65535)[...,::-1]*255).astype('uint8');x=cv2.resize(x,(w,w*9//16),interpolation=3);cv2.putText(x,f[-10:-4],(4,w*9//16-6),0,.45,(0,255,255),1);L.append(x)
while len(L)%nc:L.append(L[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(L[k:k+nc]) for k in range(0,len(L),nc)]),[1,90])
