# Phase 1 : tout ce qui change d'une video a l'autre. Exemple inventé, à remplacer. Ne pas publier les vraies paroles.
M0=1.0                       # moment de l'enregistrement audio où commence la vidéo (s)
FPS=120; R=1                 # R : mot fort, en rouge
SH='ABC'                     # un plan = w/A.mp4 (1920x1080 SDR) + w/mA.mkv (détourage)
CUT=[0,480,960,1500]         # première image de chaque plan, puis la fin
DROP=960                     # image du drop : la couleur arrive ici
Z0=dict(A=1.04,B=1.03,C=1.03)      # zoom de départ de chaque plan
EXPO=dict(A=.80,B=.74,C=.93)       # exposition : .66 à .86 en noir et blanc, .93 à .96 en couleur
SRC={}                       # vitesse variable, ex. {'B':lambda n:int(n*2 if n<30 else 60+(n-30)*.89)}
LIGHT=[4.1,5.2,6.3]          # temps légers (s dans l'enregistrement)
# L : à gauche du casque ; Rr : à droite ; (texte, début dans l'enregistrement, rouge) ; end : fin de la phrase
# B=1 : mot seul en haut à gauche ; B=2 : mot sur toute la largeur (vue sur la moto)
G=[
 dict(L=[("On",3.6,0),("roule",3.9,0)],Rr=[("Fort",4.3,R)],end=4.95),
 dict(B=2,L=[("Partout",5.2,R)],Rr=[],end=8.9),
 dict(L=[("Plein",9.05,0)],Rr=[("Soleil",9.5,R),("ici",9.9,0)],end=99),
]
def shot(i): return max(k for k in range(len(SH)) if CUT[k]<=i)
