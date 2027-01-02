# Bruitages

À lire quand l'utilisateur demande des bruitages, ou un style qui en prévoit.
**Phase 1 et Phase 2 restent en musique seule**, sauf demande contraire dans le projet en cours.

## Les outils (dans `.claude/skills/` du dépôt)
| Besoin | Skill |
|---|---|
| Placer de vrais sons sur l'image exacte, mixer, vérifier | `real-sfx` |
| Créer un son avec une phrase, comparer ou contrôler des sons | `earshot` |
| Chercher des sons libres avec leur licence, méthode complète | `efectos-de-sonido` (Openverse) |

## Préparation à chaque session
- Earshot : `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`. Écoute (`match`, `rank`, `critique`) :
  extra `[listen]`, environ 1,1 Go de modèles à télécharger.
- Real SFX : `python3 scripts/setup.py check` dans son dossier, puis `setup.py add-library` pour le dossier de sons.
  Sans bibliothèque, il n'a que 78 sons d'interface.
- Réseau : `api.openverse.org` et `cdn.freesound.org` doivent être autorisés dans l'environnement.

## Règles
- Peu de sons : seulement sur les temps forts (drop, coupe marquante, apparition d'un mot fort). Laisser respirer.
- La musique reste devant. Ne pas ajouter un son sur chaque mouvement.
- Préférer un vrai enregistrement de moteur à un son recréé.
- Licence CC0 de préférence ; CC BY seulement avec le crédit dans la description ; jamais de licence non commerciale.
- Claude n'entend pas : donner les mesures et dire à l'utilisateur quels moments écouter.
- Ne mettre ni clips, ni musique, ni sons téléchargés dans le dépôt.
