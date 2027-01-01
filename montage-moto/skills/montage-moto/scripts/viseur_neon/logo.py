import cv2,numpy as np,onnxruntime as ort,sys,os,time
k,n=int(sys.argv[1]),int(sys.argv[2])
tr=cv2.imread('look/m_tr.png',0);bl=cv2.imread('look/m_bl.png',0)
def boites(m,bs):
    o=m*0
    for a,b,c,d in bs:o[b:d,a:c]=m[b:d,a:c]
    return o
tr=boites(tr,[(936,82,998,144),(848,179,998,207)]); K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
tr=cv2.dilate(tr,K);bl=cv2.dilate(bl,K)
so=ort.SessionOptions();so.intra_op_num_threads=2;s=ort.InferenceSession('m/lama.onnx',so,providers=['CPUExecutionProvider']);I=[i.name for i in s.get_inputs()]
def run(im,m,x0,y0):
    R=im[y0:y0+512,x0:x0+512][...,::-1].astype('float32')/255; M=(m[y0:y0+512,x0:x0+512]>0).astype('float32')
    y=s.run(None,{I[0]:R.transpose(2,0,1)[None],I[1]:M[None,None]})[0][0].transpose(1,2,0)
    if y.max()<2:y=y*255
    a=cv2.GaussianBlur(M,(0,0),1.1)[...,None]; a=np.maximum(a,M[...,None]*.999)
    o=im.copy().astype('float32'); o[y0:y0+512,x0:x0+512]=o[y0:y0+512,x0:x0+512]*(1-a)+y[...,::-1]*a
    return o.clip(0,255).round().astype('uint8')
t=time.time()
for c,i in enumerate(range(64,359)):
    if i%n!=k: continue
    im=cv2.imread(f'B/{i+1:04d}.png')
    if i<270: im=run(im,tr,568,0)
    if i>=271: im=run(im,bl,0,96)
    cv2.imwrite(f'Bc/{i:04d}.png',im)
print('fini',k,round(time.time()-t))
