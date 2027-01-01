"""Gouttes qui coulent : lentille + reflets, dans le repere de la photo."""
import numpy as np,cv2
from timing import *
def sm(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
# x, y de depart, rayon, heure, vitesse
D0=[(300,250,13,-.6,150),(905,420,15,.2,120),(520,120,11,.9,170),(1085,640,14,1.3,130),(130,560,15,1.9,120),
(735,560,11,2.2,120),(985,300,12,2.7,165),(430,610,12,3.1,135),(228,330,14,3.6,150),(860,700,11,4.0,115),
(1130,520,13,4.5,150),(590,480,13,4.9,150),(95,420,12,5.3,160),(1010,760,12,5.8,125),(330,520,12,6.2,135),
(760,330,14,6.7,160),(480,820,10,7.1,110),(1100,380,13,7.6,160),(210,640,12,8.0,140),(920,560,12,8.5,140),(640,430,12,9.0,150)]
DR=[]
for j,(x0,y0,r0,s,v) in enumerate(D0):
    g=np.random.default_rng(100+j); n=N+120; t=(np.arange(n)-60)/FPS
    k=lambda sig:cv2.GaussianBlur(g.normal(size=(1,n)).astype(np.float64),(0,0),sig,borderType=cv2.BORDER_REFLECT)[0]
    a=k(26); a/=a.std(); b=k(40); b/=b.std()
    on=sm(t,s+.45,s+1.0); sp=v*on*(.10+1.25*sm(a,-.5,1.3)**1.3)      # colle puis glisse
    sp=cv2.GaussianBlur(sp[None],(0,0),7)[0]
    y=y0+np.cumsum(sp)/FPS; x=x0+np.cumsum(sp*b*.16)/FPS
    gr=sm(t,s,s+.6); r=r0*gr*(1-.16*np.clip((y-y0)/900,0,1))
    DR.append((t,x,y,r*1.5,sp,s))
def draw(e,n,gl,amb,T,fade):
    """e : lumiere rouge (h,w) ; n : neutre (h,w,3) ; gl : lueur large ; modifie e et n"""
    h,w=e.shape; i=int(round(T*FPS))+60
    for jj,(t,X,Y,Rr,SP,s) in enumerate(DR):
        r=Rr[i]
        if r<1.5: continue
        cx,cy,st=X[i],Y[i],min(SP[i]/260,1)
        # --- trace mouillee
        if Y[i]-Y[0]>6:
            a0=max(0,i-330); ys=np.arange(int(Y[a0]),int(min(cy,h-1)));
            if len(ys)>4:
                xc=np.interp(ys,Y[a0:i+1],X[a0:i+1]); age=(i-np.interp(ys,Y[a0:i+1]+np.arange(i+1-a0)*1e-6,np.arange(a0,i+1)))/FPS
                x0=max(int(xc.min()-r-3),0); x1=min(int(xc.max()+r+4),w); gx=np.arange(x0,x1)[None]
                wr=(r*(.34+.34*np.exp(-age/.12))*np.exp(-age/2.4)+1.2)*(1+.16*np.sin(ys*.09+jj)+.10*np.sin(ys*.23+2*jj))
                q=(gx-xc[:,None])/wr[:,None]; al=(np.exp(-age/1.25)*sm(ys-Y[a0],0,20 if a0 else 4)*sm(2.75-age,0,.6))[:,None]*np.exp(-q**4*.6)
                mx=(gx-q*np.exp(-q*q)*wr[:,None]*1.5*al).astype(np.float32); my=np.repeat(ys[:,None],x1-x0,1).astype(np.float32)
                sl=(slice(ys[0],ys[-1]+1),slice(x0,x1)); edge=np.exp(-((q+.55)/.42)**2)*al; ed2=np.exp(-((q-.55)/.42)**2)*al; f=fade[sl[0]]
                ee=cv2.remap(e,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); nn=cv2.remap(n,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
                G=gl[sl]; side=.5+.5*np.sign(665-cx)
                e[sl]=ee*(1-.22*al)+G*.42*(edge*(1-side)+ed2*side+.25*(edge+ed2))*f
                n[sl]=nn*(1-.20*al)[...,None]+((edge*.014+ed2*.004)*amb*f)[...,None]
        # --- goutte
        rx=r*(1-.10*st); ry=r*(1.18+.42*st); m=int(ry*1.35)+4
        x0,x1,y0,y1=int(cx-m),int(cx+m),int(cy-m),int(cy+m)
        if x0<0 or y0<0 or x1>=w or y1>=h: continue
        gx,gy=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); u=(gx-cx)/rx; v=(gy-cy)/ry
        wf=1-.42*np.clip(-v,0,1)**1.35*(.5+.5*st); u=u/wf; th=np.arctan2(v,u); d=np.sqrt(u*u+v*v)*(1+.07*np.sin(2*th+jj)+.05*np.sin(3*th+2.1*jj+T*1.3*st))
        al=sm(1+1.1/r-d,0,3.4/r); H=np.sqrt(np.clip(1-d*d,0,1)); sl=(slice(y0,y1),slice(x0,x1)); f=fade[y0:y1]
        sh=np.exp(-np.maximum(np.sqrt(((gx-cx)/rx)**2+((gy-cy-ry*.22)/ry)**2)-.8,0)**2/.05)*.5*(1-al)
        k=-(1.0+1.5*(1-H)); mx=(cx+(gx-cx)*k).astype(np.float32); my=(cy+(gy-cy)*k).astype(np.float32)   # image renversee
        ee=cv2.remap(e,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); nn=cv2.remap(n,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        body=(.36+.5*H)*(1-.30*sm(d,.70,1.0)*sm(.3-v,0,1)); G=float(gl[int(cy),int(cx)])
        L=np.array([665-cx,1077-cy]); L=L/(np.hypot(*L)+60); fac=u*L[0]+v*L[1]
        rim=np.exp(-((d-.78)/.15)**2)*sm(fac,.15,.85)                     # bord eclaire par le neon
        cau=np.exp(-((d-.55)/.22)**2)*sm(-fac,.2,.9)                       # lumiere concentree en face
        ky=np.exp(-(((u+.22+.25*v)/.34)**2+((v+.40)/.17)**2)**1.6)*(1-.7*np.exp(-((u+.18)/.05)**2))              # reflet du ciel
        cr=.5*np.exp(-((d-.82)/.10)**2)*sm(-v-.25*u,.35,.95)
        e2=ee*body+G*(1.15*rim+.5*cau)+G*.35*ky; n2=nn*(body*(.55+.35*sm(v,-.2,.9)))[...,None]+((.34*ky+.13*cr)*amb*f)[...,None]
        e[sl]=e[sl]*(1-sh)*(1-al)+e2*al*np.minimum(f*1.2,1); n[sl]=n[sl]*(1-sh)[...,None]*(1-al)[...,None]+n2*al[...,None]
    return e,n
