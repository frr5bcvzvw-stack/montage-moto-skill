import sys,os,cv2,numpy as np,subprocess,onnxruntime as ort
from scipy.ndimage import median_filter,gaussian_filter1d
from edl import *
cv2.setNumThreads(1)
# plan: (temps source de reference, telephone, compteur)
Q=dict(
E=(22.1,[(724,532),(862,532),(870,850),(718,850)],[(880,690),(1130,725),(1110,870),(860,870)]),
F=(34.0,[(460,400),(640,376),(704,756),(530,780)],[(770,550),(1110,535),(1110,705),(750,705)]),
H=(30.7,[(296,634),(464,600),(545,985),(380,1020)],[(620,680),(890,660),(915,870),(560,870)]),
J=(97.9,[(470,500),(660,490),(680,880),(494,890)],[(690,655),(1040,655),(1040,830),(670,830)]),
N=(60.0,[(610,340),(780,332),(796,700),(632,716)],[(830,545),(1140,550),(1140,680),(810,680)]),
T=(110.6,[(790,626),(956,610),(990,985),(824,1000)],[(1000,740),(1210,740),(1210,900),(980,900)]),
G=(10.7,[(627,452),(712,452),(714,622),(634,628)],[(720,544),(890,546),(886,626),(720,626)]),
K=(23.6,[(686,494),(810,480),(836,740),(716,750)],[(850,600),(1070,595),(1060,705),(840,705)]),
L=(13.0,[(604,280),(680,276),(696,434),(620,446)],[(710,368),(850,368),(850,436),(710,436)]),
S=(14.4,[(674,486),(784,480),(796,720),(690,726)],[(815,606),(1040,612),(1030,720),(806,720)]),
C=(5.4,[(1335,632),(1445,622),(1490,765),(1385,790)],None))
def frames(k,w,h):
    p=subprocess.Popen(f'ffmpeg -v fatal -threads 1 -i pl/{k}.mkv -vf scale={w}:{h}:flags=area:in_range=pc:in_color_matrix=bt2020,format=rgb24 -f rawvideo -'.split(),stdout=subprocess.PIPE)
    while 1:
        b=p.stdout.read(w*h*3)
        if len(b)<w*h*3:return
        yield np.frombuffer(b,'uint8').reshape(h,w,3)
o=ort.SessionOptions();o.intra_op_num_threads=1;det=ort.InferenceSession('m/pl.onnx',o);dn=det.get_inputs()[0].name
def plates(f,th=.25):
    R=[]
    for x0,y0,w in ((0,0,640),(400,0,640),(800,0,640)):
        c=f[y0:y0+w,x0:x0+w];q=np.full((640,640,3),114,'uint8');q[:c.shape[0],:c.shape[1]]=c
        p=det.run(None,{dn:(q.astype('float32')/255).transpose(2,0,1)[None]})[0][0];p=p.T if p.shape[0]<p.shape[1] else p
        for a,b,ww,hh,v in p[p[:,4]>th][:,:5]: 
            if ww<200 and hh<100: R.append((x0+a-ww/2,y0+b-hh/2,ww,hh,v))
    return R
