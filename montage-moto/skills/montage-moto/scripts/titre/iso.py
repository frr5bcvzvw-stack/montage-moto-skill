import numpy as np,wave,scipy.signal as sg
rd=lambda f:(lambda w:np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2).astype('float32')/32768)(wave.open(f))
SR=48000; fx=rd('an/fx.wav'); so=rd('an/rec.wav')
env=lambda y,lo,hi:(lambda h:np.convolve(h*h,np.ones(240)/240,'same')[::48]**.5)(sg.sosfilt(sg.butter(4,[lo,hi],'band',fs=SR,output='sos'),y.mean(1)))
# vitesse : on compare les enveloppes graves-mediums
E1=np.log(env(fx,80,900)+1e-3); E2=np.log(env(so,80,900)+1e-3); best=(0,)
for r in np.arange(1.03,1.075,.0005):
    n=int(9.2*1000); t=np.arange(n)/1000
    for o in np.arange(-.02,.14,.004): # fx 1.25+t <-> son 1.59-? 
        a=E1[(np.round((1.25+t)*1000)).astype(int)]; b=E2[np.clip(np.round((1.54+o+t*r)*1000).astype(int),0,len(E2)-1)]; c=np.corrcoef(a,b)[0,1]
        if c>best[0]: best=(c,r,1.54+o)
print('vitesse',best)
# hauteur : meme vitesse => varispeed ? comparer le spectre moyen d'une note tenue
def pk(y,a,b): s=y[int(a*SR):int(b*SR)].mean(1); S=abs(np.fft.rfft(s*np.hanning(len(s)),SR*4)); f=np.fft.rfftfreq(SR*4,1/SR); m=(f>60)&(f<700); p,_=sg.find_peaks(S[m],distance=40); p=p[np.argsort(-S[m][p])[:6]]; return np.sort(f[m][p]).round(1)
c,r,o=best; print('fx ',pk(fx,3.1,3.7)); print('son',pk(so,o+(3.1-1.25)*r,o+(3.7-1.25)*r))
for lo,hi in((3900,5200),(7000,16000)):
    e=20*np.log10(env(fx,lo,hi)+1e-5); g=e[12:]-e[:-12]; p,_=sg.find_peaks(g,height=9,distance=35)
    es=20*np.log10(env(so,lo,hi)+1e-5); print(lo,[(round((i+6)/1000,2),int(g[i]),int(e[min(i+18,len(e)-1)]),int(es[int(np.clip((o+((i+6)/1000-1.25)*r)*1000,0,len(es)-30)):][:30].max())) for i in p if 1.2<i/1000<12.05])
s=fx[int(3.80*SR):int(3.95*SR)].mean(1); S=abs(np.fft.rfft(s*np.hanning(len(s)),SR)); print('bip Hz',np.argsort(-S[3000:8000])[:5]+3000)
