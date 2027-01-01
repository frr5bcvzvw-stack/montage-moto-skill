# detourage du pilote (RVM), une image sur deux, moyenne entre les deux
import sys,cv2,numpy as np,onnxruntime as ort,os
W,H=1440,810; o=ort.SessionOptions(); o.intra_op_num_threads=2
s=ort.InferenceSession('m/rvm_resnet50_fp32.onnx',o,providers=['CPUExecutionProvider'])
for n in sys.argv[1:]:
    V=np.memmap(f'w/{n}.raw','uint16','r').reshape(-1,H,W,3); N=len(V); M=np.zeros((N,H,W),'uint8'); rec=[np.zeros((1,1,1,1),'float32')]*4
    def run(i):
        global rec
        x=(V[i].astype('float32')/65535)**1.15
        r=s.run(['pha','r1o','r2o','r3o','r4o'],{'src':x.transpose(2,0,1)[None],'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([.35],'float32')}); rec=r[1:]; return (r[0][0,0]*255).round().clip(0,255).astype('uint8')
    for k in range(16,0,-3): run(k)
    for i in range(0,N,2):
        M[i]=run(i)
        if i: M[i-1]=(M[i].astype('uint16')+M[i-2]+1)//2
    if N%2==0: M[-1]=M[-2]
    M.tofile(f'w/{n}.mat'); print(n,N,flush=True)
