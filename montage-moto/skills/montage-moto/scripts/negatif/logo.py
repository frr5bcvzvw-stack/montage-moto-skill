import cv2,numpy as np
# traits du logo : pixels restes clairs sur toute la periode
out={}
for n,a,b,box in ((1,22.0,24.9,'d'),(1,13.7,16.5,'g'),(2,18.6,24,'d'),(2,10,15.5,'g')):
    c=cv2.VideoCapture(f'src/c{n}.mov');c.set(1,int(a*30));L=[]
    for _ in range(int((b-a)*30)):
        L.append(cv2.cvtColor(c.read()[1],6))
    p=np.percentile(np.array(L[::3]),12,axis=0)
    m=np.zeros_like(p,'uint8'); y0,y1,x0,x1=(70,220,840,1010) if box=='d' else (300,450,70,240)
    m[y0:y1,x0:x1]=(p[y0:y1,x0:x1]>150)*255
    ys,xs=np.where(m); print(n,box,xs.min(),xs.max(),ys.min(),ys.max(),(m>0).sum())
    k=(n,box); m=cv2.dilate(m,np.ones((9,9),'uint8')); cv2.imwrite(f'w/logo_{n}{box}.png',m)
