import numpy as np, soundfile as sf, scipy.signal as ss
sr=48000; rng=np.random.default_rng(3)
T,_=sf.read('son/s1.wav'); P,_=sf.read('son/s2.wav')
n=lambda t:int(round(t*sr)); dB=lambda d:10**(d/20)
B=60/130; E=B/2; S=B/4
# attaque exacte du drop : premier front de basse
lo=np.abs(ss.sosfiltfilt(ss.butter(4,150,'low',fs=sr,output='sos'),P.mean(1)))
seg=np.abs(P[n(2.96):n(3.06)]).max(1); d0=2.96+np.argmax(seg>.60*seg.max())/sr
D=10.95+1.15-.08+.735; L=32*B
print('drop source',round(d0,4),'drop mix',round(D,3),'fin',round(D+L,3))
out=np.zeros((n(D+L+1.6),2))
def add(x,t,g=0.):
    i=n(t); x=x[:len(out)-i]; out[i:i+len(x)]+=x*dB(g)
def fade(x,a,b):
    x=x.copy(); a,b=n(a),n(b)
    if a: x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]
    if b: x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]
    return x
def lire(src,pos):  # lecture a vitesse variable (platine)
    p=np.clip(pos*sr,0,len(src)-1); i=np.arange(len(src)); return np.stack([np.interp(p,i,src[:,c]) for c in(0,1)],1)
def bande(x,a,b): return ss.sosfilt(ss.butter(2,[a,b],'band',fs=sr,output='sos'),x,axis=0)
# 1. T'choupi intact jusqu'au debut de "bien"
X=10.95; DS=1.15
add(T[:n(X)]*np.minimum(1,np.arange(n(X))/n(.005))[:,None],0,2)
# 2. "bien" : plus de batterie (vitesse 1 -> 0, sons aigus qui disparaissent, courant qui vacille)
m=n(DS); u=np.linspace(0,1,m,endpoint=False); v=(1-u)**1.9
pos=X+(np.cumsum(v)-v[0])/sr; print('source lue jusqu a',round(pos[-1],3))
y=lire(T,pos); sourd=ss.sosfilt(ss.butter(2,900,'low',fs=sr,output='sos'),y,axis=0)
w=np.clip((u-.35)/.45,0,1)[:,None]; y=y*(1-w)+sourd*1.4*w
vac=1-.75*np.clip((u-.50)/.2,0,1)*(ss.sosfiltfilt(ss.butter(2,60,'low',fs=sr,output='sos'),(np.sin(2*np.pi*(7*u*DS+5*(u*DS)**2))>.35).astype(float)))
g=dB(-9*np.clip((u-.3)/.6,0,1))*vac*np.clip((1-u)/.12,0,1)**.8*(1+.5*u)
y=ss.sosfilt(ss.butter(3,70,'high',fs=sr,output='sos'),y,axis=0); c=dB(13*np.clip((u-.22)/.5,0,1))[:,None]; q=np.clip((u-.3)/.4,0,1)[:,None]; y=y*c; y=y*(1-q)+np.tanh(y*3.5)/2.6*q   # remontee + grain de petite enceinte, audible au telephone
add(y*g[:,None],X,2)
# 3. court silence puis le courant revient : la voix du morceau repart en accelerant
pre=.735; tp=D-pre; m=n(pre-.03); k=n(.24); v=np.ones(m); v[:k]=.25+.75*np.linspace(0,1,k)**1.2
pos=d0-.03-(np.cumsum(v[::-1])[::-1])/sr
x=lire(P,pos); th=ss.sosfilt(ss.butter(2,900,'high',fs=sr,output='sos'),x,axis=0); r=np.linspace(0,1,m)[:,None]**1.2
add(fade(th*(1-r)*1.4+x*r,.02,.008),tp,1)
# 4. montee de souffle, seulement apres l'extinction
m=n(pre-.035); z=np.zeros((m,2)); N=rng.normal(0,1,(m,2)); H=1024; win=np.hanning(2*H)[:,None]
for i in range(0,m-2*H,H):
    f=400*(22**((i+H)/m)); z[i:i+2*H]+=ss.sosfiltfilt(ss.butter(2,[f*.75,min(f*1.5,20000)],'band',fs=sr,output='sos'),N[i:i+2*H],axis=0)*win
z*=((np.arange(m)/m)**2)[:,None]; z/=np.abs(z).max(); add(fade(z,0,.006),tp,-14)
# 6. drop + cymbale d'impact
dr=fade(P[n(d0)-48:n(d0)-48+n(L)+48],.001,.004); add(dr,D-.001,0)
t=np.arange(n(1.5))/sr; cr=ss.sosfilt(ss.butter(2,3000,'high',fs=sr,output='sos'),rng.normal(0,1,(len(t),2)),axis=0)*np.exp(-t/.33)[:,None]
add(fade(cr/np.abs(cr).max(),.001,.3),D,-15)
# 7. fin nette : dernier coup sur le temps, puis echo
q=P[n(d0+L):n(d0+L)+n(.20)]; print('dernier coup',20*np.log10(np.sqrt((q**2).mean())))
q=fade(P[n(d0+L)-48:n(d0+L)+n(.21)],.001,.05)
for k,g in enumerate((0,-10,-17,-24)): add(bande(q,300,6000) if k else q,D+L+k*.3462*1.0-.001,g)
out=fade(out,0,.25); sf.write('son/brut4.wav',out.astype('float32'),sr,subtype='FLOAT')
