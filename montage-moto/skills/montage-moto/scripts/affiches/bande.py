"""Affiche 'bande' : papier blanc, photo dans une bande, lettres geantes en papier, sujet devant. 4:5"""
import sys,re,numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
import build as b
from posters import T,D,DR,B,LG,K,R
W,H,DY=1717,2146,-310; b.H=H
Y0,Y1=700,1530                      # bande
def code39(t,x,y,w,h):
    C={'C':'101001000','O':'100010010','R':'100000110','V':'011000001','U':'110000001','X':'010010001','*':'010010100'}
    u=[];
    for c in '*'+t+'*':
        for i,k in enumerate(C[c]): u.append((i%2==0,2.5 if k=='1' else 1))
        u.append((False,1))
    s=w/sum(a for _,a in u[:-1]); o='';p=x
    for k,a in u[:-1]:
        if k: o+=B(round(p,2),y,round(a*s,2),h,K)
        p+=a*s
    return o
def paper():
    r=np.random.default_rng(11); n=lambda s,a=1:nd.gaussian_filter(r.standard_normal((H//4+1,W//4+1)),(s,s*a))
    up=lambda v:cv2.resize((v/v.std()).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    v=up(n(60))*1.6+up(n(14))*1.2+up(n(4))*.9
    cr=np.zeros((H//4+1,W//4+1))                              # soft creases, lit from the top left
    for s,a in((7,4),(10,2.5),(5,6)):
        q=n(s,a); q/=q.std(); cr+=np.exp(-(q/.10)**2)*(np.clip(n(40)/.01,0,1))
    cr=nd.gaussian_filter(cr,.8); gy,gx=np.gradient(cr); v+=cv2.resize((-(gx+gy)*16).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    g=nd.gaussian_filter(r.standard_normal((H,W)),.7); v+=g/g.std()*2.6
    sp=np.zeros((H,W),np.float32)                             # ink specks, mostly near the edges
    for _ in range(150):
        x,y=r.integers(0,W),r.integers(0,H)
        if 300<y<1700 and r.random()<.8: continue
        cv2.ellipse(sp,(int(x),int(y)),(int(1+r.exponential(2.2)),int(1+r.exponential(1.3))),float(r.integers(0,180)),0,360,float(r.uniform(.25,.8)),-1,cv2.LINE_AA)
    c=np.clip(np.array([241,241,239])+v[...,None],0,255); c=c*(1-sp[...,None])+45*sp[...,None]
    return c.astype('uint8')
def main(word,psd):
    from playwright.sync_api import sync_playwright
    p=np.array(Image.open('w/p3.jpg').convert('RGB')); _,c=b.cut(3)
    ph=p[-DY:-DY+H]; sub=c[-DY:-DY+H].copy(); sub[Y1:,:,3]=0
    pa=paper(); full=np.full((H,W),255,'uint8'); hole=full.copy(); hole[Y0:Y1]=0
    band=np.dstack([ph,255-hole])
    with sync_playwright() as q:
        br=q.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg=br.new_page(viewport=dict(width=W,height=H))
        S=lambda h:b.shot(pg,b.fit(pg,h))
        t=S(T(word,-10,748,1737,734,K,extra='letter-spacing:-.045em'))
        L=np.dstack([pa,t[...,3]])
        cx,cy,rr=DISC[word]; disc=S(f'<svg width="{W}" height="{H}"><circle cx="{cx}" cy="{cy}" r="{rr}" fill="{R}"/></svg>')
        hd=S(code39('CORVUXX',60,612,360,58)+D(60,522,'Corvuxx<br>Bordeaux, France','m',K,'font-size:30px;line-height:38px;font-weight:700'))
        cols=['#141110','#5b2a17','#c41422','#e8651a','#f6b53c','#f3e3b4','#9db4bd']; ws=[150,90,110,90,110,60,90]; o='';X=1657-sum(ws)
        x0=X
        for a,k in zip(ws,cols): o+=B(X,1556,a,20,k); X+=a
        ft=S(o+D(x0,1592,'Yamaha MT-07','m',K,'font-size:30px;font-weight:700')+D(x0+292,1592,'Shark','m',K,'font-size:30px')+DR(1657,1592,'Alpinestars','m',K,'font-size:30px'))
        lg=S(LG('ink',60,1972,300)+DR(1657,2032,'frenchbiker','m',K,'font-size:30px')+DR(1657,60,'05/05','m',K,'font-size:30px'))
        br.close()
    out=[('papier',np.dstack([pa,full])),('photo dans la bande',band),('lettres '+word,L),('rond rouge',disc),('pilote et moto devant',sub),('code-barres',hd),('nuancier et infos',ft),('signature',lg)]
    im=np.zeros((H,W,3),np.float32)
    for _,l in out: im=b.over(im,l)
    im=Image.fromarray(np.clip(im+.5,0,255).astype('uint8')); im.save(f'out/CORVUXX_5_BANDE_{word}.png')
    if psd: b.psd(out,f'5_BANDE_{word}',im)
DISC=dict(CORVUXX=(372,1010,92),BIKER=(1560,960,120))
if __name__=='__main__': main(sys.argv[1],'psd' in sys.argv)
