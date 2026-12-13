# CUTE BEAUTY · site vitrine

- Accueil (présentation de la marque) : https://wilco971.github.io/cutebeauty-vitrine/
- Page produit Gloss 2 en 1 : https://wilco971.github.io/cutebeauty-vitrine/produit.html

## Ouverture de Noël sur fond paillettes (branche `noel-paillettes`)

- Fond de l'ouverture : vidéo en boucle de 8 s (`img/fond-paillettes-boucle.webm` / `.mp4`, image fixe `img/fond-paillettes-poster.webp`), faite dans Blender à partir de l'image paillettes fournie par Wilco.
- Photo : `img/hero_cut.webp` (mannequin détouré) et `img/hero_txt.webp` (texte « Deux finis. Un seul tube. », révélé de gauche à droite).
- Décor de Noël (rendus Blender, ajoutés par `noel.js`) : coins `img/noel_coin_hg|hd|bd.webp` (sapin givré, ruban de satin et nœud, boules, guirlande), calques `_lueurs_a|b` qui font scintiller les ampoules, monticule de neige `img/noel_monticule.webp` sous la pile de cadeaux.
- Pour refaire les rendus : `cd blender && python3 decor_noel_paillettes.py hg 48` (idem `hd`, `bd`, `neige`), puis `python3 assembler_decor.py`. Les fichiers `.blend` s'ouvrent dans Blender.
- Sur téléphone : seul le coin haut gauche et le monticule s'affichent, pour ne pas cacher le visage.
