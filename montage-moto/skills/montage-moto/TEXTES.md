# Texte : un nouveau visuel à chaque projet

Règle de l'utilisateur, valable pour tous les styles : **à chaque nouveau projet, changer les effets d'affichage des paroles, les animations et les polices**, pour ne jamais avoir toujours le même visuel.

## Ce qui ne change pas
- Couleurs : **rouge sang `#B00A18`, noir et blanc uniquement**. Pas de crème ni d'autre couleur.
- Mots calés sur la voix, lisibles sur téléphone, gros mots avec un astérisque.
- Rien de « cheap » : effets propres, une idée par mot, pas trois à la fois.
- Texte jamais sur le lettrage CORVUXX, le guidon ou la moto.

## Ce qui change à chaque projet
1. **Deux polices** : une de base et une pour les mots forts, prises dans une autre famille que les précédentes (dépôt google/fonts, licence OFL). Vérifier les accents français.
2. **L'apparition des mots simples** : elle fait le style de toute la vidéo, elle doit être différente de la dernière fois.
3. **Les animations des mots forts** : choisies d'après le sens du mot, en écrivant de nouveaux effets plutôt qu'en reprenant toute la liste.
4. **La mise en page** : côtés du casque, une seule grande ligne, vertical, mots empilés, perspective, taille qui varie.

Avant le rendu complet, envoyer quelques images à l'utilisateur. Après la livraison, ajouter une ligne au tableau.

## Déjà utilisé, à ne pas refaire tel quel
| Projet | Polices | Affichage | Animations |
|---|---|---|---|
| Phase 1, vidéo 1 | Anton | deux lignes de chaque côté du casque | lettres de gauche à droite, léger rebond |
| Phase 2, version 2 | Anton, contour noir | petite ligne + mot fort dessous, en perspective sur la route | voir `scripts/phase2/paroles.py` |
| Phase 1, vidéo 2 | Anton + Pirata One (gothique) | petite ligne + mot fort dessous, à côté du casque | une par mot fort : doux, etire, resserre, tombe, tape, monte, joint, choc, tampon, coeur, vitesse, flou, glitch, tremble, arrache, neon, pique, vague, pop, tourne, essaie, echo, fend, infecte, barre |
| Phase 1, vidéo 3 (bleu mélancolique, sans couleur au drop) | Archivo Black étendue + Protest Revolution (pinceau sec) | mots simples blancs à côté du casque ; mot fort au pinceau, penché de 4,5°, parfois seul et immense dans le ciel ou sur la route | mots simples : bandes horizontales qui s'emboîtent ; mots forts tracés au pinceau puis un effet : hesite, ecarte, grain, coule, contour, dechire, tunnel, vole, melange, vide, plume, envol, brise, poussiere |
| Essai 4K HDR de nuit (10 s) | Playfair Display italique très grasse | tout en rouge sang, à gauche et à droite du casque ; dernier mot immense sur toute la largeur | les lettres ondulent comme une onde sonore puis se posent ; halo rouge qui bat avec la batterie |

## Pistes
- Polices de base : condensée fine, extra large, machine à écrire, pochoir, serif élégant, arrondie épaisse.
- Polices fortes : pinceau, manuscrite nerveuse, graffiti, serif très contrasté, affiche ancienne, contour seul.
- Affichage : lettres en contour qui se remplissent, mot coupé par le casque, mot peint sur la route, mot dans le ciel qui suit la caméra, mot géant qui traverse l'image, lignes répétées, mots empilés qui se poussent.
- Animations : encre qui coule, trait de pinceau, découpe en bandes, déchirure de papier, flou de profondeur, ombre qui tourne, lettres mélangées qui se rangent, rotation en relief.

Les effets se codent dans `letter()` et `render()` de `scripts/phase1/comp.py`.
