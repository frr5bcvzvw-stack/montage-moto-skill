# Exemple : copier en words.py et remplir. Ne jamais mettre de vraies paroles dans ce dépôt public.
M0=1.547;R=1   # M0 : seconde de son.wav où la vidéo commence. R : mot fort, en grandes majuscules
# (fin de la ligne, [(mot ou groupe, seconde où il est chanté dans son.wav, 0 ou R), ...]) ; une seule ligne à l'écran
G=[
 (8.55,[("Premier",6.72,0),("groupe",7.08,0),("fort",7.88,R)]),
 (10.85,[("Deuxième",8.60,0),("ligne",9.24,0),("rouge",9.84,R)]),
]
# côté de chaque phrase : L gauche, R droite, C centre. Éviter le lettrage CORVUXX, le téléphone et le guidon
SIDE=['L','R']
