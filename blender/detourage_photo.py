"""Détourage de la photo d'ouverture : la chevelure afro est séparée du fond beige par différence de couleur
avec le fond estimé (le fond est clair, les cheveux sont sombres), et le reste du corps (robe, gloss, mains)
reprend le masque isnet. Les couleurs des mèches fines sont nettoyées du beige."""
import cv2, numpy as np
from PIL import Image

I8 = np.asarray(Image.open("/home/claude/cutebeauty-vitrine/img/hero_full.webp").convert("RGB"))
I = I8.astype(np.float32) / 255
H, W = I.shape[:2]
A_isnet = np.asarray(Image.open("/tmp/cut/cut_isnet.png"))[..., 3].astype(np.float32) / 255
L = I @ np.array([0.2126, 0.7152, 0.0722], np.float32)

tx0, ty0, tx1, ty1 = 19, 455, 415, 690       # bloc de texte incrusté
texte = np.zeros((H, W), bool); texte[ty0:ty1, tx0:tx1] = True

def conv_norm(img, w, sigmas=(10, 30, 90, 250)):
    """Remplissage par convolution normalisée multi-échelle : garde le détail fin là où il y a des échantillons."""
    out = np.zeros_like(img); reste = np.ones(w.shape, np.float32)
    for s in sigmas:
        k = (0, 0)
        num = cv2.GaussianBlur(img * w[..., None], k, s); den = cv2.GaussianBlur(w, k, s)
        est = num / np.maximum(den, 1e-6)[..., None]
        conf = np.clip(den / 0.25, 0, 1)
        prend = reste * conf
        out += est * prend[..., None]; reste = reste * (1 - conf)
    out += est * reste[..., None]
    return out

# 1) fond : pixels clairs hors du sujet, affinés deux fois (on écarte les bords de mèches plus sombres)
solide = cv2.erode((A_isnet > 0.85).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
Lmax = cv2.dilate(L, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
cand = (L > 0.42) & ~texte & (A_isnet < 0.6) & (L > Lmax - 0.05)
w = cand.astype(np.float32)
B = conv_norm(I, w)
for _ in range(3):
    d = np.linalg.norm(I - B, axis=2)
    w = (cand & (d < 0.05) & (L >= (B @ np.array([0.2126, 0.7152, 0.0722], np.float32)) - 0.03)).astype(np.float32)
    B = conv_norm(I, w)
LB = B @ np.array([0.2126, 0.7152, 0.0722], np.float32)

# 2) alpha par différence avec le fond, projeté sur la direction fond → cheveux
CH = np.array([0.09, 0.055, 0.04], np.float32)
dirn = B - CH
num = np.sum((B - I) * dirn, axis=2); den = np.sum(dirn * dirn, axis=2)
a_diff = np.clip(num / np.maximum(den, 1e-4), 0, 1)
a_diff = np.clip((a_diff - 0.05) / 0.72, 0, 1)          # un peu de gain : mèches éclairées bien opaques

# 3) on n'autorise la différence que près du sujet (pas dans les ombres du mur au loin)
proche = cv2.dilate((A_isnet > 0.05).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (601, 601))) > 0
coeur = (A_isnet > 0.5)
a = np.where(proche, a_diff, 0)
a = np.maximum(a, np.where(coeur & (LB - L < 0.12) , A_isnet, 0))   # parties claires du sujet (robe, gloss, dents) : isnet
a = np.maximum(a, np.clip((A_isnet - 0.5) / 0.4, 0, 1) * (L < LB - 0.05))
a[texte] = a_diff[texte] * (L[texte] < 0.5)            # dans le bloc de texte, seul le texte et les mèches sombres
corps = (A_isnet > 0.5).astype(np.uint8)
cnt, _ = cv2.findContours(corps, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
plein = np.zeros_like(corps); cv2.drawContours(plein, [c for c in cnt if cv2.contourArea(c) > 5000], -1, 1, -1)
plein = cv2.erode(plein, np.ones((7, 7), np.uint8))
plein_f = cv2.GaussianBlur(plein.astype(np.float32), (0, 0), 2.0)
a = np.maximum(a, plein_f * ~texte)
# 4) nettoyage : petites taches isolées hors du sujet
m = (a > 0.35).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
garde = np.zeros(n, bool); garde[1:] = st[1:, cv2.CC_STAT_AREA] > 400
lab_t = lab.copy()
grand = garde[lab]
zone = cv2.dilate(grand.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
a = np.where(zone | texte, a, 0)
np.save("/tmp/cbwork/matte/alpha.npy", a); np.save("/tmp/cbwork/matte/fond.npy", B)

# 5) couleurs nettoyées du beige dans les mèches fines
Fh = conv_norm(I, (a > 0.92).astype(np.float32), sigmas=(6, 20, 60, 200))
F = (I - (1 - a[..., None]) * B) / np.maximum(a, 0.05)[..., None]
t = np.clip((a - 0.15) / 0.5, 0, 1)[..., None]
F = np.clip(F * t + Fh * (1 - t), 0, 1)
F = np.where((a > 0.985)[..., None], I, F)
out = np.dstack([F, a])
Image.fromarray((out * 255 + .5).astype(np.uint8)).save("/tmp/cbwork/matte/cut_full.png")
g = np.asarray(Image.open("/home/claude/boutique-chemise/fond-paillettes-anime/fond-paillettes-poster.png").convert("RGB").resize((W, H)), np.float32) / 255
comp = F * a[..., None] + g * (1 - a[..., None])
Image.fromarray((comp * 255 + .5).astype(np.uint8)).save("/tmp/cbwork/matte/comp.png")
Image.fromarray((a * 255).astype(np.uint8)).save("/tmp/cbwork/matte/alpha.png")
Image.fromarray((B * 255).astype(np.uint8)).save("/tmp/cbwork/matte/fond.png")
print("ok")
