---
name: "montage-moto"
description: "À utiliser pour monter des vidéos moto ou auto pour Instagram : paroles synchronisées mot par mot, polices et animations nouvelles à chaque projet, texte derrière le pilote, coupes rythmées, étalonnage réaliste. Contient les styles « Phase 1 » et « Phase 2 » (conduite en POV)."
---

# Montage moto pour Instagram

Répondre en français, simplement. L'utilisateur travaille depuis un iPhone.

## Réglages validés
**À chaque demande de réel, avant de monter : demander la durée, et montrer les 5 profils de couleurs enregistrés** (planche faite avec `scripts/couleurs/essais.py` sur les nouveaux clips), en indiquant celui que l'ambiance du son conseille.
Montage dynamique mais pas trop chargé, agréable à regarder : effets sur les temps forts seulement, peu de flashs, texte lisible tout de suite.

Si l'utilisateur demande « Phase 1 », lire aussi `PHASE-1.md` : ce style est prioritaire (grosses paroles derrière le casque en blanc, rouge sang et noir, image en noir et blanc puis couleur au drop, musique seule).
Si l'utilisateur demande « Phase 2 » ou un montage de conduite en POV, lire `PHASE-2.md` : intro à l'arrêt avec son étouffé, drop, effets de vitesse modérés sur la conduite seulement, paroles rouge sang en perspective, couleurs cinéma.

Pour les couleurs de chaque réel, lire `COULEURS.md` : 5 profils cinéma choisis selon l'ambiance du son, ou nommés par l'utilisateur (WARM, DARK, TEAL, CLEAN, MOODY).

Si l'utilisateur demande un titre lettre par lettre calé sur le tempo, lire `TITRE-RYTHME.md`.
**À chaque nouveau projet, changer les polices, les animations et l'affichage du texte ; garder les couleurs rouge sang, noir et blanc.** Lire `TEXTES.md`, qui liste ce qui a déjà été fait ; cette règle passe avant les polices et couleurs de texte indiquées ailleurs.
Lire `REGLAGES.md` avant chaque montage et partir de ces réglages, sauf demande contraire. Scripts réutilisables dans `scripts/`.
Avec chaque réel livré, fournir aussi automatiquement une story « Nouveau réel » faite à partir d'un passage de ce réel : lire `STORY.md`.

## À demander avant de commencer
Seulement ce qui manque : les clips, le style (Phase 1, Phase 2, A, B ou C ; A par défaut), l'extrait audio ou les paroles avec leur minutage, la durée (elle varie d'un réel à l'autre : toujours la demander si elle n'est pas donnée). Tout demander en un seul message. Pour la Phase 1, voir la liste de questions dans `PHASE-1.md`.

## Format commun
- Export 2K vertical 1440 x 2560, 120 i/s si la source le permet, MP4 H.264. Images filmées à l'horizontale en 16:9, centrées sur fond noir.
- Un mot ou groupe de mots à la fois, calé sur la voix.

## Structure
- Commencer par le lecteur iPhone (2,4 s) avec la pochette, le titre et l'artiste du son envoyé ; les demander s'ils manquent. Voir `REGLAGES.md`. Pas de logo au début.
- Coupes sur le rythme, plus rapides au drop.
- Zooms, secousses et baisses de lumière uniquement sur les temps forts.
- La fin boucle sur le début.

## Étalonnage
- Jouer avec la couleur et la lumière (par exemple noir et blanc, puis couleur au drop), en restant réaliste et agréable à regarder.
- Étalonner le sujet et le fond ensemble, avec la même exposition.
- Ne jamais transformer des images de jour en nuit, ni assombrir seulement le ciel ou le fond.
- Pour les plans de nuit ou au crépuscule : ambiance sombre et contrastée, sans écraser le pilote.

## Texte
- Polices, animations et affichage nouveaux à chaque projet (`TEXTES.md`). Cinzel était la police des styles A, B et C.
- Effets (particules, lueur) discrets et derrière le pilote : ils ne doivent jamais faire « cheap ».
- Vérifier que les mots restent lisibles sur téléphone ; prendre une graisse plus épaisse si besoin.
- Pas de police qui imite le logo CORVUXX.
- Censurer les gros mots avec un astérisque sur une lettre.

## Son
- Intro : son étouffé qui s'ouvre avec le curseur de volume.
- Son de moto en fond. Avant le drop, il monte pendant que la musique baisse légèrement, puis impact marqué.

## Logo CORVUXX
- Seulement si l'utilisateur le demande.
- Utiliser l'image fournie par l'utilisateur, jamais une imitation avec une police. La redemander si elle manque.
- L'afficher brièvement sur un temps fort, ou en petit dans la bande noire sous l'image.

## Style A : texte derrière le pilote (par défaut)
- Trois ou quatre longs plans, pilote au centre, coupés sur la batterie. Le dynamisme vient des mots et des effets sur les temps forts.
- Cinzel, noir avec un halo clair (blanc sur demande), dans le tiers supérieur de l'image, qui passe derrière le casque.
- Détourer le pilote image par image, puis empiler : fond, texte, pilote.
- Vérifier le détourage du casque sur plusieurs images.

## Style B : montage rythmé
- Un plan toutes les 1 à 1,5 s, plus court au drop, baisses de lumière rapides entre certains plans.
- Cinzel Bold, centré, blanc ou en inversion des couleurs de l'image (fusion « différence »).
- Les mots d'une même phrase s'accumulent sur une ou deux lignes.
- Alterner plans larges, détails (feux, roues) et vue aérienne, selon les clips fournis.

## Style C : POV minimaliste
- Caméra face au pilote, flou de vitesse.
- Petit texte en Cinzel Regular, crème (environ #f7f5da), au centre.

## Outils
- Remotion pour le texte et l'export, avec ses skills officiels : `npx create-video@latest --skills` (nouveau projet) ou `npx remotion skills add` (projet existant).
- FFmpeg pour découper, recadrer et étalonner.
- Style A : un outil de détourage de personne (par exemple rembg), à installer si le réseau l'autorise.
- Si une installation échoue, le dire et proposer le style B ou C.

## Méthode
1. Regarder des images de chaque clip et choisir les meilleurs moments.
2. Proposer un plan seconde par seconde.
3. Rendre un aperçu court, vérifier le texte, le détourage, l'exposition du sujet et du fond, et la boucle, puis exporter.

## Règles
- Utiliser les clips de l'utilisateur, pas ceux d'autres créateurs.
- Pour la musique, conseiller de l'ajouter dans Instagram.
- Viser un montage dynamique et viral, sans promettre qu'il le deviendra.
