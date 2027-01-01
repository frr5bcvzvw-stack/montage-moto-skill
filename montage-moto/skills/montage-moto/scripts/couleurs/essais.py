"""Essais des 5 profils sur des images fixes : python essais.py dossier_sortie image1.png ... (PNG 16 bits, signal HLG ; detourage facultatif : image1_mat.png)"""
import sys, os, cv2, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from profils import *
M = np.float32([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]])
def sdr(x):      # apercu : le signal HLG lu en gamma 2.4, puis BT.2020 -> BT.709 avec couleurs hors gamut ramenees vers le gris
    l = np.clip(x, 0, 1)**2.4@M.T; y = np.clip(l@np.float32([.2126, .7152, .0722]), 1e-5, 1)[..., None]; c = l-y
    k = np.minimum(1, np.minimum((1-y)/np.maximum(c.max(-1, keepdims=True), 1e-5), y/np.maximum(-c.min(-1, keepdims=True), 1e-5))); return np.clip(y+c*k, 0, 1)**(1/2.4)
if __name__ == '__main__':
    o = sys.argv[1]; L = []; masque = lambda f: cv2.imread(f[:-4]+'_mat.png', 0).astype('float32')/255 if os.path.exists(f[:-4]+'_mat.png') else None
    for n, f in enumerate(sys.argv[2:]):
        x = cv2.imread(f, -1)[..., ::-1].astype('float32')/65535; a = analyse([x]); print(n, {k: (round(v, 3) if isinstance(v, float) else v.round(3).tolist()) for k, v in a.items()}); R = [x]+[applique(x, p, a, sujet=masque(f)) for p in PROFILS]; l = []
        for p, r in zip(['ORIGINE']+list(PROFILS), R):
            r = (sdr(r)[..., ::-1]*255).round().astype('uint8'); cv2.imwrite(f'{o}/{p}_{n}.png', r); l.append(cv2.resize(r, (640, 360), interpolation=cv2.INTER_AREA))
        L.append(np.vstack(l))
    cv2.imwrite(f'{o}/planche.jpg', np.hstack(L), [1, 92])
