import sys,onnxruntime as ort,numpy as np
from PIL import Image
import os,glob
i=sys.argv[1]
o=ort.SessionOptions(); o.enable_cpu_mem_arena=False; o.enable_mem_pattern=False
f=glob.glob(os.path.expanduser('~/.rembg/**/birefnet-general.onnx'),recursive=True)+glob.glob(os.path.expanduser('~/.u2net/**/birefnet-general.onnx'),recursive=True)
s=ort.InferenceSession(f[0],o,providers=['CPUExecutionProvider'])
im=Image.open(f'w/p{i}.jpg').convert('RGB')
a=np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255
a=((a-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
r=s.run(None,{s.get_inputs()[0].name:a})[0][0,0]
r=1/(1+np.exp(-r)); r=(r-r.min())/(r.max()-r.min())
Image.fromarray((r*255).astype('uint8')).resize(im.size,Image.LANCZOS).save(f'w/m{i}.png')
