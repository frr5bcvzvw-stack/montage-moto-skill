# exemple 4K HDR + effet nuit (plans T0, temps forts KICK, paroles MOTS : a adapter a chaque projet) : tout reste en HLG BT.2020 10 bits, du fichier de la camera jusqu'a l'export
# python comp.py plan sortie.mp4   |   python comp.py plan image.png numero
import cv2,numpy as np,subprocess,sys
cv2.setNumThreads(2); FPS=60; BAT=60/67.5
W,H,FW,FH=2160,1216,2160,3840; Y0=(FH-H)//2; PW,PH=2336,1314                       # l'image est lue un peu plus large que le cadre : pas d'agrandissement
TOT=633; CUT=[0]+[round((.37+n*BAT)*FPS) for n in (3,5,6.5)]+[TOT]; T0=[41.93,29.74,78.30,18.25]; Z=[(1.07,1.0),(1.0,1.05),(1.05,1.0),(1.0,1.07)]
k=int(sys.argv[1]); out=sys.argv[2]; N=CUT[k+1]-CUT[k]; un=int(sys.argv[3]) if len(sys.argv)>3 else None
i0=un or 0; rd=subprocess.Popen(f'ffmpeg -v error -ss {T0[k]+i0/120:.5f} -i clip/d2 -an -frames:v {1 if un is not None else N} -vf scale={PW}:{PH}:flags=lanczos:in_color_matrix=bt2020:in_range=tv,format=rgb48le -f rawvideo -'.split(),stdout=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype('float32'); vig=(1-.16*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*2-.12,0,1))[...,None]
Y=np.float32([.2627,.678,.0593]); up=lambda a:cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)
from PIL import Image,ImageDraw,ImageFont
ROUGE=np.float32([.59,.165,.120])
def pol(t):
    f=ImageFont.truetype('police.ttf',t); f.set_variation_by_axes([900]); return f
class Mot:      # x : bord gauche (g), bord droit (d) ou centre (c) ; l : largeur visee ; y : ligne de base
    def __init__(s,t0,t1,txt,cote,x,y,l,hmax=430):
        s.t0,s.t1=t0,t1; f=pol(400); b=f.getbbox(txt,anchor='ls'); T=int(400*min(l/(b[2]-b[0]),hmax/(b[3]-b[1]))); f=pol(T); b=f.getbbox(txt,anchor='ls'); w=b[2]-b[0]; X=dict(g=x,d=x-w,c=x-w/2)[cote]-b[0]
        im=Image.new('L',(W,H)); ImageDraw.Draw(im).text((X,y),txt,font=f,fill=255,anchor='ls'); s.m=np.asarray(im).astype('float32')/255; s.x0=X+b[0]; s.w=w; s.y=y; s.h=b[3]-b[1]; s.txt=txt; assert s.x0>=20 and s.x0+w<=W-20 and y+b[1]>=10,(txt,s.x0,w,y+b[1])
    def rendu(s,t):
        q=t-s.t0; a=np.clip(q/.10,0,1)*np.clip((s.t1-t)/.12,0,1); A=95*np.exp(-6.0*q)+2.2; ph=q*15; lx=W*.115                              # arrive en onde sonore puis se pose, un leger flottement reste
        env=np.clip((q*(5200 if s.w>1000 else 2600)-(xx-s.x0))/260,0,1); dy=A*np.sin(xx/lx*6.2832-ph)*(1-.0*env); z=1+.018*pouls(t); px=(xx-s.x0-s.w/2)/z+s.x0+s.w/2; py=(yy-s.y+s.h/2)/z+s.y-s.h/2-dy
        return cv2.remap(s.m,px.astype('float32'),py.astype('float32'),cv2.INTER_CUBIC).clip(0,1)*env*a
def pouls(t): return max([np.exp(-(t-q)*5) for q in KICK if t>=q] or [0])
G,D=70,W-70
# exemple a remplacer : (debut, fin, texte, cote, x, ligne de base, largeur, hauteur max), une liste par plan, minutage de la voix
MOTS=[[(.10,2.98,'Mot un','g',G,300,760),(.74,2.98,'mot deux','g',G+30,520,560),(1.54,2.98,'mot trois','d',D,430,680)],
      [(3.02,4.62,'Mot un','g',G,350,680),(3.96,4.62,'mot deux','d',D,360,600)],
      [(4.70,6.10,'Mot un','g',G,340,740),(5.62,6.10,'mot deux','d',D,370,590)],
      [(6.22,9.32,'Mot un','g',G,330,760),(7.04,9.32,'mot deux','d',D,330,730),(9.36,10.8,'Final','c',W/2,640,1960,900)]]
