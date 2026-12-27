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
