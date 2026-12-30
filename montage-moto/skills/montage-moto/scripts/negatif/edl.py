# exemple : T0/T1 = debut et fin de la musique dans son fichier
T0=0.0; T1=6.0; FPS=120
# nom, debut musique, numero du clip (src/cN.mov), entree, vitesse, pilote ?
S=[('A',0.0,5,10.0,1,1),('B',3.0,1,4.0,1,0)]
F0=lambda t:round((t-T0)*FPS)
CUT=[F0(s[1]) for s in S]+[F0(T1)]
N=[CUT[i+1]-CUT[i] for i in range(len(S))]
IX={s[0]:i for i,s in enumerate(S)}
W,H=1440,810
