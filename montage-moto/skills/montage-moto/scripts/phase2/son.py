# music only: 5 s muffled, opens on the downbeat, brief dip in the tunnel. No motorcycle sound.
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
from scipy.ndimage import uniform_filter1d,maximum_filter1d
from edl import T,D,TUN
from words import M0
sr=48000;TU=TUN or 1e6;N=int(T*sr);t=np.arange(N)/sr;rng=np.random.default_rng(3)
x,s0=sf.read('son.wav',always_2d=True);x=(lambda g:resample_poly(x[int(M0*s0):],sr//g,s0//g,axis=0))(np.gcd(sr,s0))[:N];assert len(x)==N
bp=lambda z,l,h:sosfiltfilt(butter(2,(l,h),'band',fs=sr,output='sos'),z)
lp=lambda z,f:sosfiltfilt(butter(3,f,fs=sr,output='sos'),z,axis=0)
mono=lambda z,k:(1-k)*z+k*z.mean(1,keepdims=True)
ease=lambda a,b:(lambda p:(p*p*(3-2*p))[:,None])(np.clip((t-a)/(b-a),0,1))
low=mono(lp(x,520),.85)*10**(-5/20); mid=mono(lp(x,1500),.5)*10**(-3/20)
a=ease(4.35,4.92);b=ease(4.86,5.0)
y=(low*(1-a)+mid*a)*(1-b)+x*b
tu=ease(TU-.62,TU-.45)*(1-ease(TU-.03,TU+.004)); y=y*(1-tu)+(.45*x+.55*lp(x,900))*tu*.86
u=np.clip(t-D,0,None);on=t>=D;n1=rng.standard_normal(N)
rise=bp(n1,400,5000)*np.clip((t-4.2)/.76,0,1)**3*(t<4.965)*.07
sub=np.tanh(2*np.sin(2*np.pi*(44*u+75*.045*(1-np.exp(-u/.045))))*np.exp(-u/.45))*(1-np.exp(-u/.002))*on*.26
cr=(bp(n1,700,5000)*np.exp(-u/.05)+bp(n1,120,900)*np.exp(-u/.15)*.8)*on*(1-np.exp(-u/.001))*.32
gap=1-.8*np.clip(1-abs(t-(D-.03))/.03,0,1)**.5
y=y*gap[:,None]*.95+(rise+sub+cr)[:,None]
f=np.ones(N);f[:int(.25*sr)]=np.linspace(0,1,int(.25*sr))**1.5;q=int(.12*sr);f[-q:]=np.linspace(1,0,q)**1.5;y*=f[:,None]
n=int(.006*sr);g=np.minimum(1,.89/np.maximum(maximum_filter1d(abs(y).max(1),2*n+1),1e-9));y*=uniform_filter1d(g,n)[:,None]
sf.write('music.wav',y,sr,subtype='PCM_24')
db=lambda z:round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)
for p,q in((.5,4),(4.4,4.9),(5.05,6),(7,12),(14,20),(21.4,21.9),(22,24)): 
  s=slice(int(p*sr),int(q*sr));print(p,q,'niveau',db(y[s]),'aigus',db(bp(y[s].mean(1),2000,9000)))
print(abs(y).max(),len(y)/sr)
