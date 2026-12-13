"""Décor de Noël du hero Cute Beauty, d'après la référence Gel Shadow :
branches de sapin givrées, ruban de satin rouge et nœud, boules vert sapin et rouges, guirlande lumineuse, congère.
Chaque élément est rendu avec Cycles sur fond transparent, puis posé par-dessus le fond paillettes animé.

    python3 decor_noel_paillettes.py COIN [ECHANTILLONS]     COIN = hg | hd | bd | neige

Sorties : rendus/noel_COIN.png (+ rendus/noel_COIN_ampoules.json, position des ampoules pour les halos)
          decor_noel_COIN.blend (scène enregistrée, modifiable)
"""
import json, math, os, random, sys
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "rendus")
os.makedirs(SORTIE, exist_ok=True)
AMPOULES = []
HAUT = Vector((0, 0, 1))


# ------------------------------------------------------------------ matériaux
def principled(nom, couleur, rough=0.5, metal=0.0, coat=0.0, sss=0.0, aniso=0.0, emission=None, force=0.0, givre=False):
    m = bpy.data.materials.new(nom); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.65, 0.75)
    b.inputs["Anisotropic"].default_value = aniso
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = force
    if givre:   # aiguilles : vert sapin → blanc givré selon l'attribut « givre », légère variation de teinte
        at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "givre"
        va = nt.nodes.new("ShaderNodeAttribute"); va.attribute_name = "teinte"
        vert = nt.nodes.new("ShaderNodeMix"); vert.data_type = "RGBA"
        vert.inputs[6].default_value = (0.006, 0.038, 0.022, 1); vert.inputs[7].default_value = (0.02, 0.085, 0.05, 1)
        nt.links.new(va.outputs["Fac"], vert.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[7].default_value = (0.86, 0.91, 0.97, 1)
        nt.links.new(vert.outputs[2], mix.inputs[6]); nt.links.new(at.outputs["Fac"], mix.inputs[0])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        for entree, a, z in (("Roughness", rough, 0.7), ("Subsurface Weight", 0.0, 0.3)):
            mr = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(at.outputs["Fac"], mr.inputs[0])
            mr.inputs[3].default_value = a; mr.inputs[4].default_value = z
            nt.links.new(mr.outputs[0], b.inputs[entree])
    return m


def materiaux():
    return {
        "aiguille": principled("Aiguilles", (0.01, 0.05, 0.03), rough=0.38, givre=True),
        "bois": principled("Bois", (0.06, 0.03, 0.015), rough=0.75),
        "neige": principled("Neige", (0.9, 0.93, 0.97), rough=0.5, sss=0.45),
        "satin": principled("Satin rouge", (0.3, 0.0, 0.006), rough=0.33, coat=0.05, aniso=0.5),
        "boule_vert": principled("Boule vert sapin", (0.01, 0.13, 0.07), rough=0.06, metal=0.9, coat=1.0),
        "boule_rouge": principled("Boule rouge", (0.42, 0.005, 0.02), rough=0.08, metal=0.85, coat=1.0),
        "or": principled("Or", (0.85, 0.6, 0.27), rough=0.22, metal=1.0),
        "fil": principled("Fil", (0.015, 0.025, 0.015), rough=0.6),
        "ampoule": principled("Ampoule", (1.0, 0.75, 0.45), rough=0.3, emission=(1.0, 0.55, 0.2), force=10.0),
    }


def objet(nom, verts, faces, mat, attrs=None, lisse=True):
    me = bpy.data.meshes.new(nom); me.from_pydata(verts, [], faces); me.update()
    if lisse:
        me.shade_smooth()
    for k, vals in (attrs or {}).items():
        a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", vals)
    ob = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


# ------------------------------------------------------------------ géométrie de base
def spline(ctrl, n):
    """Courbe de Catmull-Rom passant par les points de contrôle."""
    P = [Vector(c) for c in ctrl]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2])
    return out


def tube(pts, r0, r1, n=6):
    verts, faces = [], []
    pts = [Vector(p) for p in pts]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = t.orthogonal().normalized(); b2 = t.cross(a)
        r = r0 + (r1 - r0) * i / (len(pts) - 1)
        for k in range(n):
            ang = 2 * math.pi * k / n
            verts.append(tuple(p + (a * math.cos(ang) + b2 * math.sin(ang)) * r))
    for i in range(len(pts) - 1):
        for k in range(n):
            a1, b1 = i * n + k, i * n + (k + 1) % n
            faces.append((a1, b1, b1 + n, a1 + n))
    return verts, faces


