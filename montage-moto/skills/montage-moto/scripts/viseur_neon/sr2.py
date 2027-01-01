# agrandissement : python sr.py i n  -> hd/{A,B}%04d.npy  (1920x1080, 16 bits)
import sys,os,time,numpy as np,cv2,torch,torch.nn as nn,torch.nn.functional as F
k,n=int(sys.argv[1]),int(sys.argv[2]); torch.set_num_threads(int(os.environ.get('NT','2'))); torch.set_grad_enabled(False)
class N(nn.Module):
    def __init__(s):
        super().__init__();b=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
        for _ in range(32): b+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
        s.body=nn.ModuleList(b+[nn.Conv2d(64,48,3,1,1)])
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return F.pixel_shuffle(o,4)+F.interpolate(x,scale_factor=4,mode='nearest')
a=torch.load('m/gen.pth',map_location='cpu',weights_only=True)['params'];w=torch.load('m/wdn.pth',map_location='cpu',weights_only=True)['params']
net=N();net.load_state_dict({q:.6*a[q]+.4*w[q] for q in a});net.eval().to(memory_format=torch.channels_last)
U=dict(A=[(54,97),(98,161),(174,175),(184,240)],B=[(66,86),(88,110),(114,135),(137,164),(166,185),(188,209),(213,236),(239,256),(266,287),(289,308),(310,334),(342,358)])
V=os.environ.get('V','AB'); L=[(v,i) for v in V for a,b in U[v] for i in range(a,b)]
if len(sys.argv)>3: L=[(x[0],int(x[1:])) for x in sys.argv[3:]]
for j,(v,i) in enumerate(L):
    o=f'hd/{v}{i:04d}.npy'
    if j%n!=k or os.path.exists(o): continue
    t=time.time()
    if v=='B':
        p=f'Bc/{i:04d}.png'
        while not os.path.exists(p) or time.time()-os.path.getmtime(p)<1: time.sleep(2)
        im=cv2.imread(p)[:607]
    else:
        q=f'Ac/{i:04d}.png';im=cv2.imread(q) if os.path.exists(q) else cv2.imread(f'A/{i+1:04d}.png')[438:842]
    x=im[...,::-1].astype('float32')/255
    y=net(torch.from_numpy(x.transpose(2,0,1).copy())[None].contiguous(memory_format=torch.channels_last))[0].numpy().transpose(1,2,0)
    y=cv2.resize(y,(1920,1080),interpolation=cv2.INTER_AREA);z=cv2.resize(x,(1920,1080),interpolation=cv2.INTER_LANCZOS4)
    np.save(o[:-4]+f'.t{k}.npy',((.72*y+.28*z).clip(0,1)*65535+.5).astype('uint16')); os.rename(o[:-4]+f'.t{k}.npy',o)
    if j%20==k: print(v,i,round(time.time()-t,1),flush=True)
print('fini')
