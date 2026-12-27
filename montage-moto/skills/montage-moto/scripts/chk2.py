import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);p=None;d=[]
while 1:
    ok,f=c.read()
    if not ok:break
    g=cv2.resize(f[1300:1680],(360,95)).astype('float32')
    if p is not None:d.append(abs(g-p).mean())
    p=g
d=np.array(d);print('median',np.median(d),'duplicates',(d<.05).sum(),'cuts+joins',d[[638,655,1277,1306,1916,1945]],'top',np.argsort(-d)[:8],np.sort(-d)[:8])
