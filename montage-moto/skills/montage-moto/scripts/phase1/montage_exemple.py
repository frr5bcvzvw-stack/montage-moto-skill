# Phase 1 : tout ce qui change d'une video a l'autre. Exemple inventé, à remplacer. Ne pas publier les vraies paroles.
M0=0.0                       # moment de l'enregistrement audio où commence la vidéo (s)
DEB=0                        # images retirées au début si l'enregistrement a un faux départ (rendre à partir de cette image)
FPS=120; W_,R,K=0,1,2        # les seules couleurs : blanc, rouge sang, noir
# NOUVELLES polices à chaque projet (voir TEXTES.md) : 'base' pour les mots simples, 'fort' pour les mots forts
POLICES={'base':'font/base.ttf','fort':'font/fort.ttf'}
PLAN=[('A',0),('B',4),('C',8)]     # un plan = w/A.mp4 (1920x1080 SDR) + w/mA.mkv (détourage) + tr/pl_A.json (plaques) ; début en s
FIN=12.5                     # durée de la vidéo, à demander à chaque projet
SH=[p[0] for p in PLAN]; CUT=[round(p[1]*FPS) for p in PLAN]+[round(FIN*FPS)]
DROP=round(8*FPS)            # image du drop : la couleur arrive ici
Z0={s:1.03 for s in SH}      # zoom de départ de chaque plan
EXPO={s:(.95 if CUT[k]>=DROP else .74) for k,s in enumerate(SH)}   # exposition : .74 à .92 en noir et blanc, .95 à 1.18 en couleur
SRC={}                       # vitesse variable, ex. {'B':lambda n:int(n*2 if n<30 else 60+(n-30)*.89)}
MOTO=()                      # plans de la vue sur la moto : dominante bleue retirée
PLAQUE_SURE=()               # plans où une plaque vérifiée à la main touche le pilote : la flouter quand même
LIGHT=[4.1,5.2,6.3]          # temps légers (s dans l'enregistrement)
def w(t,s,fx='base'): return (t,s,W_,'base',fx)     # mot simple blanc
def b(t,s,fx): return (t,s,R,'fort',fx)              # mot fort rouge sang
def n(t,s,fx): return (t,s,K,'fort',fx)              # mot fort noir, sur ciel clair seulement
# L : à gauche du casque ; Rr : à droite ; (texte, début, couleur, police, animation) ; end : fin de la phrase
# box=(x0,x1,y,hauteur) : place imposée dans l'image 1440x810 (vue sur la moto)
G=[
 dict(L=[w("On roule",3.6)],Rr=[b("Fort",4.3,'choc')],end=4.95),
 dict(L=[b("Partout",5.2,'etire')],Rr=[],end=7.9,box=(120,1320,60,240)),
 dict(L=[w("Plein",8.1,'monte')],Rr=[n("Soleil",8.6,'vague')],end=99),
]
def shot(i): return max(k for k in range(len(SH)) if CUT[k]<=i)
