import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,lfilter,fftconvolve,resample_poly,iirpeak
sr=48000; T=21.3; N=int(T*sr); t=np.arange(N)/sr; rng=np.random.default_rng(7)
# (time, rpm, throttle) ; video cuts at 5.47 / 10.89 / 16.22, bridge at 17.56
K=[(0,3900,.35),(2.2,4100,.35),(4.3,4200,.40),(4.7,4700,.85),(5.40,6700,1),
   (5.50,5200,1),(8.10,8100,1),(8.20,6300,1),(9.6,7500,1),(10.2,6600,.25),(10.89,5000,.2),
   (10.95,3600,.30),(13.2,3400,.30),(14.2,3900,.6),(15.5,5900,.95),(16.18,6900,1),
   (16.28,5300,.9),(17.5,6900,1),(18.35,8000,1),(18.45,6300,.9),(19.4,6900,.6),(21.3,5600,.35)]
k=np.array(K); rpm=np.interp(t,k[:,0],k[:,1]); load=np.interp(t,k[:,0],k[:,2])
sm=lambda x,ms:np.convolve(np.pad(x,(int(ms*sr/2000),)*2,'edge'),np.hanning(2*int(ms*sr/2000)+1)/np.hanning(2*int(ms*sr/2000)+1).sum(),'valid')
rpm=sm(rpm,60); load=sm(load,60)
wob=sosfilt(butter(2,3,'low',fs=sr,output='sos'),rng.standard_normal(N)); rpm*=1+.006*wob/wob.std()
for s in (5.45,8.15,16.23,18.40): load*=1-.9*np.exp(-((t-s)/.040)**4)     # quick upshifts
ph=np.cumsum(rpm/120/sr)
x=np.zeros(N); env=np.zeros(N)
for off,g in ((0,1.0),(.375,.93)):                                       # 270 deg crank: 270/450 deg firing gaps
    p=ph-off; c=np.floor(p).astype(int); c-=c.min(); f=p-np.floor(p)
    a=1+.07*rng.standard_normal(c.max()+2); w=.030+.012*(1-load)
    u=f/w; pul=u*np.exp(1-u)-.32*np.clip((f-.13)/.09,0,None)*np.exp(1-np.clip((f-.13)/.09,0,None))
    x+=g*a[c]*pul; env+=g*a[c]*np.exp(-f/.10)
x*=.25+.75*load
noise=rng.standard_normal(N); bp=lambda s,l,h,o=2:sosfilt(butter(o,(l,h),'band',fs=sr,output='sos'),s)
x+=.16*bp(noise,250,2600)*env*(.2+.8*load)
def pipe(s,ms,fb,lp):                                                    # exhaust reflections
    D=int(ms*sr/1000); a=np.zeros(D+2); a[0]=1; a[1]=-lp; a[D]+=fb*(1-lp); b=np.array([1,-lp]); return lfilter(b,a,s)
y=pipe(x,5.6,.62,.35)+.6*pipe(x,2.3,-.45,.3)
for f0,q,g in ((95,1.6,1.1),(185,2.2,.8),(410,2.5,.55),(880,3,.35)):
    b,a=iirpeak(f0,q,fs=sr); y+=g*lfilter(b,a,y)
y=sosfilt(butter(2,48,'high',fs=sr,output='sos'),y); lo=sosfilt(butter(2,1500,'low',fs=sr,output='sos'),y); hi=sosfilt(butter(1,5200,'low',fs=sr,output='sos'),y)
y=lo*(1-load)+hi*load; y/=np.sqrt((y**2).mean()); y=np.tanh(y*.9)
y*=.45+.55*np.interp(rpm,[3300,8200],[.55,1.15])*(.5+.5*load)
# small outdoor space, and a real echo only under the bridge
def rev(L,d): n=int(L*sr); return np.stack([bp(rng.standard_normal(n),180,4000)*np.exp(-np.arange(n)/sr/d) for _ in 'LR'],1)
def conv(s,ir): o=np.stack([fftconvolve(s,ir[:,i])[:N] for i in (0,1)],1); return o/np.sqrt((o**2).mean())*np.sqrt((s**2).mean())
br=np.exp(-((t-17.58)/.24)**4); st=np.stack([y,y],1)+.16*conv(y,rev(.25,.05))+.9*conv(y*br+1e-9,rev(1.4,.35))*0.45*np.sqrt(br.mean()*0+1)
st=st*(1+.25*br[:,None])
# true sound of the clip, shot by shot, wind rumble and hiss reduced
fx,_=sf.read('au/full.wav',always_2d=True); amb=np.zeros((N,2)); e=int(.03*sr)
for a,b,src in ((0,5.4667,162.15),(5.4667,10.8917,123.2),(10.8917,16.2167,29.5),(16.2167,21.3,195.44)):
    i0,i1=int(a*sr),min(N,int(b*sr)+e); n=i1-i0; seg=fx[int(src*sr):int(src*sr)+n].copy(); w=np.ones(n); w[:e]=np.linspace(0,1,e); w[-e:]=np.linspace(1,0,e); amb[i0:i1]+=seg*w[:,None]