def courbe(p0, d, L, n, courbure, chute):
    d = Vector(d).normalized(); side = Vector((-d.y, d.x, 0))
    return [Vector(p0) + d * L * t + side * courbure * L * t * t + Vector((0, 0, -chute * L * t * t)) for t in np.linspace(0, 1, n)]


# ------------------------------------------------------------------ sapin
def branche(rng, origine, direction, L, givre=0.35, densite=1500, neige=0.6):
    """Branche de sapin Nordmann : tige, rameaux alternés, aiguilles courtes en deux rangs, givre au bout,
    et une liste de paquets de neige (posés ensuite en métaballes)."""
    V, F, G, T = [], [], [], []
    BV, BF = [], []
    paquets = []

    def aiguilles(pts, dens, lref, givre_bout):
        pts = [Vector(p) for p in pts]
        seg = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
        n = max(12, int(seg * dens))
        for _ in range(n):
            u = rng.random() * (len(pts) - 1); i = min(int(u), len(pts) - 2); f = u - i
            p = pts[i].lerp(pts[i + 1], f); ax = (pts[i + 1] - pts[i]).normalized()
            cote = ax.cross(HAUT).normalized(); haut = cote.cross(ax).normalized()
            s = 1 if rng.random() < 0.5 else -1
            if rng.random() < 0.3:     # aiguilles du dessus, couchées vers l'avant
                rad = (haut + cote * rng.uniform(-0.7, 0.7)).normalized()
            else:                      # deux rangs latéraux, légèrement relevés
                rad = (cote * s + haut * rng.uniform(0.0, 0.5)).normalized()
            th = math.radians(rng.uniform(42, 72))
            dn = (ax * math.cos(th) + rad * math.sin(th)).normalized()
            pos = u / (len(pts) - 1)
            l = lref * rng.uniform(0.82, 1.12) * (1 - 0.35 * pos ** 3)
            w = l * 0.1
            q = dn.cross(haut)
            q = q.normalized() if q.length > 0.1 else dn.orthogonal().normalized()
            r = dn.cross(q)
            b0 = len(V)
            V.extend([tuple(p + q * w), tuple(p - q * w * 0.5 + r * w * 0.6), tuple(p - q * w * 0.5 - r * w * 0.6),
                      tuple(p + dn * l * 0.55 + q * w * 0.5), tuple(p + dn * l)])
            F.extend([(b0, b0 + 1, b0 + 4), (b0 + 1, b0 + 2, b0 + 4), (b0 + 2, b0 + 3, b0 + 4), (b0 + 3, b0, b0 + 4)])
            fr = givre * 0.4 + givre_bout * pos ** 2.2 + 0.35 * max(0.0, dn.z) + rng.uniform(-0.25, 0.2) - 0.3
            fr = max(0.0, min(1.0, fr))
            G.extend([fr * 0.25, fr * 0.25, fr * 0.25, fr * 0.7, min(1.0, fr * 1.5)])
            T.extend([rng.random()] * 5)

    def bois(pts, r0, r1):
        v, f = tube(pts, r0, r1); o = len(BV); BV.extend(v); BF.extend(tuple(x + o for x in q) for q in f)

    tige = courbe(origine, direction, L, 18, rng.uniform(-0.1, 0.1), rng.uniform(0.0, 0.05))
    bois(tige, 0.008 * L, 0.002 * L)
    aiguilles(tige, densite * 1.2, 0.042 * L, 0.6)
    if rng.random() < neige:
        a0 = rng.randrange(3, 8); paquets.append((tige[a0:a0 + rng.randrange(4, 8)], rng.uniform(0.02, 0.03) * L))
    nr = int(rng.uniform(15, 19))
    for i in range(nr):
        t = 0.05 + 0.9 * i / nr
        idx = t * (len(tige) - 1); i0 = int(idx)
        p = tige[i0].lerp(tige[min(i0 + 1, len(tige) - 1)], idx - i0)
        ax = (tige[min(i0 + 1, len(tige) - 1)] - tige[i0]).normalized()
        s = 1 if i % 2 == 0 else -1
        lat = Vector((-ax.y, ax.x, 0)).normalized() * s
        d = (ax * 1.0 + lat * 0.8 + Vector((0, 0, rng.uniform(-0.05, 0.2)))).normalized()
        lr = L * rng.uniform(0.22, 0.32) * (1 - 0.5 * t)
        ram = courbe(p, d, lr, 10, rng.uniform(-0.12, 0.12), 0.03)
        bois(ram, 0.003 * L, 0.001 * L)
        aiguilles(ram, densite, 0.038 * L, 0.8)
        if rng.random() < 0.55:   # rameau secondaire
            k = rng.randrange(3, 6); a2 = (ram[k + 1] - ram[k]).normalized(); l2 = Vector((-a2.y, a2.x, 0)) * -s
            sub = courbe(ram[k], (a2 + l2 * 0.9).normalized(), lr * 0.45, 6, 0.05, 0.02)
            bois(sub, 0.002 * L, 0.0008 * L); aiguilles(sub, densite, 0.032 * L, 0.85)
        if rng.random() < neige:
            k = rng.randrange(0, 3); paquets.append((ram[k:k + rng.randrange(4, 8)], rng.uniform(0.012, 0.02) * L))
    return (V, F, G, T), (BV, BF), paquets


