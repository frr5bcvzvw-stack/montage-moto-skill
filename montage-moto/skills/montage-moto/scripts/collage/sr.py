# extrait 1 : recadrage sur l'image seule (sans la bande noire ou se trouve le logo), puis agrandissement x4 reduit a 1440x810
import sys,subprocess,numpy as np,cv2,torch,torch.nn as nn,torch.nn.functional as F,os,time
sys.path.insert(0,'py');from plans import P
torch.set_num_threads(2);torch.set_grad_enabled(False)
class N(nn.Module):
    def __init__(s):
        super().__init__();b=[nn.Conv2d(3,64,3,1,1),nn.PReLU(64)]
        for _ in range(32): b+=[nn.Conv2d(64,64,3,1,1),nn.PReLU(64)]
        s.body=nn.ModuleList(b+[nn.Conv2d(64,48,3,1,1)])
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return F.pixel_shuffle(o,4)+F.interpolate(x,scale_factor=4,mode='nearest')
n=N();n.load_state_dict(torch.load('m/gen.pth',map_location='cpu',weights_only=True)['params']);n.eval().to(memory_format=torch.channels_last)
for k,(a,b,s,d,v) in P.items():
    if s!=1 or (len(sys.argv)>1 and k not in sys.argv[1]): continue
    c=int(np.ceil((b-a)*v*30))+2
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(d),'-i','clip1/v.bin','-an','-frames:v',str(c),'-vf','crop=720:404:0:438','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
    V=np.frombuffer(r,'uint8').reshape(-1,404,720,3);O=[];t=time.time()
    for f in V:
        x=f.astype('float32')/255;y=n(torch.from_numpy(x.transpose(2,0,1))[None].contiguous(memory_format=torch.channels_last))[0].numpy().transpose(1,2,0)
        y=cv2.resize(y,(1440,810),interpolation=cv2.INTER_AREA);z=cv2.resize(x,(1440,810),interpolation=cv2.INTER_LANCZOS4)
        O.append(((.7*y+.3*z).clip(0,1)*255+.5).astype('uint8'))           # un peu de l'image d'origine pour garder la matiere
    np.save(f'sr/{k}.npy',np.stack(O));print(k,len(O),round((time.time()-t)/len(O),2),'s/image',flush=True)
