import sys;sys.path.insert(0,'py');from plans import *;import soundfile as sf,scipy.signal as ss_
sr=48000;M,_=sf.read('son/mix_v5.wav');N=len(M);O=np.zeros((N+sr,2));rng=np.random.default_rng(5)
def s(i,a=0,b=None,hp=250):
    x,_=sf.read(f'sfx/{i}.wav');m=abs(x).max(1);k=int(a*sr)+int(np.argmax(m[int(a*sr):]>.25*m[int(a*sr):].max()));x=x[max(k-48,0):]
    x=x[:int(b*sr)] if b else x;x=ss_.sosfilt(ss_.butter(2,hp,'high',fs=sr,output='sos'),x,axis=0);e=min(len(x)//4,int(.02*sr));x=x.copy();x[-e:]*=np.linspace(1,0,e)[:,None];return x/abs(x).max()
def add(x,t,db,pan=0):
    i=int(round(t*sr));x=x[:max(0,len(O)-i)]*10**(db/20);x=x*np.array([1-max(pan,0),1+min(pan,0)]);O[i:i+len(x)]+=x
def bip(f,d): t=np.arange(int(d*sr))/sr;e=np.minimum(1,np.minimum(t/.003,(d-t)/.008));return np.repeat((np.sin(2*np.pi*f*t)*e)[:,None],2,1)
nik,dur,lens,dig=s(1434),s(1430),s(1433),s(1432,0.2,.25)
# photos : recree a partir de l'extrait de l'utilisateur (bips 3996 Hz de 32 ms tous les 65 ms, mecanique en rafale, sifflement 5480 Hz)
def tic(f0,d=.013):
    n=int(d*sr);x=rng.normal(0,1,(n,2));x=ss_.sosfilt(ss_.butter(2,[f0*.55,min(f0*1.7,20000)],'band',fs=sr,output='sos'),x,axis=0)*np.exp(-np.arange(n)/sr/.0028)[:,None];return x/abs(x).max()
def meca(k=1):           # miroir qui monte, rideau, miroir qui retombe : deux claquements a 13 ms, deux fois
    o=np.zeros((int(.19*sr),2))
    for dt,f,g in((0,5200,1.),(.013,9500,.75),(.030,2600,.55),(.078,6800,.62),(.091,10500,.5),(.104,2100,.38)):
        z=tic(f)*g;a=int(dt*sr);o[a:a+len(z)]+=z
    return o/abs(o).max()
def sifflet(d=.42):      # le flash se recharge
    t=np.arange(int(d*sr))/sr;x=np.sin(2*np.pi*5480*t)*(.72+.28*np.sign(np.sin(2*np.pi*27*t)))*np.minimum(t/.03,1)*np.clip((d-t)/.16,0,1);return np.repeat(x[:,None],2,1)
def coup(f0=105,f1=40,d=.55):   # impact grave
    t=np.arange(int(d*sr))/sr;x=np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/.045))/sr)*np.exp(-t/.17)*np.minimum(t/.002,1);return np.repeat(x[:,None],2,1)
def aspire(d=.16):       # aspiration inversee quand la silhouette s'allume
    n=int(d*sr);u=np.linspace(0,1,n);x=ss_.sosfilt(ss_.butter(2,[1800,9000],'band',fs=sr,output='sos'),rng.normal(0,1,(n,2)),axis=0)*(u**2.4)[:,None];x[-48:]*=np.linspace(1,0,48)[:,None];return x/abs(x).max()
PAN={a[0]:(0 if a[4] is None else (.5-a[4][0])*1.1) for l in RAF.values() for a in l}     # le son vient du cote de la fenetre
for t,fort in CLICS:
    pan=PAN[t];e=-4.5*round((t-T(32))/.3462) if t>T(32) else 0;add(nik,t-.004,(-3.5 if fort else -5.5)+e,pan);add(meca(),t-.002,(-5 if fort else -6.5)+e,pan);add(dur,t-.004,(-9 if fort else -13)+e,pan)
for t in BIPS:
    for k in range(3): add(bip(3996,.032),t-.205+.065*k,-13)
    add(sifflet(),t+.10,-27)
for p in P:
    if p[8]=='expo': add(meca(),p[1]-.002,-8);add(nik,p[1]-.004,-9)
for n,a in SIL.items():
    f=next(p[2] for p in P if p[0]==n)-a;add(aspire(),f-.16,-12);add(tic(3000),f-.065,-11);add(tic(7000),f-.033,-12)
