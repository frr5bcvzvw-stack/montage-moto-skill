# comp.py PLAN [images... -> png dans w/]  ; sans image : rendu complet en segment
import sys,os,cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont
from edl import *; import mots
cv2.setNumThreads(1); FW,FH=1440,2560; Y0=(FH-H)//2; Yw=np.float32([.2627,.678,.0593])
FT=ImageFont.truetype('font/mont.ttf',400);FT.set_variation_by_axes([850]); yy,xx=np.mgrid[0:H,0:W].astype('float32')
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
memo={}
def lettres(txt,cy,cap):
    # proportions naturelles, tres gros : toute la largeur ou hauteur maxi ; les mots longs sont un peu etires en hauteur
    b=FT.getbbox(txt,anchor='ls');h=FT.getbbox('H',anchor='ls');hc=-h[1];w=b[2]-b[0]
    sx=min(980/w,cap/hc);sy=min(cap/hc,sx*1.15)
    im=Image.new('L',(w+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),txt,font=FT,fill=255,anchor='ls')
    g=cv2.resize(np.asarray(im),(int((w+8)*sx),int((b[3]-b[1]+8)*sy)),interpolation=cv2.INTER_AREA).astype('float32')/255
    M=np.zeros((H,W),'float32');base=cy+hc*sy/2;y=int(max(4,base+b[1]*sy));x=(W-g.shape[1])//2;M[y:y+g.shape[0],x:x+g.shape[1]]=g[:H-y];return M
def masque(m,t,cy,cap):              # coupe nette sur la voix, comme dans l'exemple
    k=(m[0],cy,cap)
    if k not in memo: memo[k]=lettres(*k)
    return memo[k]
# hauteur du mot selon le plan : haut, hauteur des capitales
POS=dict(C=(600,215),E=(300,215),F=(250,215),G=(250,215),H=(260,215),I=(200,200),J=(235,215),K=(260,215),L=(200,200),M=(640,215),N=(270,215),S=(330,215),T=(260,215))
DEF=(385,225)
FAN=float(os.environ.get('FAN','1'))
def grade(f,k,n):
    y=(f@Yw)[...,None]; c=f-y; red=np.clip((f[...,0]-np.maximum(f[...,1],f[...,2])-.05)/.12,0,1)[...,None]
    sat={4:.62,2:.70,1:.8,3:.85,5:.85,6:.9}[n]
    if n in (5,6): f=f*np.float32([.985,1.0,.965]); y=(f@Yw)[...,None]; c=f-y
    o=y+c*(sat+(1.05-sat)*red)
    o=o+.05*np.sin(2*np.pi*np.clip(y,0,1))*-1*(y<1)     # leger contraste
    hi=np.clip(y-.80,0,1); return np.clip(o-hi*.35,0,1)
SEUIL=dict(T=.64,N=.64,D=.47,E=.55,F=.55,K=.62,L=.62,S=.62)
def negatif(f,rouge,k):
    # negatif pixel par pixel ; le gris moyen est pousse vers le clair ou le sombre pour rester lisible
    c=SEUIL.get(k,.52); y=(f@Yw)[...,None]; u=sst(c-.07,c+.07,y)
    n=(.88-.60*y)*(1-u)+np.clip(.80-.82*y,.03,1)*u-(f-y)*.6
    n=n+(1-u)*np.maximum(0,np.minimum(y+.27,.9)-(n@Yw)[...,None])
    n=np.clip(n,.012,.90)
    if rouge:
        v=np.clip(1.02-.62*y-.10*u,.2,1); n=np.concatenate([.68*v,.15*v,.16*v],2)
    return n
def compose(f,al,pm,k,n,t):
    g=grade(f,k,n)
    if pm is not None:
        a=cv2.resize(pm,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
        s=cv2.resize(g,(W//6,H//6),interpolation=cv2.INTER_AREA);bl=cv2.resize(cv2.GaussianBlur(s,(0,0),4.2),(W,H),interpolation=cv2.INTER_CUBIC);g=g*(1-a)+bl*a
    for m in mots.L:
        if m[1]<=t<m[2]:
            top,cap=POS.get(k,DEF);M=masque(m,t,top,cap)
            if al is not None and FAN<1: M=M*(1-(1-FAN)*cv2.resize(al,(W,H)).astype('float32')/255)
            M=M[...,None];g=g*(1-M)+negatif(g,m[0] in mots.ROUGE,k)*M
    # eclair negatif sur les deux coupes fortes
    for c in (33.50,36.21):
        d=(t-c)*FPS
        if -9<=d<-4 or 0<=d<6: g=np.clip(.80-g*.85,0,1)
    fi=np.clip((t-T0)/.45,0,1)*np.clip((T1-t)/.7,0,1); return g*fi
def rd(k,s=None):
    a='' if s is None else f'-ss {s/120+.0001}'
    p=subprocess.Popen(f'ffmpeg -v fatal -threads 1 {a} -i pl/{k}.mkv -vf scale=in_range=pc:in_color_matrix=bt2020:flags=accurate_rnd+full_chroma_int,format=rgb48le -f rawvideo -'.split(),stdout=subprocess.PIPE)
    while 1:
        b=p.stdout.read(W*H*6)
        if len(b)<W*H*6:return
        yield np.frombuffer(b,'uint16').reshape(H,W,3).astype('float32')/65535
if __name__=='__main__':
    k=sys.argv[1];i=IX[k];_,t0,n,a,v,p=S[i]
    al=np.load(f'w/m{k}.npy') if FAN<1 and os.path.exists(f'w/m{k}.npy') else None
    P=np.load(f'w/p{k}.npy',mmap_mode='r') if os.path.exists(f'w/p{k}.npy') else None
    A=lambda j:None if al is None else al[min(j//2,len(al)-1)]
    B=lambda j:None if P is None else P[j].astype('float32')/255
    if len(sys.argv)>2:
        for t in map(float,sys.argv[2:]):
            j=F0(t)-CUT[i];f=next(rd(k,j));o=compose(f,A(j),B(j),k,n,t);cv2.imwrite(f'w/x_{t:.2f}.png',(o[...,::-1]*255).astype('uint8'))
    else:
        # muet, HEVC 10 bits HLG
        x='log-level=error:pools=1:frame-threads=1:keyint=120:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1'
        o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{W}x{H}','-r','120','-i','-','-vf',f'scale=out_color_matrix=bt2020:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p10le,pad={FW}:{FH}:0:{Y0}','-c:v','libx265','-tag:v','hvc1','-preset','fast','-crf','15','-x265-params',x,'-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc','-color_range','tv',f'o/{k}.mp4'],stdin=subprocess.PIPE)
        c=0
        for j,f in enumerate(rd(k)):
            if j>=N[i]:break
            o.stdin.write((compose(f,A(j),B(j),k,n,T0+(CUT[i]+j)/FPS)*65535).astype('uint16').tobytes());c+=1
        o.stdin.close();r=o.wait();assert r==0 and c==N[i],(k,c,N[i]);print('ok',k,c,flush=True)
