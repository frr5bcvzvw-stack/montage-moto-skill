import sys,io,numpy as np,cv2,importlib
from PIL import Image
from scipy import ndimage as nd
from playwright.sync_api import sync_playwright
from posters import P,CSS
W,H=1717,2576
JS='''async()=>{await document.fonts.ready;for(const e of document.querySelectorAll('[data-fit]')){
const [x,y,w,h]=e.dataset.fit.split(',').map(Number);const c=document.createElement('canvas').getContext('2d');
const cs=getComputedStyle(e);const svgr=e.getBoundingClientRect();e.style.transformOrigin='0 0';
e.dataset.w=svgr.width}}'''
def shot(pg,html):
    import pathlib; f=pathlib.Path('L/_'+''.join(sys.argv[1:])+'.html').resolve(); f.write_text(f'<!doctype html><meta charset=utf8><style>{CSS}</style>{html}')
    pg.goto('file://'+str(f)); pg.evaluate('()=>document.fonts.ready')
    return np.array(Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert('RGBA'))
import re
def fit(pg,html):
    """measure the real ink box of each fitted text, then scale it to the requested box"""
    def one(m):
        tag=m.group(0); x,y,w,h=map(float,re.search(r'data-fit="([^"]+)"',tag).group(1).split(','))
        base=tag.replace('left:0;top:0','left:100px;top:300px;transform-origin:0 0;transform:scale(.5)')
        a=shot(pg,base)[...,3]; ys,xs=np.where(a>128); s=2
        x0,x1,y0,y1=(xs.min()-100)*s,(xs.max()+1-100)*s,(ys.min()-300)*s,(ys.max()+1-300)*s
        sx,sy=w/(x1-x0),h/(y1-y0); print('   scale',round(sx,2),round(sy,2),'ratio',round(sy/sx,2))
        return tag.replace('left:0;top:0',f'left:{x-x0*sx}px;top:{y-y0*sy}px;transform-origin:0 0;transform:scale({sx},{sy})')
    return re.sub(r'<div class="t"[^>]*data-fit.*?</div>',one,html)
def prog_blur(a,x0=960,x1=1535,mx=84):
    """horizontal motion blur growing from x0 to x1 (premultiplied)"""
    f=a.astype(np.float32)/255; al=f[...,3]; k=[1]+list(range(7,mx,6))
    st=np.stack([nd.uniform_filter1d(al,q,axis=1,mode='constant') for q in k])
    t=np.clip((np.arange(W)-x0)/(x1-x0),0,1)**.9*(len(k)-1); i=np.floor(t).astype(int).clip(0,len(k)-2); u=t-i; c=np.arange(W)
    al2=st[i,:,c].T*(1-u)+st[i+1,:,c].T*u
    o=a.copy(); o[...,:3]=(246,245,243); o[...,3]=np.clip(al2*255,0,255); return o
def paper(y0,y1):
    r=np.random.default_rng(7); n=lambda s:nd.gaussian_filter(r.standard_normal((H//4+1,W//4+1)),s)
    lo=sum(cv2.resize((v/v.std()).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)*a for v,a in((n(40),1.6),(n(8),1.0)))
    fi=r.standard_normal((H,W))*2.2; fb=nd.gaussian_filter(r.standard_normal((H,W)),(.6,3)); fb=fb/fb.std()*1.6
    v=lo+fi+fb; sp=nd.gaussian_filter((r.random((H,W))>.99997).astype(float),1.1); v-=sp/sp.max()*70*(nd.gaussian_filter(r.random((H,W)),30)>.5)
    o=np.zeros((H,W,4),'uint8'); o[...,:3]=np.clip(np.array([236,234,229])+v[...,None],0,255); o[...,3]=255; o[y0:y1,:,3]=0; return o
def over(b,l):
    a=l[...,3:].astype(np.float32)/255; return b*(1-a)+l[...,:3]*a
def cut(i):
    p=np.array(Image.open(f'w/p{i}.jpg').convert('RGB')); m=np.array(Image.open(f'w/m{i}.png').convert('L')).astype(np.float32)/255
    m=nd.gaussian_filter(m,.8); m=np.clip((m-.62)/.33,0,1)   # tighten ~1px: no bright sky fringe
    return p,np.dstack([p,(m*255).astype('uint8')])
def build(pg,name):
    d=P[name]; p,c=cut(d['photo']); out=[]
    for n,k,v in d['layers']:
        if k=='photo': l=np.dstack([p,np.full((H,W),255,'uint8')])
        elif k=='cut': l=c
        elif k=='paper': l=paper(*v)
        else:
            l=shot(pg,fit(pg,v))
            if k=='blur': l=prog_blur(l)
        out.append((n,l))
    b=np.zeros((H,W,3),np.float32)
    for n,l in out: b=over(b,l)
    im=Image.fromarray(np.clip(b+.5,0,255).astype('uint8')); im.save(f'out/CORVUXX_{name}.png'); return im,out
def psd(out,name,im):
    from psd_tools import PSDImage
    from psd_tools.constants import Compression
    d=PSDImage.new('RGB',(W,H))
    for n,l in out:
        ys,xs=np.where(l[...,3]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        d.create_pixel_layer(Image.fromarray(l[y0:y1,x0:x1]),name=n,top=int(y0),left=int(x0),compression=Compression.RLE)
    f=f'out/CORVUXX_{name}.psd'; d.save(f)
    e=PSDImage.open(f); c=np.array(e.composite(force=True).convert('RGB')).astype(int)
    print(f,[x.name for x in e],'ecart max',abs(c-np.array(im)).max(),'moyen',abs(c-np.array(im)).mean().round(3))
if __name__=='__main__':
    ids=sys.argv[1:]
    with sync_playwright() as q:
        br=q.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg=br.new_page(viewport=dict(width=W,height=H)); S=[]
        for n in P:
            if ids and n[0] not in ids: continue
            print(n); im,o=build(pg,n); S.append(im)
            if 'psd' in ids: psd(o,n,im)
        sh=Image.new('RGB',(900*len(S),1350))
        for i,im in enumerate(S): sh.paste(im.resize((900,1350),Image.LANCZOS),(i*900,0))
        sh.save('w/s'+''.join(ids)+'.png')