for t,db in((T(7),-13),(T(16),-13),(T(28),-10),(T(32),-10)): add(coup(),t,db)
# neon : gresillement qui suit exactement la lumiere
def buzz(n,t0,t1,db):
    t=np.arange(int((t1-t0)*sr))/sr;g=np.array([neon(n,t0+i*.002) for i in range(int((t1-t0)/.002)+1)]);g=np.interp(t,np.arange(len(g))*.002,np.clip(g,0,2.2))
    q=sum(np.sign(np.sin(2*np.pi*100*k*t+k))/k for k in(1,2,3));q=ss_.sosfilt(ss_.butter(2,[700,5200],'band',fs=sr,output='sos'),q);b=q/abs(q).max()
    c,_=sf.read('sfx/2593.wav');c=np.resize(c.mean(1),len(t));c=ss_.sosfilt(ss_.butter(2,900,'high',fs=sr,output='sos'),c);c/=abs(c).max()
    inst=np.clip(1-np.abs(g-1.25),0,1)*0+np.where(t+t0>(T(14) if n=='n1' else 6.324),.0,1.)
    fin=np.interp(t+t0,[X0,X0+.05],[0,1]) if n=='i3' else 0
    x=(b*.55+c*.75*np.maximum(inst,fin))*(g/1.5)**1.3;e=int(.01*sr);x[:e]*=np.linspace(0,1,e);x[-e:]*=np.linspace(1,0,e);add(np.repeat(x[:,None],2,1),t0,db)
    return g
g=buzz('n1',T(12),T(16),-6.5);buzz('i3',5.98,X0+DS*.9,-21)
pop=s(2365,0,.10,500)
last=0
for i in range(1,int((T(16)-T(12))/.002)):          # chaque allumage claque
    a,b=neon('n1',T(12)+(i-1)*.002),neon('n1',T(12)+i*.002)
    if b-a>.5: add(pop,T(12)+i*.002,-9 if b<2 else -4)
for t,d in((6.05,-22),(6.17,-25),(6.28,-21)): add(pop,t,d)
add(s(2595,.15,.3,500),T(12)+.01,-13)
# batterie faible, ecran qui s'eteint, courant qui revient
tt=np.arange(int(.22*sr))/sr;z=np.sin(2*np.pi*np.cumsum(5200*np.exp(-tt*16)+90)/sr)*np.exp(-tt*13);zap=np.repeat(z[:,None],2,1);add(zap,X0+DS*.86,-17);add(zap,25.90,-15)
add(s(1808,0,.3),9.22,-9);add(s(2597,0,.30,800),9.30,-24)
# capteur video : parasites sur les glitchs
add(s(1457,0,.24,500),T(8)-.06,-11);add(s(1457,.1,.20,500),T(12)-.05,-14)
# vrilles : souffle qui tourne d'une oreille a l'autre
def souffle(d=.30):
    n=int(d*sr);x=rng.normal(0,1,(n,2));u=np.linspace(0,1,n);o=np.zeros_like(x);h=512
    for i in range(0,n-2*h,h):
        f=700+4200*np.sin(np.pi*(i+h)/n)**2;o[i:i+2*h]+=ss_.sosfilt(ss_.butter(2,[f*.6,f*1.5],'band',fs=sr,output='sos'),x[i:i+2*h],axis=0)*np.hanning(2*h)[:,None]
    o*=(np.sin(np.pi*u)**2)[:,None];return o/abs(o).max()
for p in P:
    if p[8] in('whip','whipv','vrille'):
        x=souffle(.34 if p[8]=='vrille' else .30)
        if p[8]=='vrille':
            u=np.linspace(-1,1,len(x));g=1 if p[0] in('d2','d11') else -1;x=x*np.stack([1-.75*np.clip(g*u,0,1),1-.75*np.clip(-g*u,0,1)],1)
            add(coup(150,60,.22),p[1],-17)
        add(x,p[1]-.17,-10 if p[8]=='vrille' else -13)
O=O[:N]
env=np.abs(O).max(1);env=ss_.sosfiltfilt(ss_.butter(1,12,'low',fs=sr,output='sos'),env).clip(0);duck=1-np.clip(env*.55,0,.28)   # la musique s'efface a peine sous les bruitages
L=M*duck[:,None]+O;print('pic',abs(L).max());sf.write('son/final_brut.wav',L.astype('float32'),sr,subtype='FLOAT');sf.write('son/bruits.wav',O.astype('float32'),sr,subtype='FLOAT')
for nom,a,b in(('bips',T(5.5)-.21,T(5.5)-.01),('neon',T(12.5),T(13.7)),('photo drop',T(11),T(11)+.2)):
    f=lambda x:20*np.log10(np.sqrt((ss_.sosfilt(ss_.butter(2,1000,'high',fs=sr,output='sos'),x,axis=0)[int(a*sr):int(b*sr)]**2).mean())+1e-9)
    print(nom,'musique >1k',round(f(M),1),'bruitage >1k',round(f(O),1))
