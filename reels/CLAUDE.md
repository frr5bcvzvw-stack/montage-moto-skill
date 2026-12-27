# Projet Remotion

## GSAP : se caler sur l'image en cours, jamais sur l'horloge
Remotion calcule les images dans le désordre et en parallèle. Une timeline GSAP doit donc rester en pause et être positionnée à `frame / fps` :

```jsx
const useGsapTimeline = (build) => {
  const scope = useRef(null), tl = useRef(null);
  const frame = useCurrentFrame(), {fps} = useVideoConfig();
  useLayoutEffect(() => {
    const ctx = gsap.context(() => { tl.current = build(gsap.timeline({paused: true})); }, scope);
    return () => ctx.revert();
  }, []);
  useLayoutEffect(() => { tl.current.seek(frame / fps, false); }, [frame, fps]);
  return scope; // à poser en ref sur le conteneur
};
```

- Pas de `play()`, de `gsap.to()` lancé seul, de `gsap.ticker`, de ScrollTrigger ni de `Math.random()` (utiliser `random(seed)` de Remotion).
- Contrôle : un rendu avec `--concurrency=1` et un autre avec `--concurrency=4` doivent être identiques.
- Three.js (React Three Fiber) : créer le `ShaderMaterial` avec `useMemo` et le poser avec `<primitive attach="material">`. Passé en prop, `uniforms` n'est copié qu'une fois et l'effet reste figé sur la première image de chaque onglet.

## Effet du drop
`src/DropFx.jsx` (Three.js + GSAP) : 3 passes empilées de 1440x810 (étincelles derrière, étincelles devant, lumière), 408 images à 120 i/s.

```bash
npx remotion render src/index.jsx DropFx fx.mp4 --codec=h264 --crf=8 --gl=swangle
```

`comp8.py` (skill montage-moto) lit ce rendu dans `w/fx.mp4` et le place derrière et devant le pilote. `TEXTE=noir` donne des paroles noires sur halo clair ; sans cette variable elles sont blanches.

## Lecteur iPhone
`src/IphonePlayer.jsx` : 3 passes empilées de 1440x810 (interface sur noir, sur blanc, masque du verre), 288 images à 120 i/s. `son.json` : title, artist, cover (fichier de `public/`), start et duration en secondes, tint, x, y.

```bash
npx remotion render src/index.jsx IphonePlayer ui.mp4 --props=son.json --codec=h264 --crf=4 --pixel-format=yuv444p --image-format=png
```

## Animations dessinées
- Style : sombre et adulte, jamais enfantin. Silhouettes presque noires à contre-jour, liseré fin, pluie et brume, une seule couleur forte gardée pour le moment clé.
- `html-anime-*` : reprendre le découpage, le rythme (24 dessins par seconde, poses tenues) et le cadrage, mais rendre avec Remotion. Leur sortie HyperFrames, leur `harness/` et leur GSAP par CDN ne servent pas ici.
- `smear-frames` : traînée de lame en croissant, 1 ou 2 dessins au plus, sans flou.
