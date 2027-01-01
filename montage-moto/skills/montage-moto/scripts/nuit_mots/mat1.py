# detourage de l'extrait 1 (30 i/s)
import sys,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession('../m/rvm.onnx',o,providers=['CPUExecutionProvider'])
for n,d in (('E','e'),('F','j')):
    v=np.load(f'../sr/{d}.npy');r=[np.zeros((1,1,1,1),'float32')]*4;O=[]
    for i in [9,6,3]+list(range(len(v))):
        q=s.run(['pha','r1o','r2o','r3o','r4o'],dict(src=(v[i].astype('float32')/255).transpose(2,0,1)[None],r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.float32([.35])));r=q[1:];O.append((q[0][0,0]*255).astype('uint8'))
    np.stack(O[3:]).tofile(f'w/{n}.mat');print(n,v.shape)