def neige_metaballes(rng, paquets, M):
    """Paquets de neige posés sur les rameaux : chapelets de métaballes fondues ensemble, puis légèrement bosselés."""
    mb = bpy.data.metaballs.new("Neige"); mb.resolution = 0.006; mb.render_resolution = 0.0025; mb.threshold = 0.6
    for pts, r in paquets:
        pts = [Vector(p) for p in pts]; m = len(pts)
        for i, p in enumerate(pts):
            u = i / max(1, m - 1); rr = r * (0.45 + 0.55 * math.sin(math.pi * u)) * rng.uniform(0.8, 1.15)
            for _ in range(2):
                e = mb.elements.new(); e.type = "ELLIPSOID"
                e.co = p + Vector((rng.uniform(-0.3, 0.3) * rr, rng.uniform(-0.3, 0.3) * rr, rr * 0.55))
                e.radius = rr * 1.6; e.size_x, e.size_y, e.size_z = 1.0, 1.0, 0.55
    ob = bpy.data.objects.new("Neige", mb); bpy.context.scene.collection.objects.link(ob)
    mb.materials.append(M["neige"])
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    dsp = ob.modifiers.new("relief", "DISPLACE"); tx = bpy.data.textures.new("bruit_neige", "CLOUDS")
    tx.noise_scale = 0.012; tx.noise_depth = 2; dsp.texture = tx; dsp.strength = 0.004
    ob.data.shade_smooth()


def sapin(rng, M, specs):
    """specs : liste de (origine, direction, longueur, givre)"""
    V, F, G, T, BV, BF, P = [], [], [], [], [], [], []
    for (o, d, L, g) in specs:
        (v, f, gg, tt), (bv, bf), pq = branche(rng, o, d, L, givre=g)
        off = len(V); V += v; F += [tuple(x + off for x in q) for q in f]; G += gg; T += tt
        off = len(BV); BV += bv; BF += [tuple(x + off for x in q) for q in bf]
        P += pq
    objet("Aiguilles", V, F, M["aiguille"], attrs={"givre": G, "teinte": T}, lisse=False)
    objet("Bois", BV, BF, M["bois"])
    if P:
        neige_metaballes(rng, P, M)