amb=np.stack([bp(amb[:,i],110,2600) for i in (0,1)],1); amb/=np.sqrt((amb**2).mean())
st=st+1.5*np.stack([bp(st[:,i],320,2600) for i in (0,1)],1); st/=np.sqrt((st**2).mean()); m=st+.30*amb
f=np.ones(N); q=int(.04*sr); f[:q]=np.linspace(0,1,q); f[-2*q:]=np.linspace(1,0,2*q); m*=f[:,None]
db=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9)
solo=np.tanh(m*.20/.95)*.95; sf.write('au/moto_solo.wav',solo,sr,subtype='PCM_24')
mu,s0=sf.read('ref/a44.wav',always_2d=True); mu=resample_poly(mu[int(4*s0):int(25.3*s0)+2000],160,147,axis=0)[:N]
mus=mu*f[:,None]; r=10**((db(mus)-10.5)/20)/10**(db(m)/20)
# a bit louder on the first second, the drop run-up and the bridge
lift=1+.35*np.exp(-((t-.3)/.6)**2)+.55*np.exp(-((t-5.0)/.55)**2)+.45*np.exp(-((t-17.6)/.6)**2)
mix=mus*.84+m*r*lift[:,None]; pk=abs(mix).max(); mix*=min(1,.95/pk); sf.write('au/mix.wav',mix,sr,subtype='PCM_24')
print('solo',round(db(solo),1),abs(solo).max().round(2),'music',round(db(mus),1),'bike in mix',round(db(m*r*lift[:,None]),1),'mix',round(db(mix),1),'peak',round(pk,2))
print('phone band 300-3k: music',round(db(bp(mus[:,0],300,3000)),1),'bike',round(db(bp((m*r*lift[:,None])[:,0],300,3000)),1))
sf.write('au/engine_only.wav',(st*.15),sr)

D=5.4667; G=lambda p:10**(sm(np.interp(t,*zip(*p)),50)/20)
# automation in dB: bike comes forward while the music steps back
def boom(at,g,d):
    u=np.clip(t-at,0,None); on=(t>=at); q=2*np.pi*(46*u+38*.05*(1-np.exp(-u/.05)))
    return on*g*(np.sin(q)*np.exp(-u/d)*(1-np.exp(-u/.003))+.25*bp(noise,60,900)*np.exp(-u/.09))
def limit(z,c=.89):
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    n=int(.006*sr); g=np.minimum(1,c/np.maximum(maximum_filter1d(abs(z).max(1),2*n+1),1e-9)); return z*uniform_filter1d(g,n)[:,None],g.min()

s0g=min(1,.95/pk); M1=mus*.84*s0g; B1=m*r*lift[:,None]*s0g           # exactly the approved mix
bike=G([(0,0),(3.9,0),(4.4,2),(5.35,6),(D,6),(5.9,4),(7.2,0),(21.3,0)])
musg=G([(0,0),(3.95,0),(4.5,-2.5),(5.33,-5),(D-.02,-5),(D+.03,0),(21.3,0)])
u=np.clip(t-D,0,None); on=t>=D
q=2*np.pi*(44*u+75*.045*(1-np.exp(-u/.045)))                          # deep hit sliding down to 44 Hz
sub=np.tanh(2.4*np.sin(q)*np.exp(-u/.42))*(1-np.exp(-u/.002))           # saturated: overtones a phone can play
crack=(bp(noise,700,5000)*np.exp(-u/.055)*1.1+bp(noise,120,900)*np.exp(-u/.16)*.9)*(1-np.exp(-u/.001))
tail=np.stack([fftconvolve(on*bp(noise,150,2500)*np.exp(-u/.05),rev(1.6,.40)[:,i])[:N] for i in (0,1)],1); tail/=abs(tail).max()
rise=bp(noise,500,6000)*np.clip((t-(D-.75))/.70,0,1)**3*(t<D-.05)      # short breath in before the hit
im=(on*(.56*sub+1.15*crack)+.10*rise)[:,None]+.16*tail
gap=1-.88*np.clip(1-abs(t-(D-.035))/.035,0,1)**.5                        # 70 ms near-silence
duck=1-.35*on*np.exp(-u/.10)
gd=(gap*duck)[:,None]; M=M1*musg[:,None]*gd; B=B1*bike[:,None]*gd
mix3,g1=limit(M+B+im,.93); solo3,g2=limit(m*.20*bike[:,None]*.8*gd+im,.93)
sf.write('au/mix4.wav',mix3,sr,subtype='PCM_24'); sf.write('au/solo4.wav',solo3,sr,subtype='PCM_24')
d=abs(mix3-mix).max(1); print('identical to approved mix outside', t[d>.02].min().round(2),'-',t[d>.02].max().round(2),'s; limiter',g1.round(2),g2.round(2))
for a,z in ((1,3.9),(4.4,4.9),(4.9,5.4),(5.47,6.0),(6,7.2),(9,10.8)):
    s=slice(int(a*sr),int(z*sr)); print(a,z,'music',round(db(M[s]),1),'bike',round(db(B[s]),1),'total',round(db(mix3[s]),1))

o3,_=sf.read('au/mix3.wav',always_2d=True)
for nm,z in (('avant',o3),('apres',mix3)):
    h=lambda a,b:slice(int((D+a)*sr),int((D+b)*sr))
    print(nm,'juste avant',round(db(z[h(-.06,-.01)]),1),'impact 0-150ms',round(db(z[h(0,.15)]),1),'graves',round(db(bp(z[:,0],35,120)[h(0,.4)]),1),'telephone 300-4k',round(db(bp(z[:,0],300,4000)[h(0,.1)]),1))
