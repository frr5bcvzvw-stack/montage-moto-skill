# detourage RVM en 1440x810, une image sur deux ; l'autre est remplie par flux optique (moyenne des deux voisines)
import sys,cv2,numpy as np,onnxruntime as ort,subprocess,time
n,N=sys.argv[1],int(sys.argv[2]); W,H=1440,810
o=ort.SessionOptions(); o.intra_op_num_threads=2
s=ort.InferenceSession('m/rvm_resnet50_fp32.onnx',o,providers=['CPUExecutionProvider'])
rec=[np.zeros((1,1,1,1),'float32')]*4; ds=np.array([0.4],'float32'); cv2.setNumThreads(2)
c=cv2.VideoCapture(f'w/{n}.mp4'); F=[]
while len(F)<N:
    ok,f=c.read(); assert ok,(n,len(F)); F.append(cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA))
def run(f):
    global rec
    x=f[...,::-1].transpose(2,0,1)[None].astype('float32')/255
    r=s.run(['pha','r1o','r2o','r3o','r4o'],{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':ds}); rec=r[1:]
    return (r[0][0,0]*255).round().clip(0,255).astype('uint8')
for k in range(12,0,-2): run(F[k])        # mise en route
d=cv2.DISOpticalFlow_create(1); yy,xx=np.mgrid[0:H//3,0:W//3].astype('float32')
sm=lambda f:cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(W//3,H//3),interpolation=cv2.INTER_AREA)
def move(m,gi,gk):
    fl=d.calc(gi,gk,None); mx=cv2.resize((xx+fl[...,0]+.5)*3-.5,(W,H)); my=cv2.resize((yy+fl[...,1]+.5)*3-.5,(W,H)); return cv2.remap(m,mx,my,1,borderMode=cv2.BORDER_REPLICATE).astype('float32')
p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt gray -s {W}x{H} -r 120 -i - -c:v ffv1 w/t{n}.mkv'.split(),stdin=subprocess.PIPE)
t=time.time(); pm=None
for i in range(0,N,2):
    m=run(F[i])
    if i: g=sm(F[i-1]); p.stdin.write((.5*move(pm,g,sm(F[i-2]))+.5*move(m,g,sm(F[i]))).clip(0,255).astype('uint8').tobytes())
    p.stdin.write(m.tobytes()); pm=m
if N%2==0: p.stdin.write(pm.tobytes())
p.stdin.close(); p.wait(); print(n,N,f'{(time.time()-t)/N:.2f}s/image',flush=True)
