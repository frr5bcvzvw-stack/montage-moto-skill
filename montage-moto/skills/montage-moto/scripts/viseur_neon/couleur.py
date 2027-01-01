import numpy as np,cv2
f32=lambda v:np.asarray(v,'float32'); cl=lambda x:np.clip(x,0,1); ss=lambda x:(lambda u:u*u*(3-2*u))(cl(x))
Y=f32([.2126,.7152,.0722]); M1=f32([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]); M2=f32([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
I1=np.linalg.inv(M1).astype('float32');I2=np.linalg.inv(M2).astype('float32')
def oklab(l): return np.cbrt(cv2.transform(l,M1))@M2.T
def delab(o): return cv2.transform(cv2.transform(o,I2)**3,I1)
lin=lambda x:np.maximum(x,0)**2.4
gb=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def petit(x,k): return cv2.resize(x,(x.shape[1]//k,x.shape[0]//k),interpolation=cv2.INTER_AREA)
def guide(I,r,e):
    k=(2*r+1,)*2;b=lambda z:cv2.boxFilter(z,-1,k);m=b(I);v=b(I*I)-m*m;a=v/(v+e);return b(a)*I+b(m-a*m)
def mesure(ims):
    """une seule mesure par plan : exposition et dominante"""
    p=np.concatenate([oklab(lin(petit(i,8))).reshape(-1,3) for i in ims]);L=p[:,0];c=np.hypot(p[:,1],p[:,2])
    n=(L>.25)&(L<.72)&(c<.045);d=p[n,1:].mean(0) if n.sum()>200 else f32([0,0]);s=L[L<.80]
    return dict(med=float(np.median(s)),p95=float(np.percentile(L[L<.93],95)),dom=f32(d))
CIB=f32([-.0035,-.0125])    # gris commun : froid, legerement cyan
def courbe(L,gain):
    # L oklab. pied doux, milieu tendu, epaule douce
    L=L*gain;p=.46;k=1.40
    lo=p*np.power(np.maximum(L,0)/p,k);hi=1-(1-p)*np.power(np.maximum(1-L,0)/(1-p),1.20)
    s=np.where(L<p,lo,hi)
    s=s*.92+L*.08;return np.where(s>.80,.80+.145*np.tanh((s-.80)/.155),s)
def grade(x,st,cx=.5,cy=.5,r=.62,force=1.,ciel=1.):
    """x : 0..1 gamma bt709 -> lineaire bt709 (1 = blanc diffus, lampes au-dessus)"""
    H,W=x.shape[:2];o=oklab(lin(x));L=o[...,0];mx0=x.max(-1)
    a=o[...,1]-(st['dom'][0]-CIB[0])*1.0*ss(L/.3);b=o[...,2]-(st['dom'][1]-CIB[1])*1.0*ss(L/.3)
    # relief : matiere moyenne + detail fin, sans halo (filtre guide)
    g1=guide(L,max(3,W//55),.0016);g0=guide(L,max(1,W//480),.0004)
    d1=g0-g1;d0=L-g0;t=ss(L/.10)*(1-.6*ss((L-.80)/.15))
    L2=g1+d1*(1+.55*t)+d0*(1+.55*t)
    gain=min(np.clip((.385/max(st['med'],.1))**.55,.80,1.25),1.17-.30*ss((st['p95']-.62)/.25));L2=courbe(L2,gain)
    c=np.hypot(a,b);h=np.degrees(np.arctan2(b,a))%360
    w=lambda m,l:np.exp(-((((h-m+180)%360)-180)/l)**2)*ss((c-.03)/.05)
    ro=w(18,30);ora=w(58,20);ve=w(125,42);cy_=w(205,30);rose=w(2,18)
    # rouges sang (le rose du lettrage devient rouge), oranges denses, verts et cyans tenus
    hh=np.where(h>200,h-360,h);viv=ss((c-.055)/.06);nh=h+((21+6*ss((x.max(-1)-.80)/.12))-hh)*.85*np.maximum(rose,ro)*viv*(1-ss((hh-31)/9));nh=np.radians(nh);k=1.0+(.62*viv-.34)*ro+(.30*viv-.28)*ora-.50*ve-.38*cy_;L2=L2*(1-(.07+.10*viv)*ro-.20*ve-.06*cy_)
    a=np.cos(nh)*c*k;b=np.sin(nh)*c*k
    # ciel et reflets blancs : plus denses, degrades vers le haut
    yy=np.linspace(0,1,H,dtype='float32')[:,None];hl=ss((L-.80)/.20)*(1-ss((c-.05)/.04))*(1-ss((yy-.55)/.35))
    L2=L2*(1-hl*ciel*(.19-.16*yy));b=b-hl*.014*(1-.6*yy);a=a-hl*.005
    # lumiere dirigee sur la moto
    X=np.linspace(0,1,W,dtype='float32')[None];R=np.sqrt(((X-cx)/r)**2+((yy-cy)/(r*1.15))**2);lu=1.055-.17*ss((R-.35)/1.0)
    L2=L2*lu
    # bascule : ombres bleu petrole, lumieres a peine chaudes
    om=(1-ss((L2-.06)/.40))*ss(L2/.07);ha=ss((L2-.50)/.35)*(1-hl)
    a=a-.0060*om+.0015*ha;b=b-.0085*om+.0060*ha
    c2=np.hypot(a,b);k=np.minimum(1,(.055+L2*.42)/np.maximum(c2,1e-4));a=a*k;b=b*k
    # bordeaux / rouge sang : plus dense et plus lumineux que tout le reste ; feuillage d'automne tire vers le bordeaux
    c3=np.hypot(a,b);h3=np.degrees(np.arctan2(b,a));rg=np.exp(-((h3-20)/17)**2)*ss((c3-.022)/.05)
    au=np.exp(-((h3-46)/16)**2)*ss((c3-.018)/.03)*(1-ss((L2-.46)/.12))*(1-ss((mx0-.80)/.1))
    h4=np.radians(h3+(19-h3)*np.maximum(.55*rg,.72*au));g3=1+.58*rg+.80*au;pl=.100+L2*.40
    c4=np.minimum(c3*g3,np.maximum(pl,c3));a=c4*np.cos(h4);b=c4*np.sin(h4);L2=L2*(1+.085*rg*ss(c3/.10)+.16*au)
    ne=(1-np.maximum(rg,au))*(1-ora)*.16;a=a*(1-ne);b=b*(1-ne)
    z=np.stack([L2,a,b],-1).astype('float32')
    y=np.maximum(delab(z),0)
    # lampes : elles depassent le blanc (HDR), avec un halo d'objectif discret
    mx=x.max(-1);sat=ss((c-.12)/.07)*ss((mx-.72)/.2)*np.maximum(ro,.6*ora)
    wl=st.get('lampe',None);lam=sat*1.1
    if wl is not None:
        for (x0,y0,x1,y1) in wl: lam=lam+2.6*ss((mx-.90)/.08)*ss((X-x0)/.02)*ss((x1-X)/.02)*ss((yy-y0)/.03)*ss((y1-yy)/.03)
    y=y*(1+lam[...,None]*.9)
    e=petit(y*cl(lam)[...,None],8);y=y+cv2.resize(gb(e,2)*.16+gb(e,9)*.13,(W,H),interpolation=cv2.INTER_LINEAR)
    return y
T=f32([[.627404,.329283,.043313],[.069097,.919540,.011362],[.016391,.088013,.895595]])
def hlg(y):
    """lineaire bt709 (1 = 203 nits) -> signal HLG bt2020"""
    z=np.maximum(cv2.transform(y.astype('float32'),T),0)*.203;l=np.maximum(z@f32([.2627,.678,.0593]),1e-6)[...,None]
    e=z*l**(1/1.2-1);e=np.minimum(e,1);return np.where(e<=1/12,np.sqrt(3*e),.17883277*np.log(np.maximum(12*e-.28466892,1e-6))+.55991073).astype('float32')
def sdr(y):
    """apercu sdr"""
    l=(y@Y)[...,None];m=y.max(-1,keepdims=True);k=np.where(m>.8,(.8+.2*np.tanh((m-.8)/.6))/np.maximum(m,1e-6),1);return cl(y*k)**(1/2.4)
def joyeux(x,st):
    """ambiance dessin anime : claire, chaude, coloree, contraste doux"""
    H,W=x.shape[:2];o=oklab(lin(x));L=o[...,0];a=o[...,1]-st['dom'][0]*ss(L/.3);b=o[...,2]-st['dom'][1]*ss(L/.3)
    g1=guide(L,max(3,W//55),.0016);L=g1+(L-g1)*1.22
    L=np.maximum(L,0)*min(.54/max(st['med'],.1),1.30);L=.045+.955*np.power(np.clip(L,0,1.2),.90);L=np.where(L>.84,.84+.13*np.tanh((L-.84)/.13),L)
    c=np.hypot(a,b);k=1+.45*ss((c-.02)/.05);a=a*k;b=b*k
    yy=np.linspace(0,1,H,dtype='float32')[:,None];ciel=ss((o[...,0]-.80)/.14)*(1-ss((c-.05)/.04))*(1-ss((yy-st.get('hor',.40))/st.get('dh',.25)))
    mi=ss(L/.35)*(1-ciel)
    a=a+.006*mi-.024*ciel;b=b+.021*mi-.062*ciel;L=L-.075*ciel*(1-yy)      # sol dore, ciel bleu pastel
    y=np.maximum(delab(np.stack([L,a,b],-1).astype('float32')),0);e=petit(np.minimum(y,1),8)
    return y*.93+cv2.resize(gb(e,5),(W,H),interpolation=cv2.INTER_LINEAR)*.10*f32([1.08,1.,.86])