sift=cv2.SIFT_create(1500,contrastThreshold=.012);sift2=cv2.SIFT_create(800,contrastThreshold=.01);bf=cv2.BFMatcher();cl=cv2.createCLAHE(3,(8,8))
def run(k):
    i=IX[k];_,_,n,a,v,_p=S[i];F=list(frames(k,W,H));n_=len(F)
    gray=[cl.apply(cv2.resize(cv2.cvtColor(f,cv2.COLOR_RGB2GRAY),(960,540),interpolation=cv2.INTER_AREA)) for f in F]
    Pm=np.zeros((n_,H//2,W//2),'uint8');info=''
    if k in Q:
        tr,ph,ds=Q[k];r=min(n_-1,max(0,round((tr-a)*120/v)));polys=[np.float32(p) for p in (ph,ds) if p]
        al=np.vstack(polys);x0,y0=al.min(0);x1,y1=al.max(0);m=np.zeros((H,W),'uint8');mg=(130,60) if k!='C' else (260,200)
        m[int(max(0,y0-mg[1])):,int(max(0,x0-mg[0])):int(min(W,x1+330))]=255
        KP,D0=sift.detectAndCompute(gray[r],cv2.resize(m,(960,540)));P0=np.float32([q.pt for q in KP])*1.5;A=np.full((n_,4),np.nan)
        for j in range(0,n_):
            if j%3 and j!=n_-1: continue
            kp,d=sift.detectAndCompute(gray[j],None)
            if d is None or len(d)<10: continue
            g=[x for x,y in bf.knnMatch(D0,d,k=2) if x.distance<.75*y.distance]
            if len(g)<8: continue
            h,inl=cv2.estimateAffinePartial2D(P0[[x.queryIdx for x in g]],np.float32([kp[x.trainIdx].pt for x in g])*1.5,ransacReprojThreshold=6,maxIters=4000)
            if h is None or inl.sum()<8: continue
            s=np.hypot(h[0,0],h[1,0])
            if .5<s<2: c=np.float32([[W/2,H*.85]]);q=cv2.transform(c[None],h)[0][0];A[j]=(h[0,0],h[1,0],*q)
        ok=~np.isnan(A[:,0]);J=np.arange(n_);info=f'suivi {ok.sum()}/{(n_+2)//3} trou {int(np.diff(np.r_[0,J[ok],n_-1]).max())}'
        A=np.stack([gaussian_filter1d(median_filter(np.interp(J,J[ok],A[ok,c]),7),1.5) for c in range(4)],1)
        # le telephone vibre par rapport au guidon : recalage sur son ecran clair
        def blob(j,p):
            x0,y0=np.maximum(p.min(0)-55,0).astype(int);x1,y1=np.minimum(p.max(0)+55,[W,H]).astype(int)
            if y1-y0<60 or x1-x0<60:return None
            r=F[j][y0:y1,x0:x1].min(2);z=np.zeros(r.shape,'uint8');cv2.fillPoly(z,[(p-[x0,y0]).astype(int)],1);z=cv2.dilate(z,np.ones((61,61)))
            b=cv2.morphologyEx(((r>118)&(z>0)).astype('uint8'),cv2.MORPH_OPEN,np.ones((13,13)));nl,L,st,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((15,15))))
            if nl<2:return None
            q=1+int(np.argmax(st[1:,4]))
            if st[q,4]<.2*cv2.contourArea(p.astype('float32')):return None
            row=(L[:max(20,st[q,1]+90)]==q);yy_,xx_=np.where(row);return np.array([x0+xx_.mean(),y0+np.percentile(yy_,2)])
        def pos(j,p):
            ca,sa,cx,cy=A[j];return (p-[W/2,H*.85])@np.array([[ca,-sa],[sa,ca]]).T+[cx,cy]
        off=np.zeros((n_,2))
        if ds:
            b0=blob(r,pos(r,polys[0]));O=np.full((n_,2),np.nan)
            if b0 is not None:
                rel=b0-pos(r,polys[0])[:2].mean(0)
                for j in range(n_):
                    P=pos(j,polys[0]);b=blob(j,P)
                    if b is not None:
                        d_=b-P[:2].mean(0)-rel
                        if np.abs(d_).max()<60:O[j]=d_
                g_=~np.isnan(O[:,0])
                if g_.sum()>.5*n_: off=np.stack([gaussian_filter1d(median_filter(np.interp(J,J[g_],O[g_,c]),9),1.5) for c in (0,1)],1);info+=f' recale {g_.sum()} max {np.abs(off).max():.0f}'
        PH=[pos(j,polys[0])+off[j] for j in range(n_)]
        if n==5 or k=='G':
            m2=np.zeros((H,W),'uint8');cv2.fillPoly(m2,[np.round(polys[0]).astype(int)],255);K2,D2=sift2.detectAndCompute(cv2.cvtColor(F[r],cv2.COLOR_RGB2GRAY),m2);B2=np.float32([q.pt for q in K2]);X=np.full((n_,8),np.nan)
            for j in range(0,n_,2):
                p=pos(j,polys[0]);x0,y0=np.maximum(p.min(0)-90,0).astype(int);x1,y1=np.minimum(p.max(0)+90,[W,H]).astype(int)
                if y1-y0<50 or x1-x0<50: continue
                kp,d=sift2.detectAndCompute(cv2.cvtColor(F[j][y0:y1,x0:x1].copy(),cv2.COLOR_RGB2GRAY),None)
                if d is None or len(d)<8: continue
                g=[x for x,y in bf.knnMatch(D2,d,k=2) if x.distance<.8*y.distance]
                if len(g)<7: continue
                h,inl=cv2.estimateAffinePartial2D(B2[[x.queryIdx for x in g]],np.float32([kp[x.trainIdx].pt for x in g])+np.float32([x0,y0]),ransacReprojThreshold=4,maxIters=4000)
                if h is None or inl.sum()<7: continue
                q=cv2.transform(polys[0][None],h)[0]
                if np.abs(q-p).max()<110: X[j]=(q-p).ravel()
            g_=~np.isnan(X[:,0]);info+=f' tel {g_.sum()}/{(n_+1)//2} trou {int(np.diff(np.r_[0,J[g_],n_-1]).max())}'
            if g_.sum()>8:
                Z=np.stack([gaussian_filter1d(median_filter(np.interp(J,J[g_],X[g_,c]),7),1.2) for c in range(8)],1)
                PH=[pos(j,polys[0])+Z[j].reshape(4,2) for j in range(n_)]
        for j in range(n_):
            cv2.fillPoly(Pm[j],[np.round(PH[j]/2).astype(int)],255)
            ca,sa,cx,cy=A[j];R=np.array([[ca,-sa],[sa,ca]])
            for q_,p in enumerate(polys[1:],1): cv2.fillPoly(Pm[j],[np.round(((p-[W/2,H*.85])@R.T+[cx,cy]+(off[j] if q_==0 else 0))/2).astype(int)],255)
    # plaques : detection toutes les 4 images, gardee sur les voisines
    ym={'E':480,'L':0,'C':0,'K':0,'S':0,'I':0,'A':700,'U':700,'O':700,'Q':700}.get(k,330)
    Dt={j:[q for q in plates(F[j],.15) if q[1]+q[3]<ym] for j in range(0,n_,8)} if ym else {};np_=sum(len(x) for x in Dt.values())
    for j in range(n_):
        for jj in (j//8*8-8,j//8*8,j//8*8+8,j//8*8+16) if k!='J' and k!='E' else (j//8*8,j//8*8+8):
            for x,y,w,h,v_ in Dt.get(jj,[]): cv2.rectangle(Pm[j],(int(x/2-3),int(y/2-3)),(int((x+w)/2+3),int((y+h)/2+3)),255,-1)
        Pm[j]=cv2.GaussianBlur(cv2.dilate(Pm[j],np.ones((9,9),'uint8')),(0,0),3)
    if Pm.max()>0: np.save(f'w/p{k}.npy',Pm)
    I=[]
    for q in (0,.2,.4,.6,.8,.999):
        j=int(q*(n_-1));f=F[j][...,::-1].copy();mm=cv2.resize(Pm[j],(W,H));f[mm>100]=f[mm>100]//2+np.uint8([0,0,120]);I.append(cv2.resize(f,(640,360)))
    cv2.imwrite(f'w/q_{k}.jpg',np.vstack([np.hstack(I[:3]),np.hstack(I[3:])]));print(k,n_,info,'plaques',np_,flush=True)
import time
for k in sys.argv[1]: t=time.time();run(k);print(round(time.time()-t),'s',flush=True)
