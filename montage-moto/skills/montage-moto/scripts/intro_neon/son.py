import numpy as np,scipy.signal as sg,scipy.io.wavfile as wf
from timing import *
SR=48000; n=int(DUR*SR); t=np.arange(n)/SR; r=np.random.default_rng(7)
K="/tmp/claude-0/s/019140934988/scratchpad/sfx/bk/usr/share/buckle/wav/"
out=np.zeros((n,2)); wet=np.zeros(n)
def add(x,at,g,pan=0,rv=.0):
    i=int(at*SR); x=x[:max(0,n-i)]; a=(pan+1)*np.pi/4
    out[i:i+len(x),0]+=x*g*np.cos(a)*1.414; out[i:i+len(x),1]+=x*g*np.sin(a)*1.414; wet[i:i+len(x)]+=x*g*rv
bp=lambda x,a,b,o=2:sg.sosfilt(sg.butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a:sg.sosfilt(sg.butter(2,a,'low',fs=SR,output='sos'),x)
W8=np.array([.16,.18,.16,.17,.17,.16]); S=sum(W8[i]*seg(i,t) for i in range(6))
pre=ss((t-.25)/1.0)*.16; env=lp(np.maximum(S,pre),120)
# bourdonnement de transformateur (100 Hz et harmoniques) + gresillement module a 100 Hz
ph=2*np.pi*50*t+.05*np.sin(2*np.pi*.7*t)
hum=sum(a*np.sin(k*ph+p) for k,a,p in((1,.25,0),(2,1,.3),(4,.55,1.1),(6,.34,2),(8,.2,.5),(12,.13,1.7),(18,.06,.2),(24,.04,.9)))
buzz=bp(r.normal(size=n),2200,7500)*np.abs(np.sin(ph))**7*1.5
settle=1-.48*ss((t-4.2)/1.2)
L=env*settle
for c,d in((0,0),(1,.4)):
    out[:,c]+=.060*hum*L*(1+.05*np.sin(2*np.pi*.33*t+d))+.085*buzz*L*(1-.35*ss((t-4)/1))
def crack(d,hi=9000):
    m=int(d*SR); e=np.exp(-np.arange(m)/SR/(d/5)); x=bp(r.normal(size=m),900,hi)*e
    for _ in range(r.integers(2,6)):
        q=r.integers(0,max(1,m-90)); x[q:q+60]+=r.normal(size=60)*np.exp(-np.arange(60)/9)*r.uniform(.5,1.6)
    return x
def tink(f,d=.32):   # le verre du tube qui s'amorce
    q=np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*q)*np.exp(-q*c) for k,a,c in((1,1,26),(2.71,.6,38),(5.2,.35,60)))
PAN=[.4,0,-.4,0,.3,-.3]
for i,(s0,sd) in enumerate(SEG):
    b,on=bursts(s0,sd)
    for a,e,g in b:
        add(crack(.07),a,.30*g,PAN[i],.25); add(tink(r.uniform(1900,2700),.12),a,.035*g,PAN[i],.4); add(crack(.03),e,.09*g,PAN[i],.1)
    add(crack(.16),on,.32,PAN[i],.35); add(tink(1500+170*i),on,.055,PAN[i],.6)
    q=np.arange(int(.22*SR))/SR; add(np.sin(2*np.pi*(62*q+10*np.exp(-q*30)))*np.exp(-q*17),on,.22,0,.15)
for a,d,g in STUT:
    k=(1-g); add(crack(.06),a,.26*k,r.uniform(-.4,.4),.2); add(crack(.08),a+d,.34*k,r.uniform(-.4,.4),.3)
for a in r.uniform(1.2,4.3,26): add(crack(r.uniform(.008,.03)),a,r.uniform(.03,.11),r.uniform(-.7,.7),.2)
for a in r.uniform(4.6,10.4,7): add(crack(.012),a,r.uniform(.012,.03),r.uniform(-.6,.6),.3)
# montee puis stabilisation
q=np.clip((t-2.9)/1.15,0,1); out+=(bp(r.normal(size=n),250,1400)*q**3*(t<4.05)*.05)[:,None]
def boom(f,d): q=np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*q+1.3*(1-np.exp(-q*14))))*np.exp(-q*3.6/d*1.4)*np.minimum(q/.004,1)
add(boom(46,1.6),4.05,.34,0,.15)
# clavier mecanique : vrais enregistrements (bucklespring), appui + relachement
CODE=["32","14","0c","0b","08","39","30","15","1c","2e","18","13","2f","16","2d","2d"]
ok=[]
for j,(c,a) in enumerate(zip(CODE,KT)):
    for suf,dt,g in(("1",0,1.),("0",.085+.03*r.random(),.55)):
        sr,x=wf.read(K+f"{c}-{suf}.wav"); x=x.astype(float); x=x/np.abs(x).max()
        x=sg.resample_poly(x,160,147); pk=np.argmax(np.abs(x)>.25)
        x=x[max(0,pk-90):]
        big=1.15 if c in("39","1c") else 1
        add(x*np.minimum(np.arange(len(x))/40,1),a+dt,g*big*r.uniform(.44,.52),-.25+.5*j/15,.10)
        if suf=="1":
            z=np.arange(int(.07*SR))/SR; add(np.sin(2*np.pi*118*z)*np.exp(-z*60),a,.20,0,.05)
add(boom(41,2.4),END,.42,0,.25)
# reverbe courte et sombre
m=int(1.6*SR); q=np.arange(m)/SR
for c in(0,1):
    ir=lp(r.normal(size=m),3800)*np.exp(-q*4.2)*np.minimum(q/.012,1); ir/=np.sqrt((ir**2).sum()); out[:,c]+=.55*sg.fftconvolve(wet,ir)[:n]
out*=(ss(t/.3)*(1-ss((t-10.45)/.55)))[:,None]
out=np.tanh(out*1.5)/1.5; out/=np.abs(out).max()/.89
wf.write("son.wav",SR,(out*32767).astype(np.int16))