# ------------------------------------------------------------------ ruban, nœud, boules, guirlande
def bande(pts, largeur, M, nom="Ruban", torsion=0.0, bombe=0.035, coupe_v=False, haut=HAUT, largeur_selon=None):
    """Ruban de satin : section légèrement bombée (5 points), torsion douce, bout coupé en V au besoin."""
    pts = [Vector(p) for p in pts]; n = len(pts); V, F = [], []
    ks = (-1, -0.5, 0, 0.5, 1)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if largeur_selon is not None:
            ls = Vector(largeur_selon); cote = (ls - t * t.dot(ls)).normalized()
        else:
            cote = t.cross(haut).normalized()
        if torsion:
            cote = Quaternion(t, torsion * math.sin(i / n * math.pi)) @ cote
        nrm = cote.cross(t).normalized()
        for k in ks:
            V.append(tuple(p + cote * k * largeur / 2 + nrm * bombe * largeur * (1 - k * k)))
    m = len(ks)
    last = n - 2 if coupe_v else n - 1
    for i in range(last):
        for k in range(m - 1):
            F.append((i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k))
    if coupe_v:   # queue d'aronde : le milieu du bout recule
        a = (n - 2) * m; b = (n - 1) * m; tt = pts[-1] - pts[-2]
        c = len(V); V.append(tuple(pts[-1] - tt * 0.95))
        F += [(a, a + 1, c), (a + 1, a + 2, c), (a + 2, a + 3, c), (a + 3, a + 4, c),
              (a, c, b), (a + 4, b + 4, c)]
    ob = objet(nom, V, F, M["satin"])
    sol = ob.modifiers.new("epaisseur", "SOLIDIFY"); sol.thickness = largeur * 0.02; sol.offset = 0
    sub = ob.modifiers.new("lisse", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    return ob


def noeud(centre, taille, M, angle=0.0):
    """Nœud de satin : deux boucles inclinées vers l'arrière (on voit la face du ruban et l'intérieur des boucles),
    un passant serré au centre, deux pans coupés en V."""
    c = Vector(centre); R = Matrix.Rotation(angle, 4, "Z")
    w = taille * 0.62
    for s in (1, -1):
        al = math.radians(38)
        X = R @ Vector((s, 0, 0)); D = R @ Vector((0, math.cos(al), math.sin(al)))
        N = X.cross(D).normalized()
        pts = []
        for k in range(48):
            u = k / 47 * 2 * math.pi
            x = taille * (0.52 - 0.52 * math.cos(u)) * (1.0 + 0.06 * math.sin(u))
            y = taille * 0.5 * math.sin(u) * (1 - 0.3 * math.cos(u))
            pts.append(c + X * x + D * y + Vector((0, 0, taille * 0.12)))
        bande(pts, w, M, nom="Boucle", bombe=0.06, torsion=0.18 * s, largeur_selon=N)
    for s in (1, -1):   # pans qui tombent, bout en V
        pts = [c + R @ Vector((s * (taille * 0.18 * t + taille * 0.16 * math.sin(t * 2.6)), -taille * 0.12 - taille * 1.7 * t, taille * 0.06 - taille * 0.12 * t)) for t in np.linspace(0, 1, 22)]
        bande(pts, w * 0.85, M, nom="Pan", torsion=0.55 * s, bombe=0.04, coupe_v=True)
    # passant : petit anneau de ruban qui serre le centre (largeur verticale)
    pts = [c + R @ Vector((taille * 0.21 * math.cos(u), taille * 0.03, taille * 0.2 + taille * 0.15 * math.sin(u))) for u in np.linspace(0, 2 * math.pi, 34)]
    bande(pts, w * 0.72, M, nom="Passant", bombe=0.14, largeur_selon=R @ Vector((0, 1, 0)))


def boule(p, r, M, mat="boule_vert", fil_jusqua=None):
    p = Vector(p)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=p)
    b = bpy.context.active_object; b.data.materials.append(M[mat]); b.data.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r * 0.2, depth=r * 0.24, location=p + Vector((0, r * 0.98, 0)), rotation=(math.pi / 2, 0, 0))
    cap = bpy.context.active_object; cap.data.materials.append(M["or"])
    bev = cap.modifiers.new("b", "BEVEL"); bev.width = r * 0.02; bev.segments = 2
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.09, minor_radius=r * 0.022, location=p + Vector((0, r * 1.15, 0)), rotation=(0, math.pi / 2, 0))
    bpy.context.active_object.data.materials.append(M["or"])
    if fil_jusqua is not None:   # fil doré qui remonte se perdre dans les branches
        fil = [p + Vector((0, r * 1.2, 0)), Vector((p.x + 0.01, fil_jusqua, p.z - 0.03))]
        v, f = tube(fil, 0.0012, 0.0012, n=4); objet("Fil boule", v, f, M["or"])


