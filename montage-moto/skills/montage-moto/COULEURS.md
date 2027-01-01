# Bibliothèque de 5 profils de couleurs cinéma

Demande de l'utilisateur (01/01/2027) : 5 profils conservés et réutilisables, choisis selon l'ambiance du son, jamais toujours le même. Scripts : `scripts/couleurs/`.

| Clé | Profil | Ambiance du son |
|---|---|---|
| `WARM` | CINEMATIC WARM : ombres rouges, lumières dorées, lumière douce | romantique, nostalgique |
| `DARK` | DARK CINEMATIC : noirs profonds, teinte bleu nuit | sombre, épique |
| `TEAL` | TEAL & ORANGE : ombres cyan, hautes lumières orangées | énergique, épique |
| `CLEAN` | CLEAN FILMIC : neutre, sans teinte, type Alexa | joyeux |
| `MOODY` | MOODY CINEMATIC : désaturé, teinte verte | triste, mélancolique |

Chaque profil tire franchement vers sa propre couleur : l'utilisateur a demandé de ne pas hésiter (vert sur l'un, rouge sur l'autre). Le pilote reste protégé.

## Méthode
1. `python ambiance.py son.wav` : mesures du son et profils classés. La mesure seule distingue mal deux ambiances proches : lire aussi les paroles et donner l'ambiance avec `--ambiance`. Ajouter `--dernier CLE` pour ne pas reprendre le profil du réel précédent.
2. `analyse([images])` une fois **par plan**, jamais par image (sinon la couleur palpite). L'exposition, la saturation et la dominante s'adaptent au plan.
3. `applique(image, 'CLE', analyse, sujet=detourage, grain=numero)` : toujours depuis l'image d'origine, en flottant sur le signal HLG.
4. Un choix de l'utilisateur (« mets le DARK ») passe avant la sélection automatique.

## Règles
- Le pilote garde ses couleurs (pull gris, peau) : donner son détourage dans `sujet`.
- Les textes et fonds unis ne passent pas dans l'étalonnage ; textes toujours rouge sang, noir et blanc.
- Sortie demandée : 2K (2560 x 1440), 120 i/s, HDR 10 bits HLG.
- Essais en images fixes : `python essais.py dossier image1.png ...`.
