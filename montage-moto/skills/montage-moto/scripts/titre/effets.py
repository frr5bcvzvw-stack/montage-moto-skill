# isole les effets sonores d'un extrait dont on possede la musique, puis les pose sur le reel
import numpy as np,wave,scipy.signal as sg,json
SR=48000
rd=lambda f:(lambda w:np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2).astype('float32')/32768)(wave.open(f))
def wr(f,y):
    with wave.open(f,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y.clip(-1,1)*32767).astype('<i2').tobytes())
fx,so=rd('an/fx.wav'),rd('an/rec.wav'); R,O=1.0505,1.568; N,HOP=512,64
def isole(a,b,hp,lp=17000,al=2.0,tail=.02):
    """extrait [a,b] moins le spectre de la musique au meme instant (vitesse R, decalage O)"""
    out=[]
    for c in (0,1):
        z=lambda y,t0,t1:sg.stft(y[int(t0*SR):int(t1*SR),c],SR,nperseg=N,noverlap=N-HOP)
        f,t,S=z(fx,a-.05,b+.05); _,ts,M=z(so,O+(a-.10-1.25)*R,O+(b+.10-1.25)*R); M=abs(M)
        ref=np.zeros_like(abs(S))
        for j,u in enumerate(t):
            k=(u+.05)*R; w=(abs(ts-k)<.022); ref[:,j]=M[:,w].max(1) if w.any() else 0
        bg=np.percentile(abs(S),15,axis=1)[:,None]                      # notes tenues : niveau de fond de l'extrait
        g=np.clip(1-al*np.maximum(ref*.9,bg*1.3)/(abs(S)+1e-7),0,1)**.8; g=sg.medfilt2d(g.astype('float64'),(5,3)); g*=np.clip((f[:,None]-hp*.7)/(hp*.3),0,1)*(f[:,None]<lp)
        _,y=sg.istft(S*g,SR,nperseg=N,noverlap=N-HOP); out.append(y[int(.05*SR):int((b-a+.05)*SR)])
    y=np.stack(out,1).astype('float32'); n=len(y); i=int(.002*SR); j=int(tail*SR); y[:i]*=np.linspace(0,1,i)[:,None]; y[-j:]*=np.linspace(1,0,j)[:,None]**2; return y/abs(y).max()
L=dict(rafale=(2.325,2.66,1500),clic1=(5.11,5.20,1500),clic2=(5.27,5.36,1500),clic3=(5.435,5.53,1500),clic4=(5.97,6.06,1500),clic5=(6.13,6.22,1500),clic6=(6.67,6.765,1500),clic7=(6.77,6.86,1500),
  souffle=(7.47,7.68,500),declic=(10.60,10.75,1500),declic2=(11.455,11.60,1500),bip=(7.245,7.36,3300,4400))
if __name__=='__main__':
    B={}
    for n,a in L.items(): B[n]=isole(*a[:3],**(dict(lp=a[3]) if len(a)>3 else {})); wr(f'fx/{n}.wav',B[n]*.8); e=np.sqrt((B[n]**2).mean()); print(n,round(len(B[n])/SR,3),'rms',round(float(e),3),'attaque ms',round(float(np.argmax(abs(B[n]).max(1)>.3)/SR*1000),1))
    m=np.concatenate([np.vstack([B[n],np.zeros((int(.12*SR),2),'float32')]) for n in L]); wr('fx/tous.wav',m*.8)
