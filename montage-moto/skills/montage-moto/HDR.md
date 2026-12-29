# 4K HDR (règle de l'utilisateur : « maintenant on fait tout en 4k hdr »)

S'applique à tous les réels, Phase 1 et Phase 2. Cette règle passe avant les formats 2K SDR indiqués ailleurs.

## Format
- 2160 x 3840, image 16:9 (2160 x 1216) centrée sur noir, HEVC 10 bits, HLG, BT.2020, balise `hvc1`, AAC 320k.
- Vérifier d'abord que les clips sont en HLG 10 bits (`color_transfer=arib-std-b67`). Sinon, le dire : un vrai HDR n'est pas possible.
- Ne jamais passer par le SDR : lire en `rgb48le`, calculer en flottant sur le signal HLG, écrire en `yuv420p10le`. `prep_sdr.sh` ne sert qu'au détourage.
- 60 i/s suffit quand tout est au ralenti x0,5 (source en 120 i/s) ; sinon garder 120.
- CRF 17 adoucit un peu les détails très sombres : prendre 13 ou 14 pour une version complète.
- Ciel gris de jour : son signal est vers 0,9, il brûle vite. Le retenir vers 0,75 à 0,85 et garder la matière des nuages. Texte à une luminosité normale, pas éblouissante.
- Temps mesuré : environ 9 min pour 10,5 s sur 4 cœurs, trois plans en parallèle.
- Les aperçus se font avec `apercu.sh` (conversion en couleurs normales) ; faire valider quelques secondes en HDR sur l'iPhone avant la vidéo complète.

## Effet nuit, seulement sur demande
**Ne jamais l'appliquer par défaut** (« l'effet nuit c'est sur demande ») : sans demande de l'utilisateur, garder la lumière normale des clips. Rendu validé : « Le rendu paraît bien ».

Script d'exemple : `scripts/hdr/comp.py` (détourage : `scripts/hdr/matte.py`).
- Décor : ciel gris transformé en ciel bleu sombre, arbres en silhouette, nuages encore visibles, léger rouge sur la route.
- Pilote un peu éclairé, mais **jamais « collé » sur le fond** (demande de l'utilisateur) : même teinte bleue que le décor, blancs du blouson retenus (environ 0,54 à 0,90 de la lumière), pas de liseré blanc, bord du détourage doux, lumière du ciel qui déborde sur les contours, décor proche un peu éclairé aussi.
- Lueur de lampadaire qui passe sur le pilote à chaque coup de batterie.
- Paroles rouge sang derrière le casque, avec un halo rouge discret dans le ciel.

## Style « petits mots blancs + mot géant rouge » (essai du 29/12/2026, pas encore validé)
Script : `scripts/hdr/style_blanc_rouge.py PLAN sortie(.png|.mp4) nuit|jour [image]`.
- Mot fort en Roboto Serif 900 étiré en hauteur, rouge sang, derrière le pilote ; bords tremblants redessinés 8 fois par seconde. Petits mots en Abril Fatface, blancs (noirs si le ciel est clair).
- Arrivée : flou de côté vers net en 0,1 s. Coupe : décor en négatif quelques images, pilote normal, deux fois au plus.
- Image presque en noir et blanc, seuls les rouges restent. Pas de zoom, de vignette ni de flou de bord.
