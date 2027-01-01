# Style « VISEUR ET NÉON »

Réel de 26 s (01/01/2027), moto seule, sans paroles, 2K HDR 120 i/s. Scripts : `scripts/viseur_neon/` (chemins à adapter).

- **Son** : `mix.py` puis `basses.py`. Le mot de fin ralentit comme une batterie vide, puis le drop du second morceau.
- **Intro dans un viseur** : REC, niveau sonore réel, batterie qui descend. L'image s'éteint avec la même courbe que le son ; les phares se rallument avant le drop.
- **Photos** : mise au point, obturateur, éclair, tirage à bord blanc. Vrais bruits d'appareil (Mixkit), `bruits.py`.
- **Néon** : `neon()` dans `plans.py` pilote à la fois la lumière du logo rouge et le grésillement.
- **Couleurs** : `couleur.py`, une mesure par plan, gris commun entre vidéos, rouge sang, ciel densifié, lampes au-dessus du blanc.
- **Sources compressées** : `logo.py` efface un logo incrusté en ne masquant que ses traits (LaMa), `sr.py` agrandit (Real-ESRGAN).
- Ni logo Instagram ni @ dans cette vidéo (demande de l'utilisateur).
- Attention : dans un script d'attente, `pgrep -f` peut se trouver lui-même et bloquer la suite.
