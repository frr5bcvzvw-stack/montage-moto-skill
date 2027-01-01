# bande son 30 s : intro -> (une mesure rejouee) -> fondu -> dernier "I'm a loser, babe"
import numpy as np,subprocess,wave
SR=48000; y=np.frombuffer(subprocess.run("ffmpeg -v error -i an/rec.wav -f f32le -ac 2 -ar 48000 -".split(),capture_output=True).stdout,'float32').reshape(-1,2).copy()
def att(t,w=.06):   # attaque exacte autour de t
    a=int((t-w)*SR);b=int((t+w)*SR); d=np.abs(np.diff(y[a:b].mean(1),prepend=0)); e=np.convolve(d,np.ones(96)/96,'same'); g=e[192:]-e[:-192]; return (a+96+int(np.argmax(g)))/SR
h1,h2=att(19.69),att(22.59); k0,k1=att(68.95),att(24.03)
print("attaques",h1,h2,"ecart",h2-h1,"k",k0,k1)
T0=1.35; N=30*SR; o=np.zeros((N,2),'float32')
def put(r0,r1,t0,fi,fo):
    a=y[int(r0*SR):int(r1*SR)].copy(); n=len(a); e=np.ones(n); i=int(fi*SR); j=int(fo*SR)
    if i:e[:i]=np.sin(np.linspace(0,np.pi/2,i)); 
    if j:e[-j:]*=np.cos(np.linspace(0,np.pi/2,j))
    s=int(round(t0*SR)); n=min(n,N-s); o[s:s+n]+=(a*e[:,None])[:n]
x=.006; D=h2-h1
put(T0,h2-.004+x,0,.02,x)
put(h1-.004,24.50,h2-.004-T0,x,.42)                       # fondu a la place de "so much for closure"
KB=24.75-T0+D                                          # ou tombe le "LO" de loser
put(68.42,73.35,KB-(k0-68.42),.10,0)
o[-int(1.0*SR):]*=(np.cos(np.linspace(0,np.pi/2,int(1.0*SR)))**1.5)[:,None]
o*=.89/np.abs(o).max(); w=wave.open('an/son.wav','wb'); w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes());w.close()
print("LO a",KB,"jonction",h2-T0,"fin B rec",68.42+30-(KB-(k0-68.42)))
