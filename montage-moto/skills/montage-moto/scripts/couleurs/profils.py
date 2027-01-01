"""Bibliotheque de 5 profils d'etalonnage cinema (images HLG BT.2020, flottant 0..1).

  from profils import analyse, applique
  a = analyse([image, ...])            # une fois par PLAN (pas par image : sinon la couleur palpite)
  sortie = applique(image, 'DARK', a)  # toujours depuis l'image d'origine : changer de profil ne degrade rien

Options : force (0..1), sujet (detourage 0..1 : les teintes y sont allegees), grain (numero d'image ou None).
"""
import numpy as np, cv2
Y = np.float32([.2627, .6780, .0593])
V = lambda *a: np.float32(a)
# cont : contraste autour de pivot | noir : niveau des noirs | haut : plafond des hautes lumieres
# expo : luminosite mediane visee | omb/moy/hau : teinte des ombres, tons moyens, hautes lumieres (R,G,B)
# sat, bleu, vert, chaud : saturation generale et par famille | petrole : ciel tire vers le cyan | neutre : part de dominante corrigee
PROFILS = {
 'WARM':  dict(nom='CINEMATIC WARM', cont=1.06, pivot=.40, noir=.016, haut=.90, expo=.44, omb=V(.040,-.010,-.008), moy=V(.044,-.002,-.034), hau=V(.040,.006,-.062), sat=.94, bleu=.40, vert=.74, chaud=1.10, petrole=.25, neutre=.15, grain=.0055),
 'DARK':  dict(nom='DARK CINEMATIC', cont=1.30, pivot=.46, noir=.000, haut=.80, expo=.24, omb=V(-.028,-.004,.042), moy=V(-.026,-.002,.036), hau=V(-.014,.000,.018), sat=.70, bleu=.80, vert=.50, chaud=.88, petrole=.10, neutre=.25, grain=.0075),
 'TEAL':  dict(nom='TEAL & ORANGE', cont=1.18, pivot=.42, noir=.006, haut=.91, expo=.40, omb=V(-.024,.005,.018), moy=V(.002,.000,-.002), hau=V(.032,.004,-.044), sat=1.06, bleu=.92, vert=.62, chaud=1.24, petrole=.85, neutre=.20, grain=.0050),
 'CLEAN': dict(nom='CLEAN FILMIC', cont=1.04, pivot=.42, noir=.008, haut=.94, expo=.43, omb=V(0,0,0), moy=V(0,0,0), hau=V(.003,.001,-.003), sat=.90, bleu=.84, vert=.88, chaud=1.00, petrole=.08, neutre=.60, grain=.0035),
 'MOODY': dict(nom='MOODY CINEMATIC', cont=.98, pivot=.40, noir=.026, haut=.76, expo=.33, omb=V(-.022,.018,-.006), moy=V(-.016,.018,-.012), hau=V(-.002,.014,-.018), sat=.50, bleu=.48, vert=.95, chaud=.90, petrole=.90, neutre=.10, grain=.0085),
}
def _masques(x, l):
    r, g, b = x[..., :1], x[..., 1:2], x[..., 2:]
    return (np.clip((b-np.maximum(r, g))*7, 0, 1), np.clip((g-np.maximum(r, b))*9, 0, 1),
            np.clip((r-b)*5, 0, 1)*np.clip((r-g+.02)*12, 0, 1))
def analyse(images):
    """Mesure luminosite, contraste, dominante et couleur d'un plan."""
    p = np.concatenate([cv2.resize(i, (240, 135), interpolation=cv2.INTER_AREA).reshape(-1, 3) for i in images]); l = p@Y; c = p-l[:, None]; k = np.abs(c).max(1)
    n = (k < .07) & (l > .12) & (l < .80); d = c[n].mean(0) if n.sum() > 300 else V(0, 0, 0); q = np.percentile(l, [2, 50, 98])
    return dict(noir=float(q[0]), mediane=float(q[1]), blanc=float(q[2]), couleur=float(k.mean()), dominante=np.float32(d), chaleur=float((c[:, 0]-c[:, 2]).mean()))
