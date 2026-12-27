# Réglages validés (base V5 : intro lecteur iPhone, texte noir animé, lueur au drop)

Point de départ des prochains montages. Les temps sont à recaler sur chaque musique et chaque clip.

## Image
- Export 1440 x 2560, 120 i/s (si la source est en 120), H.264 CRF 17. Image 16:9 de 1440 x 810 centrée sur noir.
- Source HLG vers SDR : tonemap hable, npl 203 (`prep.sh`).
- 21 s plus 2,4 s d'intro, 4 plans de 5 à 5,5 s. Lieux et cadrages différents ; un plan serré à 1,30x. Coupes sur la grosse caisse.
- Zoom lent de 1,03 à 1,08 par plan ; +5,5 % sur les temps forts, +2,2 % sur les autres. Secousse et baisse de lumière (-22 %) seulement sur 2 ou 3 temps forts.

## Texte
- Cinzel noir, gras 700 pour les mots forts, 600 pour les autres. Mots à gauche et à droite du casque, glissés de 16 px derrière.
- Halo clair doux autour des lettres, pour rester lisible sur les arbres et les plans sombres. Variante blanche : ombre douce de 55 % (`comp8.py` sans `TEXTE=noir`).
- Entrée : le mot sort de derrière le casque en 0,24 s (0,18 s pour les petits), freinage rapide et petit rebond. Ensuite, légère dérive vers l'extérieur. Sortie : retour derrière le casque en 0,10 s.
- Une phrase disparaît avant que la suivante n'arrive.
- Gros mots : une lettre remplacée par un astérisque.

## Couleur et lumière (même réglage sur toute l'image)
- Avant le drop : noir et blanc contrasté.
- Au drop : flash (+75 %, retombe en 0,13 s) et arrivée de la couleur.
- Après : saturation 1,75, ciel légèrement chaud, ombres bleu-vert. Lumière +9 % sur la grosse caisse.

## Intro : lecteur iPhone (à faire pour chaque son envoyé)
- 2,4 s avant la première parole, derrière le pilote, du côté le plus libre (gauche de préférence : les boutons d'Instagram sont à droite).
- Centre de contrôle en verre flouté ; le volume monte de 0,55 à 1,15 s ; à 1,21 s la tuile musique s'ouvre en grand (0,46 s, léger rebond) ; tout s'efface à 2,16 s.
- Son « renfermé » avant la montée : coupe-haut à 700 Hz (24 dB/octave), presque mono, 9 dB plus bas. Il s'ouvre et remonte avec le curseur, sur la même courbe (`intro_audio.py`). Musique et moto ensemble.
- L'interface reste en couleur sur l'image en noir et blanc. Teinte du verre prise dans la pochette. Temps affiché = vrai passage de la chanson.
- Demander : pochette, titre, artiste, durée. Mettre la pochette dans `reels/public/pochette.png` et les infos dans `son.json` (jamais dans le dépôt public).
- Rendu : `reels/src/IphonePlayer.jsx` vers `w/ui.mp4` (commande dans `reels/CLAUDE.md`). Images d'avant le montage : `w/s0.mp4` et `w/ms0.mkv`. Son : `intro_audio.py`.

## Effet au drop (discret, jamais « cheap »)
- Lueur chaude et rayons doux autour du casque, disparus en 2,2 s, avec un léger débord de lumière sur les bords du pilote.
- Fines étincelles dorées, seulement derrière le pilote, disparues en 1,5 s environ. Rien devant le casque ; pas de grosses particules orange.
- Rendu 3D : `reels/src/DropFx.jsx` (Three.js + GSAP dans Remotion, calé sur l'image en cours), à placer dans `w/fx.mp4`. Commande dans `reels/CLAUDE.md`.

## Son
- Moto en fond : environ 10 dB sous la musique, médiums remontés pour le téléphone.
- Moteur recréé (MT-07 2021, bicylindre calé à 270°), mélangé au son du clip filtré entre 110 et 2600 Hz. Préférer un vrai enregistrement de la moto s'il existe.
- Montée avant le drop, sur 1,5 s : moto +6 dB, musique -5 dB.
- Souffle montant de 0,7 s, puis presque-silence de 70 ms juste avant le drop.
- Impact : basse qui descend à 44 Hz (saturée, retombe en 0,42 s), attaque de bruit 700 à 5000 Hz, résonance courte, reste du mixage baissé de 35 % pendant 0,1 s.
- La moto revient en fond environ 2 s après le drop.
- Livrer deux fichiers : musique + moto, et moto seule pour Instagram.

## Scripts (`scripts/`)
Écrits pour ce montage : temps, plans et chemins (`s/`, `w/`, `au/`, `m/`, `clip/`, `ref/`) sont à adapter.
1. `prep.sh` : extrait un plan. 2. `matte2.py` : détoure le pilote (RobustVideoMatting resnet50, version GitHub).
3. `asr.py` : isole la voix et donne le temps des mots (sherpa-onnx, spleeter et parakeet). 4. `beats.py` : grosse caisse.
5. `edges2.py` : position du casque. 6. `comp8.py` : texte, couleur, lumière, effet du drop (`TEXTE=noir`). 7. `moto4.py` : son. 8. `final8.sh` et `chk2.py` : rendu et contrôle.
Paroles : voir `lyrics2.exemple.json` (texte, temps, 1 = mot fort). Ne jamais publier clips, musique ou paroles dans un dépôt public.
