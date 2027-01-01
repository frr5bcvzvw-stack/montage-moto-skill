# Intro titre lettre par lettre, calée sur le tempo

Réel de 30 s, 2K HDR (1440 x 2560, image 16:9 centrée), 120 i/s. Scripts : `scripts/titre/`.

- **Intro** : les lettres tombent sur les **tout premiers grattements** de guitare, une par attaque (mesurées avec `gratte.py`), et restent à l'écran pour former le titre ; fond bordeaux, lettres noires, une entrée différente par lettre. À chaque phrase de guitare suivante, le titre revient autrement : lettres-fenêtres sur la route, puis titre derrière le pilote. L'utilisateur a refusé une première version où chaque lettre, seule en plein écran, attendait un coup plus lointain.
- **Polices en rafale** : chaque lettre change de police 24 fois par seconde sur le coup, puis à la double-croche. Seule la police change, pas la couleur : pas de stroboscope.
- **Transitions sur les notes** : lames verticales, panneau central, silhouette du pilote, tranches, grille de lettres.
- **Paroles** : Dela Gothic One, noir et rouge sang, derrière le pilote, dans l'image.
- **Son** (`son.py`) : attaques mesurées, une mesure rejouée pour tenir la durée, fondu à la place du couplet.
- **Étalonnage cinéma** (`plan()` dans `comp.py`) : courbe douce, ombres bleu pétrole, hautes lumières dorées, saturation retenue, grain fin à 24 i/s ; images filmées seulement, le signal reste en HLG.

Ordre : `plans.py` (choix des extraits), `ext.sh`, `matte.py`, `son.py`, `planche.sh` (aperçus), `rendu.sh`. Les temps sont propres à ce projet : à mesurer de nouveau pour chaque musique.

## Effets sonores pris dans un extrait modèle
- `effets.py` : si on possède la même musique, retrouver sa vitesse et son décalage dans l'extrait (corrélation des enveloppes graves, `iso.py`), puis soustraire son spectre ; ce qui reste est l'effet ajouté. Vérifier que chaque son n'existe pas déjà dans la chanson.
- `mixe.py` : un effet par animation, attaque calée à la milliseconde, varié d'un clic à l'autre, sous le niveau de la musique, limiteur doux à la fin. Bip dans les silences, rafale de déclics quand les polices défilent, déclic sur les coupes.
- Retour de l'utilisateur : « dynamique mais pas trop chargé ». Police en rafale 0,2 s sur le coup puis lettre posée ; environ 35 effets sonores pour 30 s au maximum.
