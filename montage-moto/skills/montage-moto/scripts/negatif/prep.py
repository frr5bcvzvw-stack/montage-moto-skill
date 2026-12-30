import sys,cv2,numpy as np,subprocess,onnxruntime as ort,time
from edl import *
cv2.setNumThreads(1)
def enc(path,w=W,h=H):
    return subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb48le -s {w}x{h} -r 120 -i - -vf scale=out_color_matrix=bt2020:out_range=pc:flags=accurate_rnd+full_chroma_int -pix_fmt yuv444p10le -c:v libx264 -preset ultrafast -crf 5 -threads 2 -colorspace bt2020nc -color_range pc {path}'.split(),stdin=subprocess.PIPE)
M=np.float32([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]])
def hlg(bgr):                       # SDR 709 (0..1) -> signal HLG bt2020
    l=np.clip(bgr[...,::-1],0,1)**2.3; l=l@M.T; y=l@np.float32([.2627,.678,.0593])
    g=.203*(1+.9*np.clip((y-.55)/.45,0,1)**1.5); yd=np.maximum(y*g,1e-6); s=l*g[...,None]*(yd**(1/1.2-1))[...,None]
    s=np.maximum(s,0); return np.where(s<=1/12,np.sqrt(3*s),.17883277*np.log(np.maximum(12*s-.28466892,1e-6))+.55991073).clip(0,1)
dis=cv2.DISOpticalFlow_create(1); yy,xx=np.mgrid[0:H,0:W].astype('float32')
gr=lambda f:cv2.resize((np.clip(f@np.float32([.3,.6,.1]),0,1)*255).astype('uint8'),(W//2,H//2),interpolation=cv2.INTER_AREA)
def flows(a,b):
    p,q=gr(a),gr(b); u=lambda f:cv2.resize(f,(W,H))*2
    return u(dis.calc(p,q,None)),u(dis.calc(q,p,None))
def mix(a,b,fl,t):
    if t<.02: return a
    if t>.98: return b
    f,g=fl; w=lambda i,m:cv2.remap(i,xx+m[...,0],yy+m[...,1],1,borderMode=cv2.BORDER_REPLICATE)
    return w(a,(1-t)*0-f*t)*(1-t)+w(b,-g*(1-t))*t
def run(k):
    i=IX[k];_,t0,n,a,v,_p=S[i]; nf=N[i]; o=enc(f'pl/{k}.mkv'); t=time.time()
    if n>4:
        cnt=int(np.ceil(nf*v))+2
        r=subprocess.Popen(f'ffmpeg -v error -threads 2 -ss {a} -i src/c{n}.mov -an -frames:v {cnt} -vf {'crop=2910:1637:465:0,' if k=='M' else ''}scale={W}:{H}:flags=lanczos+accurate_rnd:in_color_matrix=bt2020:in_range=tv,format=rgb48le -f rawvideo -'.split(),stdout=subprocess.PIPE)
        rd=lambda:np.frombuffer(r.stdout.read(W*H*6),'uint16').reshape(H,W,3)
        if v==1:
            for j in range(nf): o.stdin.write(rd().tobytes())
        else:
            f=lambda:rd().astype('float32')/65535
            A,B=f(),f();c=0;fl=flows(A,B)
            for j in range(nf):
                p=j*v
                while p>=c+1: A,B=B,f();c+=1;fl=flows(A,B)
                o.stdin.write((mix(A,B,fl,p-c).clip(0,1)*65535).astype('uint16').tobytes())
        r.kill()
    else:
        s=ort.SessionOptions();s.intra_op_num_threads=int(sys.argv[2]) if len(sys.argv)>2 else 1
        R=ort.InferenceSession('m/rife.onnx',s); f0=round(a*30); c=cv2.VideoCapture(f'src/c{n}.mov');c.set(1,f0)
        lm=None
        if n<3:
            lm=cv2.imread(f'w/logo_{n}{dict(G="g",K="d",S="g",Q="g")[k]}.png',0)
        def f():
            x=c.read()[1]
            return x if lm is None else cv2.inpaint(x,lm,5,cv2.INPAINT_TELEA)
        def mid(x,y):
            h,w=x.shape[:2]; ph,pw=-h%32,-w%32
            T=lambda z:cv2.copyMakeBorder(z,0,ph,0,pw,cv2.BORDER_REPLICATE)[...,::-1].transpose(2,0,1)[None].astype('float32')/255
            return R.run(None,{'img0':T(x),'img1':T(y),'timestep':np.float32([.5])})[0][0].transpose(1,2,0)[:h,:w,::-1]
        def up(z):
            z=z.astype('float32')/(255 if z.dtype==np.uint8 else 1); z=cv2.resize(z,(W,H),interpolation=cv2.INTER_LANCZOS4).clip(0,1)
            z=z+.45*(z-cv2.GaussianBlur(z,(0,0),1.6)); return hlg(z).astype('float32')
        x,y=f(),f();u=0;A,B,C=up(x),up(mid(x,y)),up(y);F=[flows(A,B),flows(B,C)]
        for j in range(nf):
            p=j*v/4
            while p>=u+1: x,y=y,f();u+=1;A,B,C=C,up(mid(x,y)),up(y);F=[flows(A,B),flows(B,C)]
            q=(p-u)*2; z=mix(A,B,F[0],q) if q<1 else mix(B,C,F[1],q-1)
            o.stdin.write((z.clip(0,1)*65535).astype('uint16').tobytes())
    o.stdin.close();o.wait();print(k,nf,round(time.time()-t),'s',flush=True)
if __name__=='__main__':
    for k in sys.argv[1]: run(k)