KICK=[.80,3.04,4.81,5.70,7.48,8.37,9.26,10.15]
def nuit(s,al,g,fx,fy,texte):
    # decor : le ciel gris devient un ciel de nuit bleu, arbres en silhouette ; pilote : lumiere douce de face + lisere de lune
    al=np.clip((al-.24)/.68,0,1); al=al*al*(3-2*al); y=s@Y; p=cv2.resize(y,(W//8,H//8),interpolation=cv2.INTER_AREA); q=cv2.resize(1-al,(W//8,H//8),interpolation=cv2.INTER_AREA)**2; sans=up(cv2.GaussianBlur(p*q,(0,0),9)/(cv2.GaussianBlur(q,(0,0),9)+1e-3)); yf=np.clip(y+(y-sans)*.8,0,1); y=np.clip(y+(y-up(cv2.GaussianBlur(p,(0,0),9)))*.40,0,1)
    h=yy/H; c=s-(s@Y)[...,None]
    yb=.010+.29*yf**2.2*(.62+.55*np.clip(h/.55,0,1)); fd=yb[...,None]+c*.20+np.float32([-.030,-.004,.060])*np.clip(yb/.22,0,1)[...,None]
    lampe=np.exp(-(((xx-W*.5)/(W*.33))**2+((yy-H*1.02)/(H*.30))**2)); fd+=np.float32([.060,.008,.004])*(lampe*np.clip(y/.35,.15,1))[...,None]             # feu arriere sur la route
    ap=cv2.resize(al,(W//4,H//4),interpolation=cv2.INTER_AREA); d1=up(cv2.GaussianBlur(ap,(0,0),4)); d2=up(cv2.GaussianBlur(ap,(0,0),26))
    ys=np.clip(y,0,1); bord=np.clip((1-d1)*2.0,0,1)*al; ys=ys*(1-.62*bord)                                                                   # le halo du ciel de jour sur les contours est retire
    lum=.54+.36*np.exp(-(((xx-fx)/(W*.22))**2+((yy-fy)/(H*.50))**2)); yp=.72*ys**1.38*lum+.012
    pt=c*.42; su=yp[...,None]+pt*lum[...,None]+np.float32([-.030,-.004,.046])*np.clip(yp/.26,0,1)[...,None]
    li=np.clip((1-d2)*1.9-.35,0,1)*np.clip(1.25-h*1.25,0,1)*al*(.35+.65*np.clip((xx-fx)/(W*.12)*.5+.5,0,1)); su+=np.float32([.075,.115,.185])*li[...,None]*(.35+ys[...,None])*.62
    pres=up(cv2.GaussianBlur(ap,(0,0),34))*(1-al); fd=fd+(np.float32([.055,.075,.105])*(pres*(.12+yf*.9)*np.clip(1.2-h*.5,0,1))[...,None])          # la meme lumiere eclaire aussi le decor proche
    t=g/FPS; e=0; px=0
    for q in KICK:                                                                                                                       # lampadaire qui passe, cale sur la batterie
        v=t-q
        if -.05<v<1.0: e=np.clip((v+.05)/.10,0,1)*np.exp(-max(v,0)*3.2); px=W*(.18+.75*np.clip(v/.9,0,1))
    if e>.01: b=np.exp(-((xx-px-(yy-H*.4)*.25)/(W*.13))**2)*e; su+=np.float32([.20,.115,.035])*(b*al*(.06+.75*ys))[...,None]; fd+=np.float32([.035,.020,.006])*(b*np.clip(y,.1,.5))[...,None]
    fd=texte(fd,g,al)
    fp=cv2.resize(fd,(W//8,H//8),interpolation=cv2.INTER_AREA); q8=cv2.resize(1-al,(W//8,H//8),interpolation=cv2.INTER_AREA); env=up(cv2.GaussianBlur(fp*q8[...,None],(0,0),5)); wr=np.clip((1-d1)*1.5,0,1)[...,None]*al[...,None]
    su=su*(1-.45*wr)+env*wr*.75                                                                                                       # la lumiere du decor deborde sur les contours
    return fd*(1-al[...,None])+su*al[...,None]
def zoomflou(o,a):      # flou de mouvement vers l'avant autour des coupes
    if a<.02: return o
    n=5+int(a*24); r=np.zeros_like(o)
    for q in range(n): z=1+a*.11*q/(n-1); r+=cv2.warpAffine(o,np.float32([[z,0,(1-z)*W/2],[0,z,(1-z)*H*.42]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return r/n
p=None if un is not None else subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{FW}x{FH}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt2020:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p10le','-c:v','libx265','-tag:v','hvc1','-preset','medium','-crf','17','-x265-params','log-level=error:pools=2:keyint=60:open-gop=0:colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:repeat-headers=1','-color_primaries','bt2020','-color_trc','arib-std-b67','-colorspace','bt2020nc',out],stdin=subprocess.PIPE)
mc=cv2.VideoCapture(f'w/mH{"ABCD"[k]}.mkv'); mc.set(1,i0); rng=np.random.default_rng(3)
TX=[Mot(*q) for q in MOTS[k]]+([Mot(*MOTS[k+1][0])] if k==1 else [])
def texte(fd,g,al):
    t=g/FPS; m=None
    for o in TX:
        if o.t0<=t<o.t1: m=o.rendu(t) if m is None else np.maximum(m,o.rendu(t))
    if m is None: return fd
    s=cv2.resize(m,(W//8,H//8),interpolation=cv2.INTER_AREA); omb=up(cv2.GaussianBlur(s,(0,0),1.6)); h1=up(cv2.GaussianBlur(s,(0,0),4)); h2=up(cv2.GaussianBlur(s,(0,0),16)); P=1+.55*pouls(t)
    fd=fd*(1-.72*np.clip(omb*1.5,0,1))[...,None]+np.float32([.20,.014,.008])*(h1*.55*P+h2*.9*P)[...,None]
    dg=(1.10-.20*np.clip((yy%H)/H*1.6,0,1))[...,None]; return fd*(1-m[...,None])+ROUGE*dg*(1+.10*pouls(t))*m[...,None]
FX=[.52,.50,.50,.49]; F=np.zeros((FH,FW,3),'uint16')
for i in ([un] if un is not None else range(N)):
    b=rd.stdout.read(PW*PH*6); assert len(b)==PW*PH*6,(k,i); f=np.frombuffer(b,'uint16').reshape(PH,PW,3).astype('float32')/65535
    t=i/FPS; u=i/N; g=CUT[k]+i; z=(Z[k][0]+(Z[k][1]-Z[k][0])*u)*W/PW; dx=9*np.sin(t*1.1+k); dy=6*np.sin(t*.83+2*k); d=min([abs(g+.5-c) for c in CUT[1:-1]]); a=max(0,1-d/9)**2
    M=np.float32([[z,0,W/2-z*PW/2+dx*z],[0,z,H/2-z*PH/2+dy*z]]); ok,m=mc.read(); assert ok,(k,i)
    mz=PW/m.shape[1]; al=cv2.warpAffine(m[...,0],M@np.float32([[mz,0,0],[0,mz,0],[0,0,1]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype('float32')/255
    o=nuit(cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1),al,g,FX[k]*W,H*.30,texte)*vig
    o=zoomflou(o,a); o=o+(o-cv2.GaussianBlur(o,(0,0),1.3))*.25*(1-a); o*=min(1,g/40)*min(1,(TOT-g)/20); o=o+rng.normal(0,.0035,(H,W,1)).astype('float32')*min(1,g/40)*min(1,(TOT-g)/20); o=o.clip(0,1)
    if p: F[Y0:Y0+H]=(o*65535).astype('uint16'); p.stdin.write(F.tobytes())
    else:
        print(k,'signal HLG 5/50/95/99.9 % :',np.percentile(o@Y,[5,50,95,99.9]).round(2)); cv2.imwrite(out,(o[...,::-1]*65535).astype('uint16'))
if p: p.stdin.close(); assert p.wait()==0; print('ok',k,N)
