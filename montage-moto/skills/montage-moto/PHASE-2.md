# Style « Phase 2 » : conduite en POV (version 2, réglages remplacés à la demande de l'utilisateur)

À utiliser quand l'utilisateur dit « Phase 2 ». Ces réglages remplacent ceux de `REGLAGES.md` et de `PHASE-1.md` quand ils diffèrent.

## Déroulé (environ 26 s)
- **0 à 5 s** : plan POV à l'arrêt (mains, gants). Son étouffé, pas de paroles, couleurs retenues. **Aucun effet de vitesse** : image nette et calme, seulement un zoom lent de 3 %.
- **5 s, drop** : coupe franche, la conduite démarre d'un coup, musique à fond. Pas de zoom flou à la fin de l'intro.
- **Conduite** : passages de 1 à 3 s, chacun autour d'un dépassement, coupés sur les temps. Plans éclair (0,3 s) sur le réservoir CORVUXX.
- **Tunnel**, s'il y en a un : noir, son étouffé 0,6 s, retour de la lumière sur un temps fort.
- **Fin** : grande courbe en accéléré, puis réservoir, sans texte.

## Image
- 1440 x 2560, image 16:9 de 1440 x 810 centrée sur noir, 120 i/s, H.264 CRF 17. Source HLG convertie en SDR.
- Pas de lecteur iPhone, pas de logo ajouté.
- Vitesse, **conduite seulement et modérée** : flou de mouvement calculé sur le décor (flux optique, obturateur 0,55 + 0,65 x vitesse, 70 px au plus) pendant que la moto reste nette ; flou radial bref aux coupes (0,08) et au drop (0,16) ; accélérations et ralentis progressifs calés sur les temps ; zooms, secousse et inclinaison légers. Les secousses de la caméra d'origine sont réduites.
- L'utilisateur a trouvé la première version (flou environ deux fois plus fort, et présent sur les gants) trop chargée : ne pas y revenir.

## Texte
- Anton, **tout en rouge sang `#BA0E18` avec un léger contour noir** (2 à 3 px). Pas de crème.
- Deux tailles : la phrase en petit (78 px), le mot fort en grandes majuscules (158 px) juste en dessous. Une phrase à l'écran à la fois, dans le haut de l'image.
- Posé **en perspective le long de la route**, à gauche ou à droite selon la phrase, centré pour la dernière.
- Les lettres arrivent une par une depuis l'horizon quand le mot est chanté ; la phrase sort vers la caméra en 0,13 s avec un court flou.
- **Aucun mot sur le lettrage CORVUXX** ni sur le guidon ou le téléphone : placer la phrase de l'autre côté, ou la couper au changement de plan.
- L'affichage simple (une ligne plate centrée, crème et rouge) a été jugé trop simpliste par l'utilisateur.
- Paroles calées à l'écoute : demander à l'utilisateur de les relire. Gros mots censurés par un astérisque.

## Couleur
- Avant le drop : sombre et peu saturé. Après : ombres bleu-vert, lumières chaudes, vrai rouge pour CORVUXX (pas magenta), halo léger, grain fin, vignette.

## Son
- **Aucun bruit de moto.** Musique seule : étouffée 5 s, ouverture juste avant le drop, impact discret. Environ -13 LUFS, crête -1,9 dBFS.

## Vie privée
- Flouter l'écran du GPS (intro comprise : l'image y est nette, un décalage du masque se voit), les chiffres de la vitesse et toute plaque lisible, puis vérifier sur une planche d'images de toute la vidéo.
- Dépôt public : ne jamais y mettre clips, musique, paroles, titre, photos ni logo.

## Scripts (`scripts/phase2/`)
Tout copier dans un dossier de travail avec `font/anton.ttf`, `clip/`, `son.wav`, et des dossiers `w/`, `tr/`, `o/`.
1. `bash prep.sh NOM CLIP DEBUT DUREE` pour chaque extrait.
2. Copier `edl_exemple.py` en `edl.py` (plans, vitesses, drop) et `words_exemple.py` en `words.py` (paroles minutées et côté de chaque phrase).
3. Choisir une image nette 1920 x 1080 de la conduite (`ref1.png`) et une de l'intro (`ref2.png`), puis y relever les contours de la moto et du téléphone : `POLY1`, `PH1`, `PH2` et les polygones de `bike.py`, `HEAD`, `FOOT` et `MAP` dans `phone.py`, `DG` (chiffres de vitesse) dans `comp.py`. À refaire si le cadrage de la caméra change.
4. Pour chaque plan K : `python bike.py K`, puis `python phone.py K` (plans de conduite où le GPS est visible) et `python plaques.py K` (détecteur `plm/p.onnx`, huggingface.co/morsetechlab). Pour l'intro, si le masque du téléphone glisse : `python tel_intro.py K J0`.
5. `bash look.sh planche.jpg 700,1900 2350,3000` pour des images fixes ; envoyer quelques images à l'utilisateur.
6. `python son.py`, puis `bash rendu.sh sortie.mp4` en arrière-plan (environ 15 min sans carte graphique). `comp.py` calcule le fond sans texte, `paroles.py` pose les paroles : pour changer seulement le texte, `bash rendu.sh sortie.mp4 paroles`.
7. Vérifier toute la vidéo en planche : GPS, vitesse, plaques, mots, coupes. Livrer avec la story (`STORY.md`).
