"""Prépare les rendus Blender du décor de Noël pour le site :
recadre chaque coin sur son contenu, ajoute un léger halo chaud autour des ampoules,
fabrique deux calques de lueurs (ampoules paires / impaires) qui scintillent en alternance,
et enregistre le tout en WebP dans img/.

    python3 assembler_decor.py
"""
import json, os
import cv2
import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
REND = os.path.join(ICI, "rendus")
IMG = os.path.join(ICI, "..", "img")
CHAUD = np.array([1.0, 0.74, 0.42], np.float32)       # teinte des lueurs


def halo(shape, pts, rayon, force):
    g = np.zeros(shape, np.float32)
    for (x, y) in pts:
        cv2.circle(g, (int(round(x)), int(round(y))), max(1, int(rayon * 0.25)), 1.0, -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(g, (0, 0), rayon * 0.45)
    if g.max() > 0:
        g = g / g.max()
    return np.clip(g * force, 0, 1)


def ajoute_lumiere(rgba, g):
    """Lumière additive : la couleur chaude s'ajoute, l'opacité monte là où la lueur déborde dans le vide."""
    a = rgba[..., 3:4]; p = rgba[..., :3] * a
    p = np.minimum(1, p + CHAUD * g[..., None])
    a2 = np.maximum(a, g[..., None])
    rgb = np.where(a2 > 1e-4, p / np.maximum(a2, 1e-4), 0)
    return np.dstack([np.clip(rgb, 0, 1), a2])


def enregistre(arr, nom, largeur_max=None, q=84):
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8), "RGBA")
    if largeur_max and im.width > largeur_max:
        im = im.resize((largeur_max, round(im.height * largeur_max / im.width)), Image.LANCZOS)
    chemin = os.path.join(IMG, nom)
    im.save(chemin, quality=q, alpha_quality=92, method=6)
    return im.size, os.path.getsize(chemin)


def coin(nom, largeur_max=1200):
    src = np.asarray(Image.open(os.path.join(REND, f"noel_{nom}.png")).convert("RGBA"), np.float32) / 255
    H, W = src.shape[:2]
    pts = [(x * 1000 + W / 2, (0.5 - y) * 1000) for (x, y) in json.load(open(os.path.join(REND, f"noel_{nom}_ampoules.json")))]
    # on garde seulement les ampoules visibles (pixel clair et chaud au centre), pas celles cachées derrière le ruban ou une boule
    def visible(x, y):
        r, g, b, al = src[int(round(y)), int(round(x))] if 0 <= x < W and 0 <= y < H else (0, 0, 0, 0)
        return al > 0.5 and r > 0.8 and g > 0.6
    pts = [p for p in pts if visible(*p)]
    # halo fixe, discret, cuit dans l'image
    img = ajoute_lumiere(src, halo((H, W), pts, 22, 0.55))
    # deux calques de lueurs plus larges, en alternance
    vide = np.zeros((H, W, 4), np.float32)
    lu_a = ajoute_lumiere(vide, halo((H, W), pts[0::2], 44, 0.9))
    lu_b = ajoute_lumiere(vide, halo((H, W), pts[1::2], 44, 0.9))
    # recadrage sur le contenu (marge de 12 px), commun aux trois calques
    m = img[..., 3] > 0.012
    ys, xs = np.where(m)
    x0, x1 = max(0, xs.min() - 12), min(W, xs.max() + 13); y0, y1 = max(0, ys.min() - 12), min(H, ys.max() + 13)
    # les bords qui touchent le cadre restent collés au cadre (le décor « sort » de l'écran)
    out = {}
    for suffixe, arr in (("", img), ("_lueurs_a", lu_a), ("_lueurs_b", lu_b)):
        out[suffixe] = enregistre(arr[y0:y1, x0:x1], f"noel_coin_{nom}{suffixe}.webp", largeur_max, q=84 if not suffixe else 70)
    print(nom, "recadré", (x0, y0, x1, y1), "→", {k or "image": v for k, v in out.items()})


def congere():
    src = np.asarray(Image.open(os.path.join(REND, "noel_neige.png")).convert("RGBA"), np.float32) / 255
    m = src[..., 3] > 0.012
    ys, xs = np.where(m)
    y0, x0 = max(0, ys.min() - 6), max(0, xs.min() - 6)
    print("monticule", enregistre(src[y0:, x0:], "noel_monticule.webp", 1200, q=82))


if __name__ == "__main__":
    for n in ("hg", "hd", "bd"):
        coin(n)
    congere()
