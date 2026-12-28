# plates on every source frame used: two overlapping crops of the upper part, kept in src pixels
import cv2,numpy as np,onnxruntime as ort,json,sys
sys.path.insert(0,'.');from edl import *
o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession('plm/p.onnx',o);n=s.get_inputs()[0].name
if __name__=='__main__':
  print(s.get_inputs()[0].shape,s.get_outputs()[0].shape)
def det(f,th=.12):
  out=[]
  for x0,y0,w in((0,0,1000),(460,0,1000),(920,0,1000),(0,0,1920)):
    c=f[y0:y0+w if w<1080 else 1080,x0:x0+w];sc=640/w;q=np.full((640,640,3),114,'uint8');r=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);q[:r.shape[0],:r.shape[1]]=r[:640,:640]
    p=s.run(None,{n:(q[...,::-1].astype('float32')/255).transpose(2,0,1)[None]})[0][0]
    p=p.T if p.shape[0]<p.shape[1] else p
    p=p[p[:,4]>th]
    for a,b,W,H,v in p[:,:5]: out.append((x0+a/sc,y0+b/sc,W/sc,H/sc,float(v)))
  k=[]
  for d in sorted(out,key=lambda d:-d[4]):
    if all(abs(d[0]-e[0])>.6*max(d[2],e[2]) or abs(d[1]-e[1])>.8*max(d[3],e[3]) for e in k): k.append(d)
  return [list(map(float,d)) for d in k]
