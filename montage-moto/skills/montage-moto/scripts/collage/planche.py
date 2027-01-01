import sys,glob,cv2,numpy as np
sys.path.insert(0,'coul');from essais import sdr
fs=sorted(glob.glob(sys.argv[1]+'/*.png'));nc=int(sys.argv[3]);w=int(sys.argv[4]);L=[]
for f in fs:
    x=cv2.resize(cv2.imread(f,-1)[...,::-1].astype('float32')/65535,(w,w*9//16),interpolation=cv2.INTER_AREA);i=(sdr(x)[...,::-1]*255).round().astype('uint8').copy();cv2.putText(i,f.split('/')[-1][:-4],(6,18),0,.5,(0,255,255),1);L.append(i)
while len(L)%nc:L.append(L[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[k:k+nc]) for k in range(0,len(L),nc)]),[1,90])