def guirlande(ctrl, M, n_amp=12, r=0.0075):
    pts = spline(ctrl, 16)
    v, f = tube(pts, 0.0018, 0.0018, n=5); objet("Fil", v, f, M["fil"])
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
    for k in range(n_amp):
        cible = (k + 0.5) / n_amp * cum[-1]
        i = max(j for j in range(len(cum)) if cum[j] <= cible); i = min(i, len(pts) - 2)
        f = (cible - cum[i]) / max(1e-9, cum[i + 1] - cum[i]); p = pts[i].lerp(pts[i + 1], f)
        AMPOULES.append((p.x, p.y))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p + Vector((0, 0, 0.005)))
        a = bpy.context.active_object; a.scale = (1, 1, 1.4); a.data.materials.append(M["ampoule"]); a.data.shade_smooth()


# ------------------------------------------------------------------ scène et rendu
def scene(res, ortho, echantillons):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = -0.4
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("Monde"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.75, 0.7, 0.85, 1); bg.inputs[1].default_value = 0.22
    sc.world = w
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = ortho; cam.location = (0, 0, 5); sc.camera = cam
    for nom, loc, e, taille, coul in (("Cle", (-2.4, 2.6, 3.4), 520, 2.4, (1.0, 0.94, 0.88)),
                                       ("Contre", (2.8, -1.4, 1.4), 220, 1.6, (0.86, 0.88, 1.0)),
                                       ("Douce", (0.6, -0.4, 4.2), 90, 4.0, (1.0, 0.95, 0.97))):
        l = bpy.data.lights.new(nom, "AREA"); l.shape = "DISK"; l.energy = e; l.size = taille; l.color = coul
        ob = bpy.data.objects.new(nom, l); sc.collection.objects.link(ob); ob.location = loc
        ob.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def miroir_x():
    S = Matrix.Scale(-1, 4, Vector((1, 0, 0)))
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH":
            ob.matrix_world = S @ ob.matrix_world


