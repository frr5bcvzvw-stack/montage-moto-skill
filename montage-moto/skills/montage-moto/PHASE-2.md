# Style « Phase 2 » : conduite en POV (enregistré à la demande de l'utilisateur)

À utiliser quand l'utilisateur dit « Phase 2 ». Ces réglages remplacent ceux de `REGLAGES.md` et de `PHASE-1.md` quand ils diffèrent.

## Déroulé (environ 26 s)
- **0 à 5 s** : plan POV à l'arrêt (mains, gants). Son étouffé, pas de paroles, couleurs retenues.
- **5 s, drop** : l'image fonce vers le guidon, puis la conduite démarre, musique à fond.
- **Conduite** : passages de 1 à 3 s, chacun autour d'un dépassement, coupés sur les temps. Plans éclair (0,3 s) sur le réservoir CORVUXX.
- **Tunnel**, s'il y en a un : noir, son étouffé 0,6 s, retour de la lumière sur un temps fort.
- **Fin** : grande courbe en accéléré, puis réservoir.

## Image
- 1440 x 2560, image 16:9 de 1440 x 810 centrée sur noir, 120 i/s, H.264 CRF 17. Source HLG convertie en SDR.
- Pas de lecteur iPhone, pas de logo ajouté.
- Vitesse : flou de mouvement calculé sur le décor (flux optique) pendant que la moto reste nette ; flou radial aux coupes et au drop ; accélérations et ralentis progressifs calés sur les temps ; petits zooms, légère secousse et légère inclinaison. Les secousses de la caméra d'origine sont réduites.
- Rester mesuré : un flou trop fort, un flash trop blanc ou un écran de téléphone trop clair ont dû être corrigés.

## Texte
- Anton **86 px**, plus petit que Phase 1. Une seule ligne, centrée, dans le haut de l'image (vers y=300 sur 810).
- Crème `#FFF7D6`, mot fort en rouge `#D41A26`. Apparition de gauche à droite au moment où le mot est chanté.
- Paroles calées à l'écoute : demander à l'utilisateur de les relire. Gros mots censurés par un astérisque.

## Couleur
- Avant le drop : sombre et peu saturé. Après : ombres bleu-vert, lumières chaudes, vrai rouge pour CORVUXX (pas magenta), halo léger, grain fin, vignette.

## Son
- **Aucun bruit de moto.** Musique seule : étouffée 5 s, ouverture juste avant le drop, impact discret. Environ -13 LUFS, crête -1,9 dBFS.

## Vie privée
- Flouter l'écran du GPS, les chiffres de la vitesse et toute plaque lisible, puis vérifier sur une planche d'images de toute la vidéo.
- Dépôt public : ne jamais y mettre clips, musique, paroles, titre, photos ni logo.

## Scripts (`scripts/phase2/`)
Tout copier dans un dossier de travail avec `font/anton.ttf`, `clip/`, `son.wav`, et des dossiers `w/`, `tr/`, `o/`.
1. `bash prep.sh NOM CLIP DEBUT DUREE` pour chaque extrait.
2. Copier `edl_exemple.py` en `edl.py` (plans, vitesses, drop) et `words_exemple.py` en `words.py` (paroles minutées).
3. Choisir une image nette 1920 x 1080 de la conduite (`ref1.png`) et une de l'intro (`ref2.png`), puis y relever les contours de la moto et du téléphone : `POLY1`, `PH1`, `PH2` et les polygones de `bike.py`, `HEAD`, `FOOT` et `MAP` dans `phone.py`, `DG` (chiffres de vitesse) dans `comp.py`. À refaire si le cadrage de la caméra change.
4. Pour chaque plan K : `python bike.py K`, puis `python phone.py K` (plans de conduite où le GPS est visible) et `python plaques.py K` (détecteur `plm/p.onnx`, huggingface.co/morsetechlab).
5. `python comp.py 0 0 o/%05d.png 700,1900` pour des images fixes, `bash look.sh planche.jpg 700,1900` pour une planche ; envoyer quelques images à l'utilisateur.
6. `python son.py`, puis `bash rendu.sh sortie.mp4` en arrière-plan (environ 25 min sans carte graphique).
7. Vérifier toute la vidéo en planche : GPS, vitesse, plaques, mots, coupes. Livrer avec la story (`STORY.md`).
