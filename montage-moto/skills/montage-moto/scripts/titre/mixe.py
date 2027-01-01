# pose les effets isoles (effets.py) sur la musique, chaque attaque calee sur l'animation
import numpy as np,wave,sys,scipy.ndimage as nd
SR=48000
rd=lambda f:(lambda w:np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2).astype('float32')/32768)(wave.open(f))
y=rd('an/son.wav').copy(); base=y.copy(); C=[f'clic{i}' for i in range(1,8)]; B={}
for n in C+['rafale','declic','declic2','bip']:
    s=rd(f'fx/{n}.wav'); s=s/abs(s).max(); B[n]=s[max(int(np.argmax(abs(s).max(1)>.12))-48,0):]     # 1 ms avant l'attaque
P=[]; k=0
def pose(t,n,g): P.append((t,n,g))
def clics(T,g):
    global k
    for t in T: pose(t,C[k%7],g); k+=1
clics([.243,1.357,1.552,1.721,1.915],.42)                                   # L O S E R
pose(2.72,'rafale',.24); pose(3.139,'declic',.38); pose(3.72,'bip',.13)
clics([4.247,4.440,4.627,5.214,5.368],.36); pose(6.081,'declic',.38)
clics([6.813,7.148,7.355,7.522,7.708],.36); pose(8.969,'declic',.36); pose(9.74,'bip',.13)
pose(10.03,'declic',.36); pose(14.72,'rafale',.24); pose(18.34,'declic',.30)
clics([18.69,19.07,19.27,19.45],.36); pose(20.88,'declic',.32); pose(22.71,'declic',.28)
clics([24.52,24.88,25.08,25.26,25.44,25.63],.36); pose(26.32,'declic2',.30)
for t,n,g in P: s=B[n]*g; i=max(int(t*SR)-48,0); m=min(len(s),len(y)-i); y[i:i+m]+=s[:m]
p=nd.maximum_filter1d(abs(y).max(1),241); y*=nd.uniform_filter1d(np.minimum(1,.90/np.maximum(p,1e-6)),121)[:,None]   # limiteur doux
with wave.open('an/son_fx.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y.clip(-1,1)*32767).astype('<i2').tobytes())
print(len(P),'effets | crete',round(float(abs(y).max()),3),'| niveau musique',round(20*np.log10(np.sqrt((base**2).mean())),1),'-> mixe',round(20*np.log10(np.sqrt((y**2).mean())),1),'dB')
