# Style « grosses paroles transparentes en négatif »

Demande de l'utilisateur : lettres en gros, en négatif transparent, comme son exemple, « peut-être pas tout l'écran mais assez gros quand même ».

## Texte
- Montserrat très gras, majuscules, sans contour ni ombre, **un seul mot à la fois**, coupe nette sur la voix, aucune animation.
- Environ deux tiers de la largeur (980 px sur 1440), devant le pilote et la moto. Jamais sur le lettrage CORVUXX.
- Remplissage : négatif de l'image, pixel par pixel. Le gris moyen est poussé vers le clair ou le sombre (`SEUIL` par plan) pour rester lisible. Pas de flou local : il fait un halo autour du casque.
- Une première version en serif étirée sur toute la largeur, avec des mots rouges, a été remplacée à sa demande.

## Image et extraits
- 2K : 1440 x 2560, image 1440 x 810 au centre, 120 i/s, HEVC 10 bits HLG. Pas d'interface iPhone.
- Clips HLG 4K 120 i/s : lus directement. Anciens montages SDR 30 i/s : passés à 120 i/s (RIFE puis flux optique) et convertis en HLG, ce n'est pas du vrai HDR : le dire.
- Logo et pseudo des réseaux retirés des extraits (`logo.py` puis inpaint). Le résultat est propre sur la route et le ciel, visible sur un camion ou du texte : choisir un autre passage.
- GPS, vitesse et plaques floutés (`suivi.py`) : guidon suivi par ses détails, téléphone suivi à part car il vibre.

## Étapes
Dossier de travail avec `src/`, `w/`, `pl/`, `o/`, `font/mont.ttf`, `m/rife.onnx` (huggingface yuvraj108c/rife-onnx), `m/pl.onnx` (morsetechlab).
1. `edl.py` (plans) et `mots.py` (paroles minutées à l'écoute).
2. `python prep.py K` par plan, puis `python suivi.py K` après avoir relevé les contours dans `Q`.
3. `python comp.py K TEMPS` pour une image fixe, `python comp.py K` pour le plan complet, puis assembler avec la musique.
Les réglages par plan (`POS`, `SEUIL`, `Q`, `ym`, lettres dans `prep.py`) sont ceux du premier réel : à refaire.

Ne jamais mettre clips, musique ni paroles dans ce dépôt public.
