# Style « RÉPÉTITION + COLLAGE »

Choisi par l'utilisateur parmi six essais (01/01/2027), texte en **bleu électrique `#1c3cff`, blanc et noir**, profil DARK. Réel de 32 s, 2K HDR (1440 x 2560, image 16:9 centrée), 120 i/s. Scripts : `scripts/collage/`.

- **Collage** : chaque lettre est un papier découpé (polices et fonds variés, ombre, léger tremblement 8 fois par seconde), posée sur la voix. L'apostrophe reste sur le papier de sa lettre.
- **Répétition** : rangées du mot en contour qui défilent derrière le pilote ; rangée du milieu pleine, un mot entier de chaque côté du casque ; vague de couleur sur le mot chanté.
- **Lisibilité** : aucun mot coupé par le casque (`trou` mesure la place libre). Contour noir sur ciel clair, blanc sur fond sombre. Choisir un plan de ciel dégagé : les branches rendent le mot illisible.
- **Sobriété** : un seul éclat de couleur, pas de bruitage, plans sans texte pour respirer.
- **Ancien montage en 720p comme source** : prendre les passages sans logo, recadrer sur l'image, agrandir (`sr.py`). Images intermédiaires par flux optique, sauf sur les gestes rapides (doigts dédoublés).
- **Plaques** : regarder chaque passage de voiture à la taille réelle, flou doux derrière le pilote (`AUTO`, `BOX` dans `comp.py`).

Ordre : `plans.py`, `ext.sh`, `mat.py`, `sr.py`, `comp.py img` et `planche.py` (contrôle), `comp.py` par morceaux. Il faut aussi `scripts/couleurs/` (branche claude/youthful-cerf-2wx3aw). Temps et zones sont propres à ce projet : tout mesurer de nouveau.
