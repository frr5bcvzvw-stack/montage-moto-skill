# Phase 1 : musique seule, SANS bruit de moto. python son.py musique.wav (44,1 kHz) -> au/music.wav
import sys,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,sosfiltfilt,resample_poly,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from montage import M0,CUT,DROP,FPS
sr=48000; T=CUT[-1]/FPS; D=DROP/FPS; N=int(T*sr); t=np.arange(N)/sr; rng=np.random.default_rng(7)
bp=lambda x,l,h:sosfiltfilt(butter(2,(l,h),'band',fs=sr,output='sos'),x)
sm=lambda x,ms:uniform_filter1d(x,int(ms*sr/1000)+1)
mu,s0=sf.read(sys.argv[1],always_2d=True); assert s0==44100
mu=resample_poly(mu[int(M0*s0):],160,147,axis=0)[:N]; mu=np.pad(mu,((0,N-len(mu)),(0,0)))
f=np.ones(N); q=int(.04*sr); f[:q]=np.linspace(0,1,q); f[-3*q:]=np.linspace(1,0,3*q)**1.5; mu=mu*f[:,None]*.84
# niveau de la musique (dB) : APRES=6 si le morceau perd ses basses apres le drop, sinon 0 a 3
APRES=6; mg=10**(sm(np.interp(t,[0,D-.9,D-.1,D-.02,D+.03,D+.5,T],[0,0,-1,-1,APRES*.65,APRES,APRES]),50)/20)
u=np.clip(t-D,0,None); on=t>=D; noise=rng.standard_normal(N)
ir=rng.standard_normal((int(1.6*sr),2))*np.exp(-np.arange(int(1.6*sr))/(.40*sr))[:,None]
sub=np.tanh(2.4*np.sin(2*np.pi*(44*u+75*.045*(1-np.exp(-u/.045))))*np.exp(-u/.5))*(1-np.exp(-u/.002))
crack=(bp(noise,700,5000)*np.exp(-u/.055)*1.1+bp(noise,120,900)*np.exp(-u/.16)*.9)*(1-np.exp(-u/.001))
tail=np.stack([fftconvolve(on*bp(noise,150,2500)*np.exp(-u/.05),ir[:,i])[:N] for i in (0,1)],1); tail/=abs(tail).max()
rise=bp(noise,500,6000)*np.clip((t-(D-.75))/.70,0,1)**3*(t<D-.05)
im=.6*((on*(.52*sub+.95*crack)+.10*rise)[:,None]+.18*tail)      # impact discret
gap=1-.88*np.clip(1-abs(t-(D-.035))/.035,0,1)**.5; duck=1-.35*on*np.exp(-u/.10)
x=mu*mg[:,None]*(gap*duck)[:,None]+im
# intro : son etouffe qui s'ouvre avec le curseur de volume (0,55 a 1,15 s)
p=np.clip((t-.55)/.6,0,1); e=np.where(p<.5,4*p**3,1-(2-2*p)**3/2)[:,None]
low=sosfilt(butter(4,700,fs=sr,output='sos'),x,axis=0); low=.85*low.mean(1,keepdims=True)+.15*low
x=(low*(1-e)+x*e)*10**(-9*(1-e)/20)
n=int(.006*sr); g=np.minimum(1,.89/np.maximum(maximum_filter1d(abs(x).max(1),2*n+1),1e-9)); x*=uniform_filter1d(g,n)[:,None]
sf.write('au/music.wav',x,sr,subtype='PCM_24'); print('duree',N/sr,'crete',abs(x).max())
