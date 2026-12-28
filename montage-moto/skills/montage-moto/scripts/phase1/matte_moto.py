# Detourage d'une vue sur la moto (guidon, reservoir, gants) : BiRefNet lite, une image sur 5
# modele : huggingface.co/onnx-community/BiRefNet_lite-ONNX -> m/birefnet_lite.onnx ; un seul a la fois (memoire)
import cv2,numpy as np,onnxruntime as ort,sys
P=sys.argv[1]   # nom du plan, ex. B
o=ort.SessionOptions();o.intra_op_num_threads=2;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession('m/birefnet_lite.onnx',o);n=s.get_inputs()[0].name
c=cv2.VideoCapture(f'w/{P}.mp4');i=0
while 1:
  ok,f=c.read()
  if not ok:break
  if i%5==0:
    x=cv2.resize(f,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype('float32')/255
    r=s.run(None,{n:((x-[.485,.456,.406])/[.229,.224,.225]).astype('float32').transpose(2,0,1)[None]})[-1][0,0]
    cv2.imwrite(f'w/m{P}_{i:03d}.png',cv2.resize(255/(1+np.exp(-r)),(1920,1080),interpolation=cv2.INTER_CUBIC).clip(0,255).astype('uint8'));print(i,flush=True)
  i+=1
