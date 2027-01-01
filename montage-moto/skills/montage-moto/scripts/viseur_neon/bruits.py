import sys;sys.path.insert(0,'py');from plans import *;import soundfile as sf,scipy.signal as ss_
sr=48000;M,_=sf.read('son/mix_v5.wav');N=len(M);O=np.zeros((N+sr,2));rng=np.random.default_rng(5)
def s(i,a=0,b=None,hp=250):
    x,_=sf.read(f'sfx/{i}.wav');m=abs(x).max(1);k=int(a*sr)+int(np.argmax(m[int(a*sr):]>.25*m[int(a*sr):].max()));x=x[max(k-48,0):]
    x=x[:int(b*sr)] if b else x;x=ss_.sosfilt(ss_.butter(2,hp,'high',fs=sr,output='sos'),x,axis=0);e=min(len(x)//4,int(.02*sr));x=x.copy();x[-e:]*=np.linspace(1,0,e)[:,None];return x/abs(x).max()
def add(x,t,db,pan=0):
    i=int(round(t*sr));x=x[:max(0,len(O)-i)]*10**(db/20);x=x*np.array([1-max(pan,0),1+min(pan,0)]);O[i:i+len(x)]+=x
def bip(f,d): t=np.arange(int(d*sr))/sr;e=np.minimum(1,np.minimum(t/.003,(d-t)/.008));return np.repeat((np.sin(2*np.pi*f*t)*e)[:,None],2,1)
nik,dur,lens,dig=s(1434),s(1430),s(1433),s(1432,0.2,.25)
# photos : bip de mise au point, moteur d'objectif, declencheur a l'instant de l'image figee
af=s(1436,0,.24,600)
for tp in PHOTOS:
    fort=tp>D
    add(af,tp-.44,-25 if not fort else -21)
    for k in(0,.085): add(bip(2750,.05),tp-.20+k,-21 if not fort else -17)
    add(nik,tp-.004,-4 if not fort else -3)
    add(dur,tp-.004,-15 if not fort else -9)
for k,t in enumerate(CLICS): add([lens,nik,dig][k%3] if t<T(25) else nik,t-.002,-5.5,(-1)**k*.25)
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
for k in(0,.13): add(bip(1250,.07),7.34+k,-25)
tt=np.arange(int(.22*sr))/sr;z=np.sin(2*np.pi*np.cumsum(5200*np.exp(-tt*16)+90)/sr)*np.exp(-tt*13);zap=np.repeat(z[:,None],2,1);add(zap,X0+DS*.86,-17);add(zap,25.90,-15)
add(s(1808,0,.3),9.22,-9);add(s(2597,0,.30,800),9.30,-24)
# capteur video : parasites sur les glitchs
add(s(1457,0,.24,500),T(8)-.06,-11);add(s(1457,.1,.20,500),T(12)-.05,-14)
# filages : souffle bref
def souffle(d=.30):
    n=int(d*sr);x=rng.normal(0,1,(n,2));u=np.linspace(0,1,n);o=np.zeros_like(x);h=512
    for i in range(0,n-2*h,h):
        f=700+4200*np.sin(np.pi*(i+h)/n)**2;o[i:i+2*h]+=ss_.sosfilt(ss_.butter(2,[f*.6,f*1.5],'band',fs=sr,output='sos'),x[i:i+2*h],axis=0)*np.hanning(2*h)[:,None]
    o*=(np.sin(np.pi*u)**2)[:,None];return o/abs(o).max()
for p in P:
    if p[8] in('whip','whipv'): add(souffle(),p[1]-.16,-23 if p[1]<D else -13)
O=O[:N]
env=np.abs(O).max(1);env=ss_.sosfiltfilt(ss_.butter(1,12,'low',fs=sr,output='sos'),env).clip(0);duck=1-np.clip(env*.55,0,.28)   # la musique s'efface a peine sous les bruitages
L=M*duck[:,None]+O;print('pic',abs(L).max());sf.write('son/final_brut.wav',L.astype('float32'),sr,subtype='FLOAT');sf.write('son/bruits.wav',O.astype('float32'),sr,subtype='FLOAT')
for nom,a,b in(('photo intro',2.05,2.25),('neon',T(12.5),T(13.7)),('photo drop',T(11),T(11)+.2)):
    f=lambda x:20*np.log10(np.sqrt((ss_.sosfilt(ss_.butter(2,1000,'high',fs=sr,output='sos'),x,axis=0)[int(a*sr):int(b*sr)]**2).mean())+1e-9)
    print(nom,'musique >1k',round(f(M),1),'bruitage >1k',round(f(O),1))
