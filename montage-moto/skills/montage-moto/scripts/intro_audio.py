# music and bike for the 2.4 s intro, joined to the approved mixes without touching them
import numpy as np,soundfile as sf
class NoWrite: pass
import soundfile; keep=soundfile.write; soundfile.write=lambda *a,**k:None
exec(compile(open('s/moto4.py').read(),'moto4','exec'),globals()); soundfile.write=keep
n=int(2.4*sr); q=int(.04*sr); raw,s0=sf.read('ref/a44.wav',always_2d=True)
long=resample_poly(raw[int(1.6*s0):int(4.2*s0)],160,147,axis=0)
g=.84*s0g; inv=(1-f)[:,None]
def tail(b): z=np.zeros((n+N,2)); z[n:]=b; return z
e=int(.02*sr); fi=np.ones(n); fi[:e]=np.linspace(0,1,e)
seg=slice(int(.12*sr),int(.12*sr)+n+q); B0=B1[seg]; S0=(m*.20*bike[:,None]*.8)[seg]
fade=np.ones(n+q); fade[:e]=np.linspace(0,1,e); fade[n:]=1-f[:q]
A,_=sf.read('au/mix4.wav',always_2d=True); C,_=sf.read('au/solo4.wav',always_2d=True)
mx=tail(A); mx[:n]+=long[:n]*g*fi[:,None]; mx[n:n+q]+=long[n:n+q]*g*inv[:q]; so=tail(C)
mx[:n+q]+=B0*fade[:,None]*.9; so[:n+q]+=S0*fade[:,None]
# sound starts low and shut in, then opens with the volume slider of IphonePlayer.jsx (0.55 s, 0.6 s long, power2.inOut)
RISE,LEN=.55,.6
p=np.clip((np.arange(n+N)/sr-RISE)/LEN,0,1); ez=np.where(p<.5,4*p**3,1-(2-2*p)**3/2); vol=10**(-9*(1-ez)/20)[:,None]
def shut(z):                                    # 24 dB/oct low-pass opening from 700 Hz, near mono while closed
    k=int((RISE+LEN+.06)*sr); d=z[:k]; mid=d.mean(1,keepdims=True); x=mid+(d-mid)*(.15+.85*ez[:k,None])
    fc=700*(17000/700)**ez[:k]; o=x.copy()
    for R in (.54,.92):                         # damping of the two stages (Butterworth-like, slight resonance)
        s1=np.zeros(2); s2=np.zeros(2); G_=np.tan(np.pi*fc/sr); y=np.empty_like(o)
        for i in range(k):
            g_=G_[i]; h=(o[i]-(2*R+g_)*s1-s2)/(1+2*R*g_+g_*g_); bnd=g_*h+s1; s1=g_*h+bnd; lo_=g_*bnd+s2; s2=g_*bnd+lo_; y[i]=lo_
        o=y
    c=np.clip((np.arange(k)/sr-RISE-LEN)/.05,0,1)[:,None]; r_=z.copy(); r_[:k]=o*(1-c)+d*c; return r_
mx=shut(mx)*vol; so=shut(so)*vol
print('raccord: corr musique',np.corrcoef(long[n+q:n+q+2000,0],mus[q:q+2000,0])[0,1].round(4),'pics',abs(mx).max().round(3),abs(so).max().round(3))
for nm,z in (('mix',mx),('solo',so)): print(nm,[float(round(db(z[int(a*sr):int((a+.1)*sr)]),1)) for a in (.1,.4,.7,.85,1.0,1.2,1.8,2.4)],'saut max au raccord',abs(np.diff(z[n-200:n+q+200],axis=0)).max().round(3),'ailleurs',abs(np.diff(z[:n],axis=0)).max().round(3)); 
print('suite identique',abs(mx[n+q:]-A[q:]).max(),abs(so[n+q:]-C[q:]).max())
sf.write('au/mix5.wav',mx,sr,subtype='PCM_24'); sf.write('au/solo5.wav',so,sr,subtype='PCM_24')

for nm,z in (('mix',mx),('solo',so)):
    h=lambda a,b,l,u:round(float(db(bp(z[:,0],l,u)[int(a*sr):int(b*sr)])),1)
    print(nm,'aigus 3-10k / mediums 300-1k: ferme',h(.15,.5,3000,10000),h(.15,.5,300,1000),'ouvert',h(1.3,2,3000,10000),h(1.3,2,300,1000))
