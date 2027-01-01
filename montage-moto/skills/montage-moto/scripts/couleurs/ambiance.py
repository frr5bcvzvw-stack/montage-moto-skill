"""Ambiance d'un son -> profil conseille.  python ambiance.py son.wav [--ambiance triste] [--dernier TEAL]
La mesure ne comprend pas les paroles : Claude lit leur sens et le donne avec --ambiance, qui pese plus que la mesure."""
import sys, numpy as np
AMB = {  # ambiance : poids de chaque profil
 'triste': dict(MOODY=1, DARK=.5, WARM=.2), 'melancolique': dict(MOODY=1, WARM=.45, DARK=.35), 'energique': dict(TEAL=1, DARK=.5, CLEAN=.4), 'romantique': dict(WARM=1, CLEAN=.45, MOODY=.2),
 'epique': dict(TEAL=.9, DARK=.9), 'sombre': dict(DARK=1, MOODY=.55), 'nostalgique': dict(WARM=1, MOODY=.6), 'joyeux': dict(CLEAN=1, WARM=.65, TEAL=.45)}
def mesure(f):
    import librosa
    y, sr = librosa.load(f, sr=22050); o = librosa.onset.onset_strength(y=y, sr=sr); t = float(np.atleast_1d(librosa.feature.tempo(onset_envelope=o, sr=sr))[0]); t = t/2 if t > 150 else t
    r = librosa.feature.rms(y=y)[0]; r = r/(np.abs(y).max()+1e-9); c = librosa.feature.chroma_cqt(y=y, sr=sr).mean(1)
    M = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); m = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17]); k = lambda p: max(np.corrcoef(np.roll(p, i), c)[0, 1] for i in range(12))
    return dict(tempo=t, energie=float(np.clip(r.mean()/.30, 0, 1)), attaques=len(librosa.onset.onset_detect(onset_envelope=o, sr=sr))/(len(y)/sr), brillance=float(np.clip(librosa.feature.spectral_centroid(y=y, sr=sr).mean()/3500, 0, 1)), majeur=float(np.clip((k(M)-k(m))*4, -1, 1)), ecarts=float(np.clip(r.std()/r.mean(), 0, 1)))
def ambiances(q):
    v = np.clip((q['tempo']-70)/70, 0, 1); e = q['energie']; a = np.clip(q['attaques']/5, 0, 1); b = q['brillance']; M = (q['majeur']+1)/2; n = 1-M; act = .4*v+.3*e+.3*a
    return dict(triste=.5*n+.5*(1-act)-.1*b, melancolique=.45*n+.35*(1-v)+.20*(1-e), energique=.9*act+.1*b, romantique=.5*M+.5*(1-act)-.1*a, epique=.45*e+.35*q['ecarts']+.20*n, sombre=.5*n+.35*(1-b)+.15*e, nostalgique=.35*M+.35*(1-v)+.30*(1-b), joyeux=.55*M+.35*act+.10*b)
def choisis(amb, dernier=None, voulue=None, chaleur=None):
    s = {p: 0. for p in ('WARM', 'DARK', 'TEAL', 'CLEAN', 'MOODY')}; w = np.array(list(amb.values())); w = np.exp((w-w.max())*9); w /= w.sum()
    for (k, _), u in zip(amb.items(), w):
        for p, z in AMB[k].items(): s[p] += u*z
    if voulue:
        for p, z in AMB[voulue].items(): s[p] += 1.2*z
    if chaleur is not None: s['WARM'] += np.clip(chaleur*1.5, -.08, .08)          # une image deja chaude appelle un peu plus WARM
    if dernier in s: s[dernier] *= .75                                             # ne pas remettre toujours le meme
    return sorted(s.items(), key=lambda z: -z[1])
if __name__ == '__main__':
    g = lambda k: sys.argv[sys.argv.index(k)+1] if k in sys.argv else None
    q = mesure(sys.argv[1]); a = ambiances(q); print('mesures   ', {k: round(v, 2) for k, v in q.items()}); print('ambiances ', [(k, round(float(v), 2)) for k, v in sorted(a.items(), key=lambda z: -z[1])]); print('profils   ', [(k, round(float(v), 2)) for k, v in choisis(a, g('--dernier'), g('--ambiance'))])
