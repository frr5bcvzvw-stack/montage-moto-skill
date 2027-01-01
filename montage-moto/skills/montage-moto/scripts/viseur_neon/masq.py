import onnxruntime as ort,numpy as np,cv2,time
so=ort.SessionOptions();so.intra_op_num_threads=4;so.enable_cpu_mem_arena=False;so.enable_mem_pattern=False;s=ort.InferenceSession('m/bi.onnx',so);I=s.get_inputs()[0];print(I.name,I.shape,flush=True)
for w in open('masq.txt').read().split():
    if __import__('os').path.exists(f'masq/{w[0]}{int(w[1:]):04d}.png'): continue
    v,i=w[0],int(w[1:]);t=time.time();x=np.load(f'hd/{v}{i:04d}.npy').astype('float32')/65535
    z=(cv2.resize(x,(1024,1024),interpolation=cv2.INTER_AREA)-[.485,.456,.406])/[.229,.224,.225]
    m=s.run(None,{I.name:z.transpose(2,0,1)[None].astype('float32')})[-1][0,0];m=1/(1+np.exp(-m)) if m.min()<-.01 or m.max()>1.01 else m
    cv2.imwrite(f'masq/{v}{i:04d}.png',(cv2.resize(m,(1920,1080),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype('uint8'));print(w,round(time.time()-t,1),flush=True)
