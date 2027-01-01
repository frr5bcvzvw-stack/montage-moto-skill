# Intro titre lettre par lettre, calée sur le tempo

Réel de 30 s, 2K HDR (1440 x 2560, image 16:9 centrée), 120 i/s. Scripts : `scripts/titre/`.

- **Intro** : une lettre du titre par coup de guitare, fond bordeaux, lettre noire, une animation différente à chaque lettre (claque, fenêtre sur la vidéo, coupe en deux, barres-écrans, retournement), puis le titre entier derrière le pilote détouré.
- **Polices en rafale** : chaque lettre change de police 24 fois par seconde sur le coup, puis à la double-croche. Seule la police change, pas la couleur : pas de stroboscope.
- **Transitions sur les notes** : lames verticales, panneau central, silhouette du pilote, tranches, grille de lettres.
- **Paroles** : Dela Gothic One, noir et rouge sang, derrière le pilote, dans l'image.
- **Son** (`son.py`) : attaques mesurées, une mesure rejouée pour tenir la durée, fondu à la place du couplet.
- **Étalonnage cinéma** (`plan()` dans `comp.py`) : courbe douce, ombres bleu pétrole, hautes lumières dorées, saturation retenue, grain fin à 24 i/s ; images filmées seulement, le signal reste en HLG.

Ordre : `plans.py` (choix des extraits), `ext.sh`, `matte.py`, `son.py`, `planche.sh` (aperçus), `rendu.sh`. Les temps sont propres à ce projet : à mesurer de nouveau pour chaque musique.
