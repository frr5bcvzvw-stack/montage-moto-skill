import soundfile as sf,numpy as np
from scipy.signal import butter,sosfilt,find_peaks
x,sr=sf.read('ref/acc.wav',dtype='float32',always_2d=True); x=x.mean(1)
y=sosfilt(butter(4,(35,120),'band',fs=sr,output='sos'),x)**2; h=sr//100
e=np.log(1e-5+y[:len(y)//h*h].reshape(-1,h).mean(1)); o=np.maximum(e[3:]-e[:-3],0)
p,q=find_peaks(o,height=2.2,distance=12); print([f'{(i+2)/100:.2f}:{z:.1f}' for i,z in zip(p,q['peak_heights']) if 300<i<2600])
