# Affiches photo (style motorsport / éditorial)

Affiches en calques autour de photos existantes : la photo n'est pas retouchée, le sujet détouré est reposé par-dessus les titres.

1. Dossier de travail : photos dans `w/p1.jpg` … `w/p4.jpg` (1717 x 2576), logo blanc sur noir dans `w/logo_src.png`, dossiers `L/` et `out/` vides.
2. Polices dans `L/` : `it.woff2` (Inter Tight variable) et `ar.woff2` (Archivo variable, axes largeur et graisse), paquets npm `@fontsource-variable/inter-tight` et `@fontsource-variable/archivo`.
3. `pip install "rembg[cpu]" psd-tools opencv-python-headless scipy playwright`. Le modèle `birefnet-general` doit avoir été téléchargé par rembg.
4. `python3 seg.py 1` (une photo à la fois, sinon la mémoire sature), puis `python3 logo.py`.
5. `python3 build.py 1 2 psd` : PNG et PSD dans `out/`. Sans `psd`, PNG seuls.

Les textes, positions et couleurs sont dans `posters.py`.

Formats publication Instagram (4:5, 1080 x 1350), après `build.py` et avec un dossier `ig/` vide :
- `python3 insta.py 1 2 3 4` : affiches 1 à 4 recomposées en 4:5 (et non coupées).
- `python3 bande.py BIKER psd` : affiche papier blanc, photo en bande, lettres géantes en papier, code-barres Code 39 lisible.
