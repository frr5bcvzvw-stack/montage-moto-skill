import numpy as np
FPS=120; DUR=11.0; N=int(FPS*DUR)
# --- tubes : 3 arcs de l'anneau puis 3 branches (heure de depart, graine)
SEG=[(1.15,3),(1.75,8),(1.45,5),(2.35,11),(2.70,17),(3.02,23)]
STUT=[(3.62,.045,.25),(3.72,.03,.55),(3.86,.06,.35),(6.93,.03,.80)]   # micro-coupures generales
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def bursts(s,seed):
    r=np.random.default_rng(seed); t=s; out=[]
    for k in range(3+seed%2):
        on=r.uniform(.022,.06); out.append((t,t+on,r.uniform(.35,.8))); t+=on+r.uniform(.05,.15)
    return out,t
def seg(i,t):
    """intensite 0..1 du tube i a l'instant t"""
    s,sd=SEG[i]; b,on=bursts(s,sd); t=np.asarray(t,float); v=np.zeros_like(t)
    for a,e,g in b: v=np.maximum(v,g*ss((t-a)/.008)*np.where(t<e,1,np.exp(-(t-e)/.022)))
    r=np.random.default_rng(sd+99)
    up=.42+.58*ss((t-on)/max(.4,4.05-on))
    wob=1-.13*np.exp(-np.maximum(t-on,0)/.8)*(np.sin(t*61+sd)+np.sin(t*97+2*sd)>.9)
    v=np.maximum(v*(t<on+.1),ss((t-on)/.05)*up*wob)
    for a,d,g in STUT: v=v*(1-(1-g)*ss((t-a)/.008)*(1-ss((t-a-d)/.02)))
    return v*(1+.012*np.sin(t*2*np.pi*.9+sd))
def halo(t): return .10*ss((np.asarray(t,float)-.35)/1.1)
def ambient(t): return .10+.16*ss((np.asarray(t,float)-.0)/1.2)+.42*ss((np.asarray(t,float)-1.3)/3.0)
# --- frappe au clavier
TXT=list("MT-07")+[' ']+list("BY")+['\n']+["C","O","R","V","U","X1","X2"]
GAP=[0,.165,.235,.21,.15,.19,.20,.14,.27,.30,.155,.175,.14,.19,.165,.15]
KT=list(np.cumsum(GAP)+5.05)
END=KT[-1]
