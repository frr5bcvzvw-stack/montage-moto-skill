# Exemple : copier en edl.py et remplir. T durée, b durée d'un temps (s), D drop, TUN sortie de tunnel (ou None)
# OFF : début (s) de chaque extrait w/NOM.mp4 dans le clip d'origine. Les noms g1/g2 (intro), tk1..tk3/end (réservoir) et crv ont un traitement propre dans comp.py
FPS=120;T=26.2;b=.54670;D=5.0;TUN=21.95
B=lambda n:round((D+b*n)*FPS)/FPS
OFF=dict(g1=29,g2=47,r005=5,r028=28,r047=47,r057=57,r070=70,r080=80,r110=110,r124=124,r136=136)
S=[ # name, clip, start, ((fraction, source time),...)  speed varies between points
 ('g1','g1',0,((0,29.6),(1,33.1))),
 ('g2','g2',B(-3),((0,47.75),(1,49.42))),
 ('acc','r005',D,((0,13.7),(.55,16.1),(1,17.35))),
 ('tk1','r057',B(3.5),((0,58.50),(1,58.80))),
 ('ov1','r028',B(4),((0,28.0),(.55,29.25),(1,30.05))),
 ('ov2','r047',B(8),((0,49.3),(.5,50.35),(1,51.0))),
 ('ov3','r057',B(10),((0,62.1),(.5,63.0),(1,63.65))),
 ('brg','r070',B(12),((0,70.2),(.6,71.45),(1,72.1))),
 ('tk2','r124',B(14),((0,124.55),(1,124.83))),
 ('ov4','r070',B(14.5),((0,76.15),(.6,76.75),(1,77.08))),
 ('van','r080',B(16),((0,84.0),(.45,87.15),(.80,88.15),(1,89.1))),
 ('ov5','r080',B(22),((0,90.9),(.5,91.45),(1,91.95))),
 ('ov6','r110',B(24),((0,114.5),(.5,115.15),(1,115.75))),
 ('ov7','r110',B(26),((0,118.0),(.5,118.55),(1,119.1))),
 ('tk3','r124',B(28),((0,126.10),(1,126.38))),
 ('ov8','r110',B(28.5),((0,120.55),(1,121.35))),
 ('tun','r136',B(29.5),((0,137.0),(.385,138.80),(.62,139.6),(1,141.3))),
 ('crv','r005',B(35),((0,7.0),(.7,11.6),(1,12.8))),
 ('end','r057',B(37.5),((0,67.50),(1,67.96))),
]
import numpy as np
CUT=[round(s[2]*FPS) for s in S]+[round(T*FPS)];N=CUT[-1]
from scipy.interpolate import PchipInterpolator as P
_F=[P([k[0] for k in s[3]],[k[1] for k in s[3]]) for s in S]
def shot(i): return max(k for k in range(len(S)) if CUT[k]<=i)
def src(i,k=None): # source position in frames (float) and speed (source frames per output frame)
  k=shot(i) if k is None else k;L=CUT[k+1]-CUT[k];f=lambda u:(float(_F[k](u))-OFF[S[k][1]])*120
  return f((i-CUT[k])/L),float(_F[k].derivative()((i-CUT[k]+.5)/L))*120/L
if __name__=='__main__':
  for k,s in enumerate(S):
    v=[src(i,k)[1] for i in range(CUT[k],CUT[k+1])];print(s[0],round(CUT[k]/120,2),round((CUT[k+1]-CUT[k])/120,2),'vitesse',round(min(v),2),round(max(v),2))
  print(N)
