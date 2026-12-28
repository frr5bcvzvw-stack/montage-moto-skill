# Style « Phase 1 » (validé par l'utilisateur : « Le rendu est top »)

À utiliser quand l'utilisateur dit « Phase 1 ». Mis à jour après la deuxième vidéo. Ces réglages remplacent ceux de `REGLAGES.md` quand ils diffèrent ; le reste (format, lecteur iPhone, étincelles) ne change pas.

## Questions avant chaque projet
La durée et les détails varient d'un réel à l'autre. Avant de commencer, poser les questions en un seul message court, et seulement sur ce que l'utilisateur n'a pas déjà donné :
- **Durée** : tout l'extrait de musique, ou un nombre de secondes ?
- **Musique** : l'extrait, la pochette, le titre et l'artiste pour l'interface iPhone.
- **Passages voulus** : quels clips, quels moments forts, quel plan au début ?
- **Envies pour le texte** : un style de police ou d'animation en tête, ou proposition libre ?

## Image
- 2K vertical 1440 x 2560, image 16:9 centrée sur noir, 120 i/s, H.264 CRF 17. Source HLG convertie en SDR (`scripts/prep.sh`).
- **Durée variable, à demander** (la première vidéo faisait environ 22 s, la deuxième tout l'extrait, 45 s). Un plan toutes les 2 à 3 s, coupé sur la batterie : d'abord debout devant la moto, puis les moments forts (tête qui tourne, CORVUXX visible, vue sur le réservoir, virage, route ouverte).
- Si les clips le permettent, drop calé sur une vraie sortie de l'ombre (pont, tunnel) : l'image devient presque noire juste avant, puis le pilote ressort en pleine lumière sur le temps du drop.
- Zoom lent + 4,5 % par tranche de 5 s, + 6 % sur les coupes fortes après le drop, + 1,8 % sur les temps légers. Secousse seulement au drop.
- Plan « réservoir » : début en vitesse x2 sur 30 images, puis x0,89.

## Texte
- **Nouvelles polices, nouvelles animations et nouvel affichage à chaque projet** : lire `TEXTES.md` avant de commencer, et y ajouter le style après la livraison.
- Toujours les mêmes couleurs : **blanc, rouge sang `#B00A18` et noir**. Blanc pour les mots simples, rouge sang ou noir pour les mots forts, dans une autre police.
- Grosses lettres épaisses, derrière le casque, sur les côtés ; deux lignes maximum par côté. Sur la vue moto, texte sur la route, jamais sur le réservoir ni CORVUXX.
- Chaque mot arrive au moment où il est chanté ; petites animations variées sur les mots forts ; ombre douce ; sortie en 0,06 s.
- Pendant l'interface iPhone : lecteur à droite, texte en grand à gauche.

## Couleur et lumière
- Avant le drop : noir et blanc contrasté, ciel foncé (filtre rouge), casque encore visible.
- Au drop : flash bref (0,13 s) et arrivée de la couleur d'un coup.
- Après : saturation 1,40, ciel bleu-turquoise, nuages légèrement chauds, feuillages orangés. Retenir le bleu sur le pull et le casque pour qu'ils restent gris.
- Étincelles `DropFx` derrière le pilote, halo réduit à 0,42.

## Son
- **Aucun bruit de moto et aucun effet sonore ajouté**, ni impact ni montée au drop : musique seule.
- Au début, le volume monte doucement en **2 secondes**, en même temps que le curseur de l'interface (`IphonePlayer` : `duration: 2.0, ease: 'sine.inOut'`, à partir de 0,2 s).
- Écouter et mesurer les 3 premières secondes de l'extrait : un enregistrement d'écran peut contenir un **faux départ** (la musique démarre, se coupe, repart). Le retirer avec `DEB`, sinon le son semble commencer deux fois.
- Vérifier à la fin que le drop de l'image et celui de la musique tombent ensemble.
- Une seule vidéo à livrer, avec la story « Nouveau réel » (`STORY.md`).

## Vie privée
- **Toujours flouter plaques, compteur et GPS** : suivre l'écran image par image, et regarder les plans serrés à la main (`plaques.py` rate parfois les camions et les voitures proches).
- Dépôt public : ne jamais y mettre clips, musique, paroles, titre, pochette ni logo.

## Scripts (`scripts/phase1/`)
1. `../prep.sh`, puis `../matte2.py` pour le pilote ; `matte_moto.py` puis `matte_moto_fusion.py` pour la vue sur la moto. Un masque doit couvrir toutes les images du plan.
2. Copier `montage_exemple.py` en `montage.py` dans le dossier de travail : plans, drop, polices, paroles minutées.
3. `plaques.py A B C` pour chaque plan (modèle de détection de plaques dans `plm/p.onnx`) : `comp.py` attend ces fichiers. Retirer les fausses détections, ajouter les plaques manquées.
4. `edges.py` (place du casque), puis `comp.py` en images fixes ; envoyer 5 ou 6 images à l'utilisateur.
5. `son.py`, puis `comp.py` par morceaux de 231 images, 3 à la fois, et assemblage avec FFmpeg.
6. Vérifier toute la vidéo en planche : coupes, mots, trous, plaques.

Le lecteur iPhone et les étincelles viennent de `reels/` (`IphonePlayer` → `w/ui.mp4`, `DropFx` → `w/fx.mp4`). Polices dans `font/`.
