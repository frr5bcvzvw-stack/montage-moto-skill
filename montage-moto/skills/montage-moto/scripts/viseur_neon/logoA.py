import re;src=open('py/logo.py').read().split("t=time.time()")[0];exec(src)
g=np.array([cv2.imread(f'A/{i+1:04d}.png')[438:842].min(2).astype('float32') for i in range(284,309)]);r=np.median(g,0);m=((r-cv2.GaussianBlur(r,(0,0),9))>20).astype('uint8');z=m*0;z[276:322,52:98]=m[276:322,52:98];z[336:374,52:156]=m[336:374,52:156]
m0=cv2.resize(z,(1280,718),interpolation=cv2.INTER_NEAREST)
for i in range(266,308):
    if i%n!=k: continue
    im=cv2.imread(f'A/{i+1:04d}.png')[438:842];p=cv2.copyMakeBorder(im,108,0,0,0,cv2.BORDER_REFLECT)
    M=cv2.dilate(z,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7) if i>281 else (11,11)));M=cv2.copyMakeBorder(M*255,108,0,0,0,cv2.BORDER_CONSTANT)
    cv2.imwrite(f'Ac/{i:04d}.png',run(p,M,0,0)[108:])
