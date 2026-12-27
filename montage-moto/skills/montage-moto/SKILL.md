---
name: "montage-moto"
description: "À utiliser pour monter des vidéos moto ou auto pour Instagram : paroles synchronisées mot par mot en Cinzel, texte derrière le pilote, coupes rythmées, étalonnage réaliste."
---

# Montage moto pour Instagram

Répondre en français, simplement. L'utilisateur travaille depuis un iPhone.

## À demander avant de commencer
Seulement ce qui manque : les clips, le style (A, B ou C ; conseiller B), l'extrait audio ou les paroles avec leur minutage, la durée (10 s par défaut, entre 7 et 15 s).

## Format commun
- Export 1080 x 1920, MP4 H.264. Images filmées à l'horizontale en 16:9, centrées sur fond noir.
- Un mot ou groupe de mots à la fois, calé sur la voix.

## Structure
- Le plan le plus fort dès la première seconde. Pas d'intro ni de logo au début.
- Coupes sur le rythme, plus rapides au drop.
- Zooms, secousses et baisses de lumière uniquement sur les temps forts.
- La fin boucle sur le début.

## Étalonnage
- Rendu réaliste et agréable à regarder.
- Étalonner le sujet et le fond ensemble, avec la même exposition.
- Ne jamais transformer des images de jour en nuit, ni assombrir seulement le ciel ou le fond.
- Pour les plans de nuit ou au crépuscule : ambiance sombre et contrastée, sans écraser le pilote.

## Texte
- Police Cinzel (majuscules à empattements) pour les paroles et tout texte incrusté, dans les trois styles.
- Vérifier que les mots restent lisibles sur téléphone ; passer en Cinzel Bold si besoin.
- Pas de lettrage gothique/metal, ni de police inspirée du logo CORVUXX.

## Logo CORVUXX
- Seulement si l'utilisateur le demande.
- Utiliser l'image fournie par l'utilisateur, jamais une imitation avec une police. La redemander si elle manque.
- L'afficher brièvement sur un temps fort, ou en petit dans la bande noire sous l'image.

## Style A : texte derrière le pilote
- Un long plan stable, pilote au centre. Le dynamisme vient des mots et des effets sur les temps forts.
- Cinzel, blanc, dans le tiers supérieur de l'image, qui passe derrière le casque.
- Détourer le pilote image par image, puis empiler : fond, texte, pilote.
- Vérifier le détourage du casque sur plusieurs images.

## Style B : montage rythmé (conseillé)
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