def paillettes_neige(m):
    """Petits éclats brillants dans la neige : quelques grains très lisses qui accrochent la lumière."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260
    nt.links.new(co.outputs["Object"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.93; mr.inputs[2].default_value = 0.97
    mr.inputs[3].default_value = 0.55; mr.inputs[4].default_value = 0.04
    nt.links.new(vo.outputs["Color"], nt.nodes.new("ShaderNodeSeparateColor").inputs[0])
    sep = [n for n in nt.nodes if n.bl_idname == "ShaderNodeSeparateColor"][-1]
    nt.links.new(sep.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], b.inputs["Roughness"])


def congere(M):
    """Monticule de neige sous la pile de cadeaux : crête haute à droite qui descend vers la gauche,
    bord supérieur arrondi, surface bosselée et pailletée."""
    rng = random.Random(5)
    nx, ny = 520, 80; x0, x1 = -0.82, 0.82
    bosses = [(0.55, 0.35, 0.16), (0.1, 0.22, 0.06), (0.32, 0.12, 0.04), (-0.25, 0.2, 0.035), (0.75, 0.2, 0.05)]
    def crete(x):
        pente = 1 / (1 + math.exp(-(x + 0.25) / 0.16))          # monte de gauche à droite
        y = -0.46 + 0.3 * pente + 0.012 * math.sin(x * 21.0)
        for (cx, lx, hy) in bosses:
            y += hy * math.exp(-((x - cx) / lx) ** 2) * pente
        return y
    V, F = [], []
    for i in range(nx):
        x = x0 + (x1 - x0) * i / (nx - 1); yt = crete(x)
        for j in range(ny):
            v = j / (ny - 1)
            y = -0.56 + (yt + 0.56) * v
            prof = math.sqrt(max(0.0, 1 - v ** 5))
            V.append((x, y, 0.16 * prof * (0.3 + 0.7 * min(1, (yt + 0.56) / 0.3))))
    for i in range(nx - 1):
        for j in range(ny - 1):
            F.append((i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1))
    ob = objet("Monticule", V, F, M["neige"])
    dsp = ob.modifiers.new("relief", "DISPLACE"); tx = bpy.data.textures.new("c", "CLOUDS")
    tx.noise_scale = 0.04; tx.noise_depth = 3; dsp.texture = tx; dsp.strength = 0.018; dsp.direction = "Z"
    paillettes_neige(M["neige"])


def coin(nom, echantillons):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    AMPOULES.clear()
    rng = random.Random({"hg": 11, "hd": 23, "bd": 41, "neige": 5}[nom])
    M = materiaux()
    if nom in ("hg", "hd"):
        scene((1600, 1000), 1.6, echantillons)
        O = Vector((-0.86, 0.56, 0))
        specs = [(O, (1.0, -0.1, 0), 1.1, 0.35), (O + Vector((0, -0.04, -0.05)), (0.9, -0.45, 0), 1.0, 0.3),
                 (O + Vector((0.02, 0, 0.03)), (0.6, -0.8, 0), 0.85, 0.4), (O + Vector((0, 0.02, 0.02)), (1.0, 0.12, 0), 0.75, 0.3),
                 (O + Vector((0, -0.1, -0.06)), (0.25, -1.0, 0), 0.7, 0.35), (O + Vector((0.32, 0.04, 0.05)), (0.95, -0.28, 0), 0.6, 0.45),
                 (O + Vector((0.1, -0.2, 0.04)), (0.75, -0.65, 0), 0.55, 0.4), (O + Vector((0.55, 0.02, -0.02)), (0.9, -0.15, 0), 0.5, 0.4)]
        sapin(rng, M, specs)
        ruban = spline([(-0.98, -0.16, 0.1), (-0.58, 0.0, 0.13), (-0.24, 0.16, 0.15), (0.02, 0.33, 0.13), (0.16, 0.62, 0.1)], 14)
        bande(ruban, 0.07, M, torsion=0.5)
        noeud((-0.24, 0.17, 0.18), 0.16, M, angle=math.radians(-12))
        boule((-0.47, -0.24, 0.1), 0.1, M, "boule_vert", fil_jusqua=0.3)
        boule((0.13, 0.17, 0.07), 0.068, M, "boule_rouge", fil_jusqua=0.6)
        boule((-0.72, -0.36, 0.06), 0.052, M, "boule_rouge", fil_jusqua=0.2)
        guirlande([(-0.86, 0.32, 0.08), (-0.6, 0.06, 0.1), (-0.3, -0.07, 0.11), (-0.02, 0.06, 0.1), (0.2, 0.3, 0.08), (0.3, 0.56, 0.06)], M, n_amp=14)
        if nom == "hd":
            miroir_x()
    elif nom == "bd":
        scene((1600, 1000), 1.6, echantillons)
        O = Vector((0.86, -0.58, 0))
        specs = [(O, (-1.0, 0.22, 0), 1.0, 0.35), (O + Vector((0, 0.05, 0.03)), (-0.75, 0.62, 0), 0.9, 0.3),
                 (O, (-0.3, 1.0, 0), 0.75, 0.4), (O + Vector((-0.25, -0.02, -0.04)), (-1.0, 0.45, 0), 0.6, 0.4),
                 (O + Vector((-0.05, 0.1, 0.05)), (-0.55, 0.85, 0), 0.6, 0.35), (O + Vector((-0.5, 0.0, -0.03)), (-1.0, 0.15, 0), 0.5, 0.4)]
        sapin(rng, M, specs)
        boule((0.38, -0.18, 0.12), 0.1, M, "boule_vert")
        boule((0.1, -0.33, 0.1), 0.072, M, "boule_rouge")
        boule((0.62, 0.08, 0.1), 0.055, M, "boule_rouge")
        guirlande([(0.86, 0.04, 0.12), (0.62, -0.06, 0.13), (0.4, -0.1, 0.13), (0.2, -0.26, 0.12), (0.08, -0.56, 0.1)], M, n_amp=11)
    elif nom == "neige":
        scene((1600, 1000), 1.6, echantillons)
        bpy.context.scene.view_settings.exposure = 0.35
        congere(M)
    json.dump([(round(x, 4), round(y, 4)) for (x, y) in AMPOULES] if nom != "hd" else [(round(-x, 4), round(y, 4)) for (x, y) in AMPOULES],
              open(os.path.join(SORTIE, f"noel_{nom}_ampoules.json"), "w"))
    bpy.context.scene.render.filepath = os.path.join(SORTIE, f"noel_{nom}.png")
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, f"decor_noel_{nom}.blend"), compress=True)
    print("rendu", nom)


if __name__ == "__main__":
    coin(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 64)
