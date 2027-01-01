import numpy as np,wave
w=wave.open('an/son.wav');y=np.frombuffer(w.readframes(-1),'<i2').reshape(-1,2).mean(1)/32768;SR=48000
import scipy.signal as sg
h=sg.sosfilt(sg.butter(4,3500,'high',fs=SR,output='sos'),y[:SR*11]); e=np.convolve(h*h,np.ones(240)/240,'same')**.5; d=20*np.log10(e+1e-5); g=d[960:]-d[:-960]   # montee sur 20 ms
p,_=sg.find_peaks(g,height=7,distance=int(.09*SR)); print([(round((i+480)/SR,3),round(float(g[i]),1),round(float(d[min(i+1400,len(d)-1)]))) for i in p])
