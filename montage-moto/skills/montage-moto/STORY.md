# Story « Nouveau réel » (modèle validé par l'utilisateur)

À chaque réel demandé, livrer aussi cette story, sans attendre qu'on la demande : une vraie image d'un passage du réel, avec « NOUVEAU RÉEL ».

## Modèle
- PNG vertical 2160 x 3840. Photo sur les 90 % du bas, ciel fondu au noir en haut.
- « NOUVEAU » : police Anton, rouge `#B80E16`, 2000 px de large, haut des lettres à y=530, **derrière le casque** qui le recouvre un peu.
- « RÉEL » : Anton, blanc, 1380 px de large, à y=2430, devant le pilote.
- Rien d'important sous y=3160 ni au-dessus de y=500 (interface Instagram ; place pour le sticker Lien).
- Couleurs du réel, un peu plus douces ; pull et casque gardés gris, bas assombri.

## Choix de l'image
- Un passage du réel où le casque est bien visible avec du ciel au-dessus ; de préférence le logo du casque lisible, un regard de côté, une belle lumière.
- **Image nettement différente des stories précédentes** (autre cadrage, pose, lieu ou lumière) : l'utilisateur a refusé une photo qui ressemblait à celle d'un autre projet.
- « NOUVEAU » doit se lire : le casque ne recouvre que le bas des lettres. Sinon descendre la photo.
- Regarder une dizaine d'images en planche avant de choisir. Flouter GPS et plaques lisibles.

## Avec une photo envoyée par l'utilisateur
- Quand il n'y a pas de pilote mais la moto, le guidon ou un objet : **ne jamais mélanger le texte avec la moto**. L'utilisateur a refusé une version où « NOUVEAU » passait derrière le guidon.
- « NOUVEAU » entier sur fond noir au-dessus de la photo (y=420), « RÉEL » plus petit (520 px) sur une zone vide de la photo. Rien sur l'objet, le guidon ni CORVUXX.
- `python scripts/phase2/story_photo.py photo.jpg sortie.png [y_photo] [x_reel] [y_reel]`

## Fabrication
`python scripts/phase1/story.py clip.mp4 TEMPS X sortie.png` depuis le dossier de travail (TEMPS en secondes dans le clip 4K, X = bord gauche du cadre de 1350 px dans l'image de 3840).
Le script prend l'image la plus nette autour de TEMPS, fusionne ses voisines, agrandit avec Real-ESRGAN x4plus (environ 8 min sans carte graphique, donc en arrière-plan), puis pose le texte.
Il faut `font/anton.ttf`, `m/birefnet_lite.onnx` et `m/x4d.onnx` (huggingface.co/imgdesignart/realesrgan-x4-onnx, dimensions d'entrée rendues libres avec `onnx`).
Vérifier ensuite : lecture de « NOUVEAU », contour du casque, logo non déformé.

Le PNG ne va jamais dans ce dépôt, qui est public.
