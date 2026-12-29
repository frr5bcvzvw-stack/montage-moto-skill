# essai style "blanc + rouge geant" 4K HDR HLG : python hdr/nr.py PLAN sortie(.png|.mp4) nuit|jour [image]
import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); W,H,FW,FH=2160,1216,2160,3840; Y0=(FH-H)//2; FPS=60; Y=np.float32([.2627,.678,.0593])
PL=dict(D=(18.25,'mHD',156),A=(41.93,'mHA',0),B=(29.74,'mHB',0),C=(78.30,'mHC',0)); k,out,mode=sys.argv[1:4]; un=int(sys.argv[4]) if len(sys.argv)>4 else None
SEQ={'D':(0,232),'C':(232,336)}; TOT=336; s0,s1=SEQ.get(k,(0,80)); N=s1-s0
TX={'D':dict(blanc=[(.35,'ici',110,470),(.75,"c’est",1590,470)],rouge=(1.25,'EXEMPLE')),'C':dict(blanc=[(4.0,'prêt',110,470),(4.2,'à',1720,470)],rouge=(4.45,'ROULER'))}
TX['B']=TX['A']=dict(blanc=[(0,'prêt',110,470),(0,'à',1720,470)],rouge=(0,'ROULER')); FIN={'D':3.80,'A':9,'B':9,'C':9}
up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR); yy,xx=np.mgrid[0:H,0:W].astype('float32')
RG=np.float32([.60,.150,.105]); BL=np.float32([.80,.80,.80]) if mode=='nuit' else np.float32([.035,.035,.04])
def glyphe(ch,pol,l,h):
    f=ImageFont.truetype(f'../p7/f/{pol}.ttf',900); b=f.getbbox(ch,anchor='ls'); im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8)); ImageDraw.Draw(im).text((4-b[0],4-b[1]),ch,font=f,fill=255,anchor='ls'); return np.asarray(im),b
def mot_blanc(txt,x,base,X=230):          # X : hauteur d'une majuscule
    g,b=glyphe(txt,'abril-fatface',0,0); ec=X/630; w=int(g.shape[1]*ec*.62); h=int(g.shape[0]*ec); g=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA); m=np.zeros((H,W),'float32'); y=int(base+b[1]*ec); m[y:y+h,x:x+w]=g[:,:max(0,min(w,W-x))]/255.; return m
def lettres(txt,L=1990,HT=930,top=62):
    gs=[glyphe(c,'roboto-serif',0,0)[0] for c in txt]; e=26; s=(L-e*(len(gs)-1))/sum(g.shape[1] for g in gs); x=(W-L)/2; R=[]
    for g in gs: w=int(g.shape[1]*s); R.append((int(x),cv2.resize(g,(w,HT),interpolation=cv2.INTER_AREA))); x+=w+e
    return R
def rouge(R,top,n):                       # contours tremblants redessines 8 fois par seconde, lettres decalees
    r=np.random.default_rng(100+n); m=np.zeros((H,W),'float32')
    for x,g in R:
        y=int(top+r.integers(-14,15)); m[y:y+g.shape[0],x:x+g.shape[1]]=np.maximum(m[y:y+g.shape[0],x:x+g.shape[1]],g/255.)
    d=[]
    for a,q in ((8,(9,16)),(3.2,(34,60))): d.append([cv2.resize(r.normal(0,1,q).astype('float32'),(W,H),interpolation=cv2.INTER_CUBIC)*a*.6 for _ in 'xy'])
    return cv2.remap(m,xx+d[0][0]+d[1][0],yy+d[0][1]*.5+d[1][1]*.5,cv2.INTER_LINEAR)
def arrive(m,q,f):                        # flou de cote -> net en un dixieme de seconde
    if q<0: return None
    a=np.clip(q/.11,0,1); b=int(f*(1-a)**1.5)
    return (cv2.blur(m,(2*b+1,1)) if b else m)*a**.8
TXK=TX[k]; MB=[(t,mot_blanc(c,x,y)) for t,c,x,y in TXK['blanc']]; RR=lettres(TXK['rouge'][1]); memo={}
def texte(fd,t):
    f=FIN[k]; s=np.clip((f-t)/.12,0,1)
    if s<=0: return fd
    q=t-TXK['rouge'][0]
    if q>=0:
        n=int(q*8); 
        if n not in memo: memo.clear(); memo[n]=rouge(RR,62,n)
        m=arrive(memo[n],q,170)*s; fd=fd*(1-m[...,None])+RG*m[...,None]
    b=None
    for t0,m in MB:
        z=arrive(m,t-t0,60)
        if z is not None: b=z if b is None else np.maximum(b,z)
    if b is not None:
        b=b*s; o=up(cv2.GaussianBlur(cv2.resize(b,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),2)); fd=fd*(1-.30*o)[...,None]; fd=fd*(1-b[...,None])+BL*b[...,None]
    return fd
