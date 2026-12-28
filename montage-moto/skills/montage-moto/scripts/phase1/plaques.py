# plaques sur un plan : 1 image sur 4, plusieurs recadrages
import cv2,numpy as np,onnxruntime as ort,json,sys
o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession('plm/p.onnx',o);n=s.get_inputs()[0].name
def det(f,th=.15):
  out=[]
  for x0,y0,w in((0,0,960),(480,0,960),(960,0,960),(0,300,780),(570,300,780),(1140,300,780),(0,0,1920)):
    c=f[y0:min(1080,y0+w),x0:x0+w];sc=640/w;q=np.full((640,640,3),114,'uint8');r=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);q[:r.shape[0],:r.shape[1]]=r[:640,:640]
    p=s.run(None,{n:(q[...,::-1].astype('float32')/255).transpose(2,0,1)[None]})[0][0];p=p.T if p.shape[0]<p.shape[1] else p;p=p[p[:,4]>th]
    for a,b,W,H,v in p[:,:5]:out.append((x0+a/sc,y0+b/sc,W/sc,H/sc,float(v)))
  k=[]
  for d in sorted(out,key=lambda d:-d[4]):
    if all(abs(d[0]-e[0])>.6*max(d[2],e[2]) or abs(d[1]-e[1])>.8*max(d[3],e[3]) for e in k):k.append(d)
  return [list(map(float,d)) for d in k]
if __name__=='__main__':
  for v in sys.argv[1:]:
    c=cv2.VideoCapture(f'w/{v}.mp4');D={};i=0
    while 1:
      ok,f=c.read()
      if not ok:break
      if i%4==0:D[i]=det(f)
      i+=1
    json.dump(D,open(f'tr/pl_{v}.json','w'));print(v,i,'images',sum(map(len,D.values())),'detections',flush=True)
