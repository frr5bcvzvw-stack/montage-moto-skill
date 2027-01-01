# Style « PHOTOS EN RAFALE ET NÉON »

Réel de 26 s (01/01/2027), moto seule, sans paroles, 2K HDR 120 i/s. Scripts : `scripts/viseur_neon/` (chemins à adapter).
La première version (viseur de caméra, REC, batterie, tirages à bord blanc) a été refusée par l'utilisateur.

- **Contraste d'humour** : intro joyeuse en un seul plan long, ralenti et lu à l'envers, couleurs claires (`joyeux()`), puis drop sombre et très coupé.
- **Photos** : fenêtres surexposées qui s'empilent sur le plan assombri, puis plein écran (`rafale()`, `expo()`).
- **Bruits de photo** : trois bips à 3996 Hz (32 ms tous les 65 ms), mécanique en doubles claquements, sifflement de flash à 5480 Hz (`bruits.py`).
- **Mouvement** : zoom et rotation de caméra (`ROLL`), transitions en vrille, départ rapide puis ralenti (`ease()`).
- **Silhouette** : la moto détourée (BiRefNet, `masq.py`) devient lumineuse juste avant la coupe.
- **Néon** : `neon()` pilote la lumière du logo rouge et le grésillement.
- **Couleurs** : bordeaux et rouge sang renforcés, feuillage tiré vers le bordeaux, gris neutres.
- **Sources** : `logo.py` et `logoA.py` effacent un logo incrusté, `sr2.py` agrandit. Ni logo Instagram ni @.
- `masq.py` prend beaucoup de mémoire : le lancer seul.
