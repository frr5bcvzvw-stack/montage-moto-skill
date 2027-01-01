# Style « NUIT, UN MOT À LA FOIS »

Inspiré d'un réel de nuit envoyé par l'utilisateur (01/01/2027) : 22 s, 20 plans, 2K HDR, 120 i/s. Scripts : `scripts/nuit_mots/`.

- **Jour changé en nuit** (`nuit`), sur demande seulement. La première version (courbes de couleur) a été jugée « légèrement bizarre » : ciel nuageux trop bleu, pilote éclairé comme en plein jour. Version corrigée : tout se calcule en lumière linéaire, avec les mêmes lampadaires pour le ciel, la route et le pilote.
  - Ciel presque uni et neutre, légère brume à l'horizon ; arbres en silhouettes.
  - Pilote : lumière de face quand le lampadaire arrive, puis liseré dans le dos quand il est passé ; bras qui tombent dans l'ombre ; reflet qui glisse sur le casque.
  - Lampadaires : cœur blanc, halo peu coloré, un sur quatre chaud, un passage par temps ; ils éclairent la route.
  - Même exposition d'un plan à l'autre : gain mesuré sur le torse (`expo`, réglage `CIBLE`), sinon le sweat paraît noir dans un plan et gris clair dans le suivant.
  - Finition commune au pilote et au décor : même halo d'objectif, même noir, même grain.
- **Mots** : un seul à la fois, énorme, derrière le casque, changement sec sur la voix. Russo One en blanc pour les phrases, New Rocker (proche du lettrage CORVUXX) en rouge pour les mots forts ; cyan une seule fois. La première version mélangeait six polices : changée à la demande de l'utilisateur.
- **Lisibilité** : le mot s'ouvre autour du casque, qui cache au plus un quart des deux lettres voisines.
- **Entrée « vague »** sur le mot du refrain : géant et flou, il noie le décor en rouge puis se pose en 0,3 s. Le garder pour les temps forts.
- **Mots longs** : écrits lettre par lettre.
- **Contrôle** : plaques (`AUTO`), et voitures au premier plan que le détourage prend pour le pilote : changer de plan.
- **Story** : `story.py`. L'utilisateur veut que l'emplacement et les polices de « NOUVEAU RÉEL » changent de temps en temps.
