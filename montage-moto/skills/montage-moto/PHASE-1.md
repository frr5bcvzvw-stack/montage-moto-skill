# Style « Phase 1 » (validé par l'utilisateur : « Le rendu est top »)

À utiliser quand l'utilisateur dit « Phase 1 ». Ces réglages remplacent ceux de `REGLAGES.md` quand ils diffèrent ; le reste (format, lecteur iPhone, étincelles) ne change pas.

## Image
- 2K vertical 1440 x 2560, image 16:9 centrée sur noir, 120 i/s, H.264 CRF 17. Source HLG convertie en SDR (`scripts/prep.sh`).
- Environ 22 s, 5 à 6 plans coupés sur la batterie : arrêt et départ, vue sur le réservoir, virage, regard en arrière, passage sombre, route ouverte.
- Drop calé sur une vraie sortie de l'ombre (pont, tunnel) : l'image devient presque noire juste avant, puis le pilote ressort en pleine lumière sur le temps du drop.
- Zoom lent + 4,5 % par tranche de 5 s, + 6 % sur les coupes fortes après le drop, + 1,8 % sur les temps légers. Secousse seulement au drop.
- Plan « réservoir » : début en vitesse x2 sur 30 images, puis x0,89.

## Texte
- Police **Anton** (dépôt google/fonts, licence OFL), grosses lettres épaisses, majuscule au début puis minuscules. Pas de Cinzel ici.
- Crème `#FFF7D6`, mots forts en rouge sang `#AC0E16`. Un ou deux mots forts par phrase.
- Derrière le casque, de chaque côté, collé au casque ; deux lignes maximum par côté. Mot seul sur toute la largeur pour la vue sur la moto, derrière le guidon.
- Lettres qui apparaissent de gauche à droite, au moment où le mot est chanté ; léger rebond ; ombre douce ; sortie en 0,06 s.

## Couleur et lumière
- Avant le drop : noir et blanc contrasté, ciel foncé (filtre rouge), casque encore visible.
- Au drop : flash bref (0,13 s) et arrivée de la couleur d'un coup.
- Après : saturation 1,40, ciel bleu-turquoise, nuages légèrement chauds, feuillages orangés. Retenir le bleu sur le pull et le casque pour qu'ils restent gris.
- Étincelles `DropFx` derrière le pilote, halo réduit à 0,42.

## Son
- **Aucun bruit de moto.** Musique seule, niveau régulier jusqu'au drop.
- Intro étouffée qui s'ouvre avec le curseur de volume, courte montée, 70 ms de quasi-silence, impact discret au drop.
- Une seule vidéo à livrer, avec la story « Nouveau réel » (`STORY.md`).

## Vie privée
- Flouter l'écran du GPS (suivre le téléphone image par image) et toute plaque lisible.
- Dépôt public : ne jamais y mettre clips, musique, paroles, titre, pochette ni logo.

## Scripts (`scripts/phase1/`)
1. `../prep.sh`, puis `../matte2.py` pour le pilote ; `matte_moto.py` puis `matte_moto_fusion.py` pour la vue sur la moto. Un masque doit couvrir toutes les images du plan.
2. Copier `montage_exemple.py` en `montage.py` dans le dossier de travail : plans, drop, paroles minutées.
3. `edges.py` (place du casque), puis `comp.py` en images fixes ; envoyer 5 ou 6 images à l'utilisateur.
4. `son.py`, puis `comp.py` par morceaux de 227 images, 3 à la fois, et assemblage avec FFmpeg.
5. Vérifier toute la vidéo en planche : coupes, mots, trous, plaques.

Le lecteur iPhone et les étincelles viennent de `reels/` (`IphonePlayer` → `w/ui.mp4`, `DropFx` → `w/fx.mp4`). Police dans `font/anton.ttf`.