def _courbe(l, p, a, f):
    # exposition adaptee au plan (35 % de l'ecart, bornee), contraste en S, puis pied et epaule doux
    g = np.clip((p['expo']/max(a['mediane'], .08))**.35, .80, 1.16); l = l*(1+(g-1)*f)
    k = 1+(p['cont']-1)*f*(1.15 if a['blanc']-a['noir'] < .55 else 1.0)*(.88 if a['blanc']-a['noir'] > .85 else 1.0)
    u = np.clip(l, 0, 1.25); pv = p['pivot']; s = np.where(u < pv, pv*(u/pv)**k, 1-(1-pv)*(np.maximum(1-u, 0)/(1-pv))**k)
    h = 1+(p['haut']-1)*f; d = h-.24; s = s+f*(np.where(s > d, d+(h-d)*np.tanh((s-d)/(h-d)), s)-s)
    return p['noir']*f*(1-np.clip(s/.35, 0, 1))**2+s
_G = None
def _grain(shape, i):
    global _G
    if _G is None or _G[0].shape != shape[:2]:
        r = np.random.default_rng(7); _G = []
        for _ in range(9): g = cv2.GaussianBlur(r.normal(0, 1, shape[:2]).astype('float32'), (0, 0), .75*shape[1]/1440); _G.append(g/g.std())
    return _G[i % 9][..., None]
def applique(x, profil, a, force=1.0, sujet=None, grain=0):
    p = PROFILS[profil]; f = float(force); x = x.astype('float32'); l = (x@Y)[..., None]
    c = x-l-a['dominante']*p['neutre']*f*np.clip(l/.25, 0, 1)
    bl, ve, ch = _masques(x, l); peau = ch*np.clip(1-abs(np.abs(c).max(-1, keepdims=True)-.11)/.10, 0, 1)*np.clip((l-.2)*6, 0, 1)
    sat = p['sat']*np.clip((.075/max(a['couleur'], .02))**.18, .88, 1.10)                                 # image deja tres coloree : on retient
    m = sat*(1+(p['bleu']-1)*bl+(p['vert']-1)*ve+(p['chaud']-1)*ch); m = m+(np.clip(m, .80, 1.02)-m)*peau*.75   # les tons de peau restent proches du naturel
    c = c*(1+(m-1)*f)
    if sujet is not None:                                                                                 # dominante froide retiree du pilote : un pull gris reste gris
        c = c*(1-.68*f*sujet[..., None]*np.clip((np.minimum(x[..., 1:2], x[..., 2:])-x[..., :1])*8, 0, 1)*(1-.75*np.clip((np.abs(c).max(-1, keepdims=True)-.26)/.12, 0, 1)))
    t = bl*p['petrole']*f; b = c[..., 2:].copy(); c[..., 1:2] += .17*t*b; c[..., 2:] -= .20*t*b; c[..., 1:2] -= .10*ve*f*c[..., 1:2]
    n = _courbe(l, p, a, f).astype('float32'); c = c*np.clip((n+.02)/(l+.02), .55, 1.25)                   # la couleur suit la lumiere, pas de bavure dans les noirs
    o = np.clip(1-n/.42, 0, 1)**1.2*np.clip(n/.05, 0, 1); h = np.clip((n-.48)/.34, 0, 1)**1.2; mi = np.clip(1-o-h, 0, 1)
    moy = p['moy']+(V(.010, .002, -.012)*np.clip(a['chaleur']*12, -1, 1) if profil == 'MOODY' else 0)     # MOODY suit la tendance chaude ou froide du plan
    w = f*(1-.55*peau)
    if sujet is not None: w = w*(1-.35*sujet[..., None])
    y = n+c+(p['omb']*o+moy*mi+p['hau']*h*(1-.7*bl))*w
    if grain is not None: y = y+_grain(x.shape, grain)*p['grain']*f*np.clip(n*5, 0, 1)*(1.15-.7*n)
    return np.clip(y, 0, 1)