def garde(s):                             # presque noir et blanc, seuls les rouges restent
    y=(s@Y)[...,None]; c=s-y; rg=np.clip((s[...,0]-np.maximum(s[...,1],s[...,2])-.05)/.10,0,1)[...,None]; return y,c,rg
def image(s,al,t,neg):
    al=np.clip((al-.20)/.72,0,1); al=al*al*(3-2*al); y3,c,rg=garde(s); y=y3[...,0]; h=yy/H
    ap=cv2.resize(al,(W//4,H//4),interpolation=cv2.INTER_AREA); d1=up(cv2.GaussianBlur(ap,(0,0),4))
    if mode=='nuit':
        p=cv2.resize(y,(W//8,H//8),interpolation=cv2.INTER_AREA); q=cv2.resize(1-al,(W//8,H//8),interpolation=cv2.INTER_AREA)**2; sans=up(cv2.GaussianBlur(p*q,(0,0),9)/(cv2.GaussianBlur(q,(0,0),9)+1e-3)); yf=np.clip(y+(y-sans)*.8,0,1)
        yb=.012+.235*yf**2.3*(.50+.75*np.clip(h/.55,0,1)); fd=yb[...,None]+c*(.10+.45*rg)+np.float32([-.008,0,.016])*np.clip(yb/.2,0,1)[...,None]
        ys=np.clip(y,0,1); ys=ys*(1-.50*np.clip((1-d1)*2,0,1)*al); lum=.80+.20*np.exp(-(((xx-W*.5)/(W*.30))**2+((yy-H*.45)/(H*.6))**2))
        yp=.90*ys**1.18*lum+.010; su=yp[...,None]+c*(.14+.75*rg)+np.float32([-.006,0,.012])*np.clip(yp/.3,0,1)[...,None]
    else:
        g=y3+c*(.25+.75*rg); g=np.clip(g,0,1); g=g-.10*np.sin(np.pi*np.clip(g,0,1))*(1-g); fd=g*(1-.16*np.clip((y3-.55)/.3,0,1)); su=g
    if neg>0:                             # decor en negatif, le pilote reste normal ; blanc retenu
        n=.74-.70*np.clip((fd@Y)[...,None]/(.42 if mode=='nuit' else .95),0,1)**(1.7 if mode=='nuit' else 1); fd=fd*(1-neg)+n*neg
    fd=texte(fd,t)
    f8=cv2.resize(fd,(W//8,H//8),interpolation=cv2.INTER_AREA); q8=cv2.resize(1-al,(W//8,H//8),interpolation=cv2.INTER_AREA); env=up(cv2.GaussianBlur(f8*q8[...,None],(0,0),5)); wr=(np.clip((1-d1)*1.5,0,1)*al)[...,None]
    if mode=='nuit': su=su*(1-.30*wr)+env*wr*.35
    return (fd*(1-al[...,None])+su*al[...,None]).clip(0,1)
import os
DE,FI=int(os.environ.get('DE',0)),int(os.environ.get('FI',N)); i0=un or DE; T,mf,deb=PL[k]; T+=0
rd=subprocess.Popen(f'ffmpeg -v error -ss {T+i0/120:.5f} -i clip/d2 -an -frames:v {1 if un is not None else FI-DE} -vf scale={W}:{H}:flags=lanczos:in_color_matrix=bt2020:in_range=tv,format=rgb48le -f rawvideo -'.split(),stdout=subprocess.PIPE)
mc=cv2.VideoCapture(f'w/{mf}.mkv'); mc.set(1,i0)
pr=None if out.endswith('png') else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{FW}x{FH}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p10le','-c:v','libx265','-tag:v','hvc1','-preset','fast','-crf','15','-x265-params','log-level=error:pools=2:keyint=60:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1','-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc',out],stdin=subprocess.PIPE)
F=np.zeros((FH,FW,3),'uint16')
for i in ([un] if un is not None else range(DE,FI)):
    b=rd.stdout.read(W*H*6); assert len(b)==W*H*6,(k,i); f=np.frombuffer(b,'uint16').reshape(H,W,3).astype('float32')/65535; ok,m=mc.read(); assert ok,(k,i)
    g=s0+i; t=g/FPS; e=g-SEQ['D'][1] if k in 'DC' else 99; neg=1. if (-9<=e<-4 or 1<=e<6) else 0.
    if len(sys.argv)>5: neg=1.
    o=image(f,cv2.resize(m[...,0],(W,H),interpolation=cv2.INTER_LINEAR).astype('float32')/255,t,neg)*min(1,(g+1)/24)*min(1,(TOT-g)/18)
    if pr: F[Y0:Y0+H]=(o*65535).astype('uint16'); pr.stdin.write(F.tobytes())
    else: cv2.imwrite(out,(o[...,::-1]*65535).astype('uint16'))
if pr: pr.stdin.close(); assert pr.wait()==0; print('ok',k,DE,FI)
