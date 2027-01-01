import soundfile as sf,numpy as np,scipy.signal as ss
x,s=sf.read('son/brut4.wav'); c=int(12.74*s)   # coupe dans le silence juste avant le drop
def shelf(z,f,g,S=.8):
    A=10**(g/40); w=2*np.pi*f/s; a=np.sin(w)/2*np.sqrt((A+1/A)*(1/S-1)+2); k=np.cos(w); r=2*np.sqrt(A)*a
    b=[A*((A+1)-(A-1)*k+r),2*A*((A-1)-(A+1)*k),A*((A+1)-(A-1)*k-r)]; d=[(A+1)+(A-1)*k+r,-2*((A-1)+(A+1)*k),(A+1)+(A-1)*k-r]
    return ss.lfilter(np.array(b)/d[0],np.array(d)/d[0],z,axis=0)
f,p=ss.welch(x[c:].mean(1),s,nperseg=16384); i=(f>25)&(f<300); o=np.argsort(p[i])[::-1][:6]; print('basses dominantes Hz',f[i][o].round(0))
a,b=x[:c],x[c:]
a=shelf(a,130,2.5)
lo=ss.sosfiltfilt(ss.butter(2,130,'low',fs=s,output='sos'),b,axis=0)
h=np.tanh(lo*5)/2.2; h=ss.sosfiltfilt(ss.butter(2,[120,600],'band',fs=s,output='sos'),h,axis=0)
b=ss.sosfiltfilt(ss.butter(2,24,'high',fs=s,output='sos'),shelf(b,105,6.5),axis=0)+.55*h
k=int(.002*s); b[:k]*=np.linspace(0,1,k)[:,None]
y=np.vstack([a,b]); print('pic avant limiteur',abs(y).max()); sf.write('son/brut4_b.wav',y.astype('float32'),s,subtype='FLOAT')
