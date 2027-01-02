import cv2,numpy as np
g=cv2.imread('w/logo_src.png',0); m=(g>128).astype('uint8')
n,l,s,c=cv2.connectedComponentsWithStats(m); k=np.isin(l,[i for i in range(1,n) if s[i,4]>800])
g=np.where(cv2.dilate(k.astype('uint8'),np.ones((5,5)))>0,g,0).astype('uint8')
ys,xs=np.where(g>40); g=g[ys.min()-3:ys.max()+4,xs.min()-3:xs.max()+4]
b=cv2.resize(g,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).astype(float)
b=np.clip((cv2.GaussianBlur(b,(0,0),1)-127)*2.2+127,0,255)
for n,col in dict(ink=(18,17,17),white=(243,245,246),red=(34,20,196)).items():
    o=np.zeros(b.shape+(4,),'uint8');o[...,:3]=col;o[...,3]=b;cv2.imwrite(f'L/logo_{n}.png',o)
print(b.shape)
