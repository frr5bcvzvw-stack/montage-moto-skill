import sys,cv2,numpy as np,onnxruntime as ort,subprocess,time
a,b=int(sys.argv[1]),int(sys.argv[2]); W,H=1920,1080; warm=12
o=ort.SessionOptions(); o.intra_op_num_threads=int(sys.argv[3])
s=ort.InferenceSession('m/rvm_resnet50_fp32.onnx',o,providers=['CPUExecutionProvider'])
rec=[np.zeros((1,1,1,1),'float32')]*4; ds=np.array([0.3],'float32')
c=cv2.VideoCapture(''+sys.argv[4]+''); st=max(0,a-warm)
for _ in range(st): c.grab()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','120','-i','-','-c:v','ffv1',f'w/{sys.argv[5]}_{a:04d}.mkv'],stdin=subprocess.PIPE)
t=time.time()
for i in range(st,b):
    ok,f=c.read()
    if not ok: break
    x=cv2.cvtColor(f,cv2.COLOR_BGR2RGB).transpose(2,0,1)[None].astype('float32')/255
    r=s.run(['pha','r1o','r2o','r3o','r4o'],{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':ds}); rec=r[1:]
    if i>=a: p.stdin.write((r[0][0,0]*255).round().astype('uint8').tobytes())
    if (i-st)%30==29: print(a,i,f'{(time.time()-t)/(i-st+1):.2f}s/f',flush=True)
p.stdin.close(); p.wait()
