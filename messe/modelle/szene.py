"""3D-Modelle für die Messe-Version, gebaut mit den Blender-Hilfen der medien-werkstatt (mw).
Maße in Metern des Spiels: Kachel 1,6 · Wandhöhe 0,8. Die Wand liegt bei y = +0,8, vorn ist -y, Ursprung = Kachelmitte am Boden.
Figuren und Tiere schauen nach -y, Fahrzeuge fahren nach +x. Materialien „F_…“ färbt das Spiel je Exemplar ein.
Bauen: ./bauen.sh  (schreibt ../modelle.js)"""
import math

import bmesh
import bpy
import mw
from mathutils import Matrix, Vector

WAND = 0.8


def glattfarbe(name, hexwert, rau=0.5, metall=0.0, leuchten=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = mw.farbe(hexwert)
    b.inputs["Roughness"].default_value = rau
    b.inputs["Metallic"].default_value = metall
    if leuchten:
        b.inputs["Emission Color"].default_value = mw.farbe(hexwert)
        b.inputs["Emission Strength"].default_value = leuchten
    return m


MESSING = mw.material("messing", alter=0.15, kachel=0.5, aufloesung=512)
KUPFER = mw.material("kupfer", alter=0.2, kachel=0.5, aufloesung=512)
WEISS = mw.material("emaille", farbe="#f4f1ea", alter=0.0, kachel=1.0, aufloesung=512)
STOFF = mw.material("stoff", farbe="#1f5a72", alter=0.05, kachel=0.45, aufloesung=512)
DECKE = mw.material("stoff", farbe="#e8b04a", alter=0.05, kachel=0.35, aufloesung=512)
HOLZ = mw.material("nussbaum", alter=0.1, kachel=0.8, aufloesung=512)
NAHT = glattfarbe("Naht", "#174656", 0.8)
CREME = glattfarbe("Creme", "#f1e6d2", 0.85)
ORANGE = glattfarbe("Orange", "#ff7a1a", 0.45)
ROT = glattfarbe("Rot", "#cf3a2b", 0.3)
BLAU = glattfarbe("Blau", "#2f6fb0", 0.35)
DUNKEL = glattfarbe("Dunkel", "#23292c", 0.5)
GRAU = glattfarbe("Grau", "#a9b1b3", 0.45)
TUERKIS = glattfarbe("Tuerkis", "#17a59b", 0.35)
KUNSTSTOFF = glattfarbe("Kunststoff", "#fbfaf6", 0.35)
CHROM = glattfarbe("Chrom", "#d5dadc", 0.18, 1.0)
LCD = glattfarbe("LCD", "#9fe0b0", 0.3, 0.0, 0.6)


def neu(name, bm, material, winkel=35):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    mw.material_geben(ob, material)
    mw.glatt(ob, winkel)
    return ob


def kiste(mass, ort, material, rund=0.02, stufen=3, drehung=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=mass, verts=bm.verts)
    rund = min(rund, min(mass) * 0.49)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=rund, segments=stufen, profile=0.5, affect="EDGES")
    if drehung:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=drehung, verts=bm.verts)
    bmesh.ops.translate(bm, vec=ort, verts=bm.verts)
    return neu("kiste", bm, material)


def drehteil(profil, ort, material, achse="z", seiten=32, winkel=35):
    """Drehkörper aus (Radius, Höhe). achse: Richtung der Höhe (z, x, vorn = -y)."""
    bm = bmesh.new()
    ringe = []
    for r, h in profil:
        if r <= 0:
            ringe.append([bm.verts.new((0, 0, h))])
        else:
            ringe.append([bm.verts.new((r * math.cos(2 * math.pi * i / seiten), r * math.sin(2 * math.pi * i / seiten), h))
                          for i in range(seiten)])
    for a, b in zip(ringe, ringe[1:]):
        for i in range(seiten):
            j = (i + 1) % seiten
            v = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
            v = list(dict.fromkeys(v))
            if len(v) >= 3:
                bm.faces.new(v)
    dreh = {"z": Matrix.Identity(3), "x": Matrix.Rotation(math.pi / 2, 3, "Y"), "vorn": Matrix.Rotation(math.pi / 2, 3, "X")}[achse]
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=dreh, verts=bm.verts)
    bmesh.ops.translate(bm, vec=ort, verts=bm.verts)
    return neu("dreh", bm, material, winkel)


def rohr(punkte, r, material, seiten=14, bogen=0.07):
    """Rohr durch die Punkte, Ecken als Bogen."""
    pts = [Vector(p) for p in punkte]
    weg = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, w = (a - b).normalized(), (c - b).normalized()
        p0, p1 = b + u * bogen, b + w * bogen
        weg += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1 for t in [i / 6 for i in range(7)]]
    weg.append(pts[-1])
    bm = bmesh.new()
    ringe = []
    n = None
    for i, p in enumerate(weg):
        t = (weg[min(i + 1, len(weg) - 1)] - weg[max(i - 1, 0)]).normalized()
        n = t.orthogonal().normalized() if n is None else (n - t * n.dot(t)).normalized()
        q = t.cross(n)
        ringe.append([bm.verts.new(p + r * (n * math.cos(2 * math.pi * k / seiten) + q * math.sin(2 * math.pi * k / seiten)))
                      for k in range(seiten)])
    for a, b in zip(ringe, ringe[1:]):
        for k in range(seiten):
            bm.faces.new((a[k], a[(k + 1) % seiten], b[(k + 1) % seiten], b[k]))
    bm.faces.new(ringe[0])
    bm.faces.new(ringe[-1])
    return neu("rohr", bm, material)


def polster(mass, ort, material, bauch=0.05, rund=0.09, drehung=None, zipfel=0.0):
    """Weiches Kissen: runde Kanten, Flächen nach außen gewölbt. zipfel zieht die Ecken etwas aus (Sofakissen)."""
    n = 9 if max(mass) > 0.4 else 5
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=n, use_grid_fill=True)
    h = Vector(mass) / 2
    rr = min(rund, min(h) * 0.98)
    for v in bm.verts:
        c = v.co.copy()
        kern = Vector([max(-(h[i] - rr), min(h[i] - rr, c[i] * h[i])) for i in range(3)])
        aussen = Vector([c[i] * h[i] for i in range(3)]) - kern
        p = kern + (aussen.normalized() * rr if aussen.length > 1e-6 else aussen)
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            if abs(c[i]) > 0.999:
                p[i] += math.copysign(bauch * (1 - c[j] ** 2) * (1 - c[k] ** 2), c[i])
        if zipfel:
            e = abs(c[0] * c[2]) ** 4
            p[0] *= 1 + zipfel * e
            p[2] *= 1 + zipfel * e
            p[1] *= 1 - 0.75 * max(abs(c[0]), abs(c[2])) ** 3
        v.co = p
    if drehung:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=drehung, verts=bm.verts)
    bmesh.ops.translate(bm, vec=ort, verts=bm.verts)
    return neu("polster", bm, material, 80)


def fertig(name, teile, versatz=(0, 0, 0)):
    """Alle Teile zu einem Körper verbinden; versatz wird neuer Ursprung."""
    bpy.ops.object.select_all(action="DESELECT")
    for t in teile:
        t.select_set(True)
    bpy.context.view_layer.objects.active = teile[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = name
    ob.data.transform(Matrix.Translation(-Vector(versatz)))
    return ob


# ------------------------------------------------------------ Wasserzähler (Zifferblatt und Glas setzt das Spiel davor)
def wasserzaehler():
    y, z = WAND - 0.17, 0.5
    t = []
    for s in (-1, 1):
        t.append(rohr([(s * 0.46, y, 0.0), (s * 0.46, y, z), (s * 0.2, y, z)], 0.038, KUPFER))
        t.append(drehteil([(0, 0), (0.075, 0), (0.075, 0.012), (0.05, 0.03), (0, 0.03)], (s * 0.46, y, 0.0), CHROM))
        # Überwurfmutter (Sechskant) und Muffe
        t.append(drehteil([(0, -0.035), (0.062, -0.035), (0.07, -0.026), (0.07, 0.026), (0.062, 0.035), (0, 0.035)],
                          (s * 0.215, y, z), MESSING, "x", 6, 20))
        t.append(drehteil([(0, -0.045), (0.045, -0.045), (0.052, -0.038), (0.052, 0.038), (0.045, 0.045), (0, 0.045)],
                          (s * 0.3, y, z), MESSING, "x", 24))
        # Absperrventil mit Handrad
        t.append(kiste((0.09, 0.1, 0.12), (s * 0.46, y, 0.25), MESSING, 0.025))
        t.append(drehteil([(0, 0), (0.02, 0), (0.02, 0.1), (0, 0.1)], (s * 0.46, y - 0.04, 0.25), CHROM, "vorn", 12))
        farbe = ROT if s > 0 else BLAU
        rad = [(0.052 + 0.014 * math.cos(a), 0.014 * math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(11)]]
        t.append(drehteil(rad, (s * 0.46, y - 0.14, 0.25), farbe, "vorn", 24, 60))
        for w in (0, math.pi / 2):
            t.append(kiste((0.1, 0.014, 0.018), (s * 0.46, y - 0.14, 0.25), farbe, 0.005, 2, Matrix.Rotation(w, 3, "Y")))
    # Gehäuse: bauchiges Messing, davor der Kranz
    t.append(drehteil([(0, -0.1), (0.1, -0.1), (0.15, -0.07), (0.178, -0.01), (0.178, 0.04), (0.165, 0.06), (0.165, 0.075),
                       (0.19, 0.08), (0.195, 0.09), (0.195, 0.125), (0.187, 0.135), (0.165, 0.135), (0.16, 0.12), (0, 0.12)],
                      (0, y, z), MESSING, "vorn", 48, 32))
    t.append(drehteil([(0.166, 0.13), (0.186, 0.13), (0.19, 0.138), (0.186, 0.15), (0.172, 0.15), (0.166, 0.14)],
                      (0, y, z), BLAU, "vorn", 48, 50))
    # Rippen am Kranz
    for i in range(24):
        a = 2 * math.pi * i / 24
        t.append(kiste((0.012, 0.03, 0.012), (0.195 * math.cos(a), y - 0.108, z + 0.195 * math.sin(a)), MESSING, 0.004, 1))
    # Plombe am Draht
    t.append(rohr([(0.15, y - 0.12, z - 0.12), (0.2, y - 0.13, z - 0.17), (0.2, y - 0.13, z - 0.22)], 0.005, CHROM, 6, 0.02))
    t.append(drehteil([(0, -0.012), (0.028, -0.012), (0.032, -0.006), (0.032, 0.006), (0.028, 0.012), (0, 0.012)],
                      (0.2, y - 0.13, z - 0.24), ROT, "vorn", 20))
    return fertig("wasserzaehler", t)


# ------------------------------------------------------------ Gliederheizkörper
def heizkoerper():
    n, teilung, y = 9, 0.122, WAND - 0.17
    t = []
    for i in range(n):
        x = (i - (n - 1) / 2) * teilung
        for tiefe in (-0.055, 0.055):
            t.append(kiste((0.07, 0.06, 0.56), (x, y + tiefe, 0.4), WEISS, 0.029, 3))
        for h in (0.155, 0.645):
            t.append(kiste((0.112, 0.18, 0.088), (x, y, h), WEISS, 0.04, 3))
    breit = n * teilung / 2
    for s in (-1, 1):
        t.append(kiste((0.04, 0.05, 0.13), (s * (breit - 0.18), y, 0.06), WEISS, 0.012, 2))
    # Vorlauf, Ventil, Thermostatkopf rechts oben; Rücklauf links unten
    t.append(rohr([(breit + 0.09, y, 0), (breit + 0.09, y, 0.645), (breit - 0.03, y, 0.645)], 0.022, KUPFER, 12, 0.05))
    t.append(rohr([(-breit - 0.07, y, 0), (-breit - 0.07, y, 0.155), (-breit + 0.03, y, 0.155)], 0.022, KUPFER, 12, 0.05))
    t.append(drehteil([(0, -0.04), (0.038, -0.04), (0.038, 0.04), (0, 0.04)], (breit + 0.09, y, 0.645), CHROM, "vorn", 6, 20))
    t.append(drehteil([(0, 0.035), (0.045, 0.035), (0.05, 0.045), (0.05, 0.06), (0.058, 0.065), (0.062, 0.13), (0.052, 0.155), (0, 0.16)],
                      (breit + 0.09, y, 0.645), KUNSTSTOFF, "vorn", 28))
    for i in range(14):
        a = 2 * math.pi * i / 14
        t.append(kiste((0.01, 0.06, 0.01), (breit + 0.09 + 0.06 * math.cos(a), y - 0.1, 0.645 + 0.06 * math.sin(a)), KUNSTSTOFF, 0.003, 1))
    t.append(kiste((0.014, 0.012, 0.04), (breit + 0.09, y - 0.16, 0.665), ROT, 0.004, 1))
    return fertig("heizkoerper", t)


def verteiler(name, gehaeuse, akzent):
    """Heizkostenverteiler; Ursprung = Mitte der Rückseite, sitzt vorn auf den Gliedern."""
    t = [kiste((0.15, 0.03, 0.27), (0, -0.015, 0), CHROM, 0.008, 2),
         kiste((0.135, 0.06, 0.25), (0, -0.05, 0), gehaeuse, 0.022, 4),
         kiste((0.1, 0.012, 0.064), (0, -0.08, 0.055), DUNKEL, 0.005, 2),
         kiste((0.084, 0.012, 0.046), (0, -0.083, 0.055), LCD, 0.003, 1),
         kiste((0.05, 0.012, 0.012), (0, -0.08, -0.075), akzent, 0.004, 2)]
    for i in range(3):
        t.append(kiste((0.08, 0.008, 0.006), (0, -0.08, -0.01 - i * 0.017), DUNKEL, 0.002, 1))
    return fertig(name, t)


# ------------------------------------------------------------ Zweisitzer über zwei Kacheln, Mitte = Ursprung
def sofa():
    b, t = 3.1, []
    vorn, hinten = -0.66, 0.72
    tief = hinten - vorn
    ym = (vorn + hinten) / 2
    for sx in (-1, 1):
        for yy in (vorn + 0.14, hinten - 0.14):
            t.append(drehteil([(0, 0), (0.028, 0), (0.045, 0.14), (0, 0.14)], (sx * (b / 2 - 0.2), yy, 0), HOLZ, "z", 14))
    t.append(kiste((b - 0.1, tief - 0.06, 0.06), (0, ym, 0.14), HOLZ, 0.015, 2))
    t.append(polster((b - 0.12, tief - 0.04, 0.2), (0, ym, 0.25), STOFF, 0.0, 0.05))
    t.append(polster((b - 0.1, 0.3, 0.62), (0, hinten - 0.15, 0.47), STOFF, 0.01, 0.11))
    for s in (-1, 1):
        t.append(polster((0.3, tief, 0.44), (s * (b / 2 - 0.15), ym, 0.38), STOFF, 0.015, 0.13))
        breite = (b - 0.6) / 2
        t.append(polster((breite - 0.015, 0.98, 0.21), (s * breite / 2, vorn + 0.47, 0.42), STOFF, 0.035, 0.075))
        t.append(polster((breite - 0.03, 0.26, 0.42), (s * breite / 2, hinten - 0.36, 0.68), STOFF, 0.05, 0.1,
                         Matrix.Rotation(math.radians(-10), 3, "X")))
        # Keder an der Vorderkante der Sitzpolster
        x0, x1 = s * 0.05, s * (breite - 0.05)
        t.append(rohr([(x0, vorn - 0.008, 0.49), (x1, vorn - 0.008, 0.49)], 0.009, NAHT, 8, 0.02))
        # Knopf im Rückenpolster
        t.append(drehteil([(0, 0), (0.03, 0), (0.026, 0.012), (0, 0.018)], (s * breite / 2, hinten - 0.53, 0.71), NAHT, "vorn", 14))
    kipp = Matrix.Rotation(math.radians(-22), 3, "X")
    t.append(polster((0.5, 0.2, 0.46), (-0.98, 0.1, 0.72), DECKE, 0.04, 0.09, Matrix.Rotation(math.radians(14), 3, "Z") @ kipp, 0.08))
    t.append(polster((0.42, 0.18, 0.38), (-0.6, 0.0, 0.67), CREME, 0.04, 0.08, Matrix.Rotation(math.radians(-12), 3, "Z") @ kipp, 0.08))
    # Decke über der rechten Lehne, mit Streifen
    x = b / 2 - 0.15
    t.append(polster((0.35, 0.5, 0.4), (x, -0.1, 0.425), CREME, 0.012, 0.13))
    for dy in (-0.17, -0.1, 0.17):
        t.append(polster((0.362, 0.035, 0.41), (x, -0.1 + dy, 0.427), ORANGE if dy != -0.1 else DECKE, 0.012, 0.13))
    return fertig("sofa2", t)


wasserzaehler()
heizkoerper()
verteiler("hkv_alt", GRAU, DUNKEL)
verteiler("hkv_neu", TUERKIS, ORANGE)
sofa()
# ============================================================ Ausbau: Figuren, Tiere, Fahrzeuge, Möbel, Garten
def F(name, hexwert, rau=0.6):
    return glattfarbe("F_" + name, hexwert, rau)


HEMD, AERMEL, HOSE, HAUT = F("hemd", "#17a59b", 0.75), F("aermel", "#128a82", 0.75), F("hose", "#1d3a46", 0.8), F("haut", "#f0c39d", 0.55)
HAAR, MUETZE, LACK = F("haar", "#6b4126", 0.7), F("muetze", "#ff7a1a", 0.6), F("lack", "#3f9a4f", 0.25)
FELL, FELL2 = F("fell", "#a8743f", 0.8), F("fell2", "#6e4a28", 0.8)
LAUB, LAUB2 = F("laub", "#4a8a45", 0.85), F("laub2", "#5fa552", 0.85)
GUMMI = glattfarbe("Gummi", "#1d2124", 0.75)
SCHUH = glattfarbe("Schuh", "#4a3527", 0.6)
AUGE = glattfarbe("Auge", "#ffffff", 0.15)
PUPILLE = glattfarbe("Pupille", "#2a1d16", 0.12)
WANGE = glattfarbe("Wange", "#ee9a86", 0.7)
MUND = glattfarbe("Mund", "#9a4436", 0.6)
REFLEX = glattfarbe("Reflex", "#eef4f2", 0.3)
SCHEIBE = glattfarbe("Scheibe", "#1b303a", 0.06, 0.3)
FGLAS = glattfarbe("Fensterglas", "#6d93a6", 0.07, 0.1)
LICHT = glattfarbe("Licht", "#fff4cf", 0.15, 0.0, 0.5)
STAMM = glattfarbe("Stamm", "#6f4c33", 0.9)
WASSER = glattfarbe("Wasser", "#62b2d2", 0.05)
TON = glattfarbe("Ton", "#c4693c", 0.8)
ERDE = glattfarbe("Erde", "#4a3527", 0.95)
EICHE = mw.material("eiche", alter=0.05, kachel=0.9, aufloesung=512)
BLATT = glattfarbe("Blatt", "#3f8a4c", 0.45)
BLUETE = glattfarbe("Bluete", "#e2506a", 0.6)
GELB = glattfarbe("Gelb", "#f2c24a", 0.6)
KORB = mw.material("stoff", farbe="#c9a26b", alter=0.1, kachel=0.3, aufloesung=512)


def form(ob, faktor=(1, 1, 1), ort=(0, 0, 0), drehung=None):
    """Körper nachträglich strecken, drehen, verschieben (um den Ursprung)."""
    m = Matrix.Diagonal((*faktor, 1))
    if drehung:
        m = drehung.to_4x4() @ m
    ob.data.transform(Matrix.Translation(ort) @ m)
    return ob


def kugel(r, ort, material, faktor=(1, 1, 1), seg=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg * 2 // 3), radius=r)
    return form(neu("kugel", bm, material, 80), faktor, ort)


def profil(punkte, breite, material, rund=0.06, stufen=3, winkel=35):
    """Umriss in der Seitenansicht (x, z), in y auf breite gezogen, Kanten rund."""
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, -breite / 2, z)) for x, z in punkte])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, breite, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=rund, segments=stufen, profile=0.5, affect="EDGES", clamp_overlap=True)
    return neu("profil", bm, material, winkel)


def rx(g):
    return Matrix.Rotation(math.radians(g), 3, "X")


def ry(g):
    return Matrix.Rotation(math.radians(g), 3, "Y")


def rz(g):
    return Matrix.Rotation(math.radians(g), 3, "Z")


# ------------------------------------------------------------ Figur in Teilen (Gelenke wie im Spiel)
def figur():
    # Bein, Ursprung = Hüfte
    t = [form(drehteil([(0, 0.05), (0.07, 0.045), (0.094, 0.0), (0.094, -0.1), (0.082, -0.2), (0.084, -0.33), (0.092, -0.345), (0.092, -0.37), (0, -0.37)],
                       (0, 0, 0), HOSE, "z", 18, 60), (1, 1.06, 1)),
         polster((0.155, 0.27, 0.125), (0, -0.04, -0.395), SCHUH, 0.012, 0.055),
         kiste((0.165, 0.285, 0.035), (0, -0.04, -0.443), GUMMI, 0.016, 2),
         kiste((0.07, 0.012, 0.01), (0, -0.115, -0.338), REFLEX, 0.004, 1, rx(35)),
         kiste((0.07, 0.012, 0.01), (0, -0.135, -0.352), REFLEX, 0.004, 1, rx(35))]
    fertig("figur_bein", t)
    # Arm, Ursprung = Schulter
    t = [drehteil([(0, 0.055), (0.05, 0.045), (0.078, 0.005), (0.078, -0.06), (0.068, -0.16), (0.066, -0.3), (0, -0.3)], (0, 0, 0), AERMEL, "z", 16, 70),
         drehteil([(0, -0.285), (0.072, -0.285), (0.077, -0.295), (0.077, -0.325), (0.072, -0.335), (0, -0.335)], (0, 0, 0), HEMD, "z", 16, 50),
         kugel(0.07, (0, 0, -0.395), HAUT, (0.9, 1.05, 1.1), 14),
         kugel(0.028, (0, -0.062, -0.37), HAUT, (0.9, 1, 1.5), 10)]
    fertig("figur_arm", t)
    # Rumpf
    rumpf = [(0, 0.43), (0.17, 0.43), (0.2, 0.46), (0.208, 0.56), (0.212, 0.68), (0.226, 0.8), (0.216, 0.88), (0.17, 0.945), (0.1, 0.975), (0, 0.98)]
    platt = (1, 0.72, 1)
    t = [form(drehteil(rumpf, (0, 0, 0), HEMD, "z", 28, 70), platt),
         form(drehteil([(0, 0.405), (0.19, 0.405), (0.206, 0.43), (0.212, 0.47), (0.2, 0.485), (0, 0.485)], (0, 0, 0), HOSE, "z", 28, 60), platt),
         drehteil([(0, 0.93), (0.085, 0.93), (0.078, 1.03), (0, 1.03)], (0, 0, 0), HAUT, "z", 16, 60)]
    ring = [(0.092 + 0.022 * math.cos(a), 0.972 + 0.024 * math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(11)]]
    t.append(form(drehteil(ring, (0, 0, 0), AERMEL, "z", 22, 70), (1, 0.95, 1)))
    t.append(kiste((0.014, 0.012, 0.36), (0, -0.158, 0.7), AERMEL, 0.004, 1, rx(3)))
    fertig("figur_rumpf", t)
    # Arbeitskleidung: Reflexstreifen, Tasche, Rückenschild, Gürtel
    def band(z0, z1, r0, r1, m):
        return form(drehteil([(r0 - 0.02, z0), (r0, z0), (r1, z1), (r1 - 0.02, z1)], (0, 0, 0), m, "z", 28, 30), platt)
    t = [band(0.575, 0.625, 0.2165, 0.217, REFLEX), band(0.735, 0.785, 0.2265, 0.2315, REFLEX),
         band(0.478, 0.512, 0.2125, 0.2125, DUNKEL),
         kiste((0.05, 0.02, 0.036), (0, -0.155, 0.495), MESSING, 0.006, 2),
         kiste((0.085, 0.014, 0.085), (0.1, -0.142, 0.84), ORANGE, 0.012, 2, rz(20) @ rx(-14)),
         kiste((0.2, 0.014, 0.1), (0, 0.164, 0.835), ORANGE, 0.012, 2, rx(6)),
         kiste((0.14, 0.012, 0.02), (0, 0.171, 0.835), REFLEX, 0.004, 1, rx(6))]
    for s in (-1, 1):
        t.append(rohr([(s * 0.13, -0.15, 0.78), (s * 0.135, -0.13, 0.93), (s * 0.13, 0.0, 0.968), (s * 0.135, 0.12, 0.93), (s * 0.13, 0.155, 0.78)], 0.013, REFLEX, 8, 0.05))
    fertig("figur_weste", t)
    # Kopf mit Gesicht
    kz = 1.2
    t = [kugel(0.232, (0, 0, kz), HAUT, (1, 0.95, 0.98), 28), kugel(0.1, (0, -0.06, kz - 0.125), HAUT, (1.35, 1.25, 0.8), 16),
         kugel(0.036, (0, -0.228, kz - 0.025), HAUT, (1, 0.9, 0.85), 14)]
    for s in (-1, 1):
        t += [kugel(0.048, (s * 0.228, 0.015, kz - 0.01), HAUT, (0.5, 0.8, 1.1), 14),
              kugel(0.05, (s * 0.083, -0.192, kz + 0.015), AUGE, (0.92, 0.5, 1.2), 16),
              kugel(0.031, (s * 0.079, -0.213, kz + 0.012), PUPILLE, (0.95, 0.42, 1.2), 14),
              kugel(0.01, (s * 0.079 + 0.011, -0.2275, kz + 0.03), AUGE, (1, 0.5, 1), 8),
              kugel(0.036, (s * 0.135, -0.176, kz - 0.055), WANGE, (1, 0.4, 0.7), 12),
              rohr([(s * 0.045, -0.212, kz + 0.09), (s * 0.085, -0.206, kz + 0.103), (s * 0.128, -0.182, kz + 0.087)], 0.011, HAAR, 8, 0.02)]
    t.append(rohr([(-0.06, -0.2, kz - 0.085), (-0.025, -0.217, kz - 0.108), (0.025, -0.217, kz - 0.108), (0.06, -0.2, kz - 0.085)], 0.009, MUND, 8, 0.016))
    fertig("figur_kopf", t)

    def haarkappe(r=0.25):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=r)
        g = list(bm.verts) + list(bm.edges) + list(bm.faces)
        schnitt = bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, -0.07, 0.07), plane_no=(0, -0.72, -0.69), clear_outer=True)
        kanten = [e for e in schnitt["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        bmesh.ops.edgeloop_fill(bm, edges=kanten)
        return form(neu("haar", bm, HAAR, 60), (1, 0.98, 1), (0, 0.012, kz + 0.012))
    locken = [(-0.13, -0.13, 0.17, 0.07), (-0.05, -0.165, 0.185, 0.075), (0.045, -0.165, 0.19, 0.075), (0.13, -0.12, 0.175, 0.07)]
    fertig("figur_haar", [haarkappe()] + [kugel(r, (x, y, kz + z), HAAR, (1.1, 0.8, 0.75), 14) for x, y, z, r in locken])
    fertig("figur_dutt", [kugel(0.1, (0, 0.13, kz + 0.23), HAAR, (1, 1, 0.92), 18),
                          form(drehteil([(0.05, -0.02), (0.07, -0.02), (0.075, 0), (0.07, 0.02), (0.05, 0.02)], (0, 0, 0), ORANGE, "z", 18), ort=(0, 0.1, kz + 0.17), drehung=rx(-30))])
    # Schirmmütze, darunter Haaransatz
    kuppel = [(0, 0.205), (0.06, 0.2), (0.13, 0.178), (0.2, 0.128), (0.238, 0.06), (0.246, 0.01), (0.246, -0.02), (0.235, -0.025), (0, -0.025)]
    t = [haarkappe(0.24), form(drehteil(kuppel, (0, 0, 0), MUETZE, "z", 28, 60), (1, 1.0, 1), (0, 0.03, kz + 0.128), rx(-12)),
         form(drehteil([(0.24, -0.03), (0.251, -0.03), (0.253, 0.005), (0.242, 0.005)], (0, 0, 0), AERMEL, "z", 28, 40), ort=(0, 0.03, kz + 0.128), drehung=rx(-12)),
         kugel(0.022, (0, 0.072, kz + 0.332), MUETZE, (1, 1, 0.6), 12)]
    schirm = polster((0.34, 0.2, 0.034), (0, 0, 0), MUETZE, 0.0, 0.016)
    for v in schirm.data.vertices:  # vorn rund, zu den Seiten nach unten gebogen
        x, y, z = v.co
        v.co = (x * (1 - 0.45 * max(0, -y / 0.1) ** 2 * 0.8), y, z - 1.1 * x * x)
    t.append(form(schirm, ort=(0, -0.285, kz + 0.185), drehung=rx(-16)))
    t.append(kiste((0.12, 0.014, 0.06), (0, -0.185, kz + 0.245), REFLEX, 0.01, 2, rx(-38)))
    fertig("figur_muetze", t)
    # Werkzeugkasten, Ursprung = Handgriff
    t = [kiste((0.15, 0.34, 0.15), (0, 0, -0.17), ROT, 0.018, 3), kiste((0.158, 0.348, 0.045), (0, 0, -0.105), ROT, 0.014, 2),
         kiste((0.154, 0.344, 0.008), (0, 0, -0.132), DUNKEL, 0.002, 1),
         rohr([(0, -0.09, -0.09), (0, -0.09, -0.005), (0, 0.09, -0.005), (0, 0.09, -0.09)], 0.013, DUNKEL, 8, 0.03)]
    for s in (-1, 1):
        for y in (-0.1, 0.1):
            t.append(kiste((0.014, 0.035, 0.05), (s * 0.08, y, -0.13), CHROM, 0.004, 1))
    fertig("werkzeugkasten", t)


# ------------------------------------------------------------ Hund Bruno
def hund():
    t = [kugel(0.19, (0, -0.13, 0.4), FELL, (0.88, 1.15, 0.92), 22), kugel(0.17, (0, 0.13, 0.4), FELL, (0.88, 1.2, 0.88), 20),
         kugel(0.13, (0, -0.22, 0.35), CREME, (0.85, 0.95, 1.05), 16),
         kugel(0.12, (0, -0.3, 0.52), FELL, (0.85, 1, 1.2), 16),
         kugel(0.165, (0, -0.4, 0.665), FELL, (0.98, 0.95, 0.92), 22),
         kugel(0.09, (0, -0.53, 0.62), CREME, (0.95, 1.15, 0.78), 16),
         kugel(0.036, (0, -0.63, 0.655), PUPILLE, (1.2, 0.8, 0.85), 12),
         kiste((0.05, 0.07, 0.014), (0, -0.585, 0.548), BLUETE, 0.006, 2, rx(25)),
         form(drehteil([(0.115, -0.022), (0.132, -0.02), (0.132, 0.02), (0.115, 0.022)], (0, 0, 0), ROT, "z", 22), ort=(0, -0.315, 0.535), drehung=rx(38)),
         drehteil([(0, 0), (0.03, 0), (0.03, 0.01), (0, 0.01)], (0, -0.435, 0.47), MESSING, "vorn", 14)]
    for s in (-1, 1):
        t += [kugel(0.028, (s * 0.068, -0.535, 0.715), PUPILLE, (0.9, 0.6, 1.1), 12), kugel(0.008, (s * 0.068 + 0.008, -0.55, 0.727), AUGE, seg=8),
              polster((0.055, 0.115, 0.2), (s * 0.165, -0.385, 0.66), FELL2, 0.008, 0.026, rz(s * 8) @ ry(s * -16))]
    fertig("hund_koerper", t)
    t = [drehteil([(0, 0.05), (0.05, 0.045), (0.066, 0), (0.052, -0.1), (0.044, -0.2), (0, -0.2)], (0, 0, 0), FELL, "z", 14, 70),
         polster((0.1, 0.14, 0.07), (0, -0.018, -0.222), CREME, 0.004, 0.032)]
    fertig("hund_bein", t)
    fertig("hund_schwanz", [rohr([(0, -0.03, 0), (0, 0.13, 0.03), (0, 0.22, 0.15)], 0.032, FELL, 10, 0.07), kugel(0.045, (0, 0.225, 0.165), CREME, (0.9, 0.9, 1.3), 12)])


# ------------------------------------------------------------ Fahrzeuge
def rad():
    """Radius 1 (das Spiel streckt), Breite 0,26, Außenseite nach -y."""
    t = [drehteil([(0.62, -0.12), (0.9, -0.13), (0.98, -0.1), (1.0, -0.05), (1.0, 0.05), (0.98, 0.1), (0.9, 0.13), (0.62, 0.12)], (0, 0, 0), GUMMI, "vorn", 28, 40),
         drehteil([(0, 0.02), (0.52, 0.02), (0.56, 0.1), (0.62, 0.125), (0.66, 0.12), (0.64, -0.1), (0, -0.1)], (0, 0, 0), CHROM, "vorn", 28, 30),
         drehteil([(0, 0.0), (0.17, 0.0), (0.17, 0.1), (0.12, 0.12), (0, 0.12)], (0, 0, 0), CHROM, "vorn", 16)]
    for i in range(5):
        a = 72 * i
        t.append(kiste((0.15, 0.07, 0.5), tuple(ry(a) @ Vector((0, -0.05, 0.34))), CHROM, 0.03, 2, ry(a)))
        t.append(drehteil([(0, 0), (0.12, 0), (0, 0.004)], tuple(ry(a + 36) @ Vector((0, -0.022, 0.36))), DUNKEL, "vorn", 10))
    fertig("rad", t)


def radkasten(x, r, halb):
    return [drehteil([(0, -0.02), (r, -0.02), (r, 0.004), (0, 0.004)], (x, s * halb, r * 0.92), GUMMI, "vorn", 24) for s in (-1, 1)]


def transporter():
    G = LACK
    t = [profil([(-1.84, 0.34), (-1.86, 1.0), (-1.8, 1.68), (0.86, 1.7), (1.06, 1.63), (1.52, 1.12), (2.04, 0.96), (2.16, 0.78), (2.17, 0.34)], 1.45, G, 0.075, 4),
         profil([(-1.88, 0.24), (-1.88, 0.44), (2.24, 0.44), (2.22, 0.24)], 1.5, DUNKEL, 0.05, 2),
         profil([(-1.7, 0.45), (-1.7, 0.52), (2.0, 0.52), (2.0, 0.45)], 1.475, REFLEX, 0.01, 1)]
    a = math.degrees(math.atan2(0.51, 0.46))
    t.append(kiste((0.6, 1.24, 0.03), (1.3, 0, 1.39), SCHEIBE, 0.012, 2, ry(a)))  # Frontscheibe
    t.append(profil([(1.0, 1.14), (1.0, 1.5), (1.1, 1.5), (1.42, 1.14)], 1.465, SCHEIBE, 0.02, 2))
    for s in (-1, 1):
        y = s * 0.735
        t += [kiste((0.012, 0.012, 0.95), (0.97, s * 0.726, 1.02), DUNKEL, 0.002, 1), kiste((0.012, 0.012, 0.6), (1.56, s * 0.722, 0.78), DUNKEL, 0.002, 1),
              kiste((0.13, 0.03, 0.035), (1.09, y, 1.03), CHROM, 0.012, 2), kiste((0.1, 0.1, 0.2), (1.5, s * 0.84, 1.24), DUNKEL, 0.035, 3),
              kiste((0.07, 0.14, 0.03), (1.48, s * 0.77, 1.17), DUNKEL, 0.01, 1),
              kiste((0.09, 0.3, 0.17), (2.12, s * 0.52, 0.76), LICHT, 0.035, 3), kiste((0.05, 0.09, 0.15), (2.13, s * 0.7, 0.75), ORANGE, 0.02, 2),
              kiste((2.7, 0.045, 0.045), (-0.35, s * 0.6, 1.79), CHROM, 0.015, 2)]
        for x in (-1.5, -0.35, 0.8):
            t.append(kiste((0.05, 0.045, 0.1), (x, s * 0.6, 1.735), DUNKEL, 0.01, 1))
        t += [kiste((0.014, 0.64, 0.42), (-1.868, s * 0.345, 1.33), SCHEIBE, 0.006, 1, ry(4))]
    for z in (0.66, 0.73, 0.8):
        t.append(kiste((0.05, 0.62, 0.028), (2.155, 0, z), DUNKEL, 0.01, 1))
    t += [kiste((0.02, 0.4, 0.1), (2.25, 0, 0.36), REFLEX, 0.006, 1), kiste((0.02, 0.4, 0.1), (-1.9, 0, 0.5), REFLEX, 0.006, 1),
          kiste((0.014, 0.012, 1.1), (-1.872, 0, 1.05), DUNKEL, 0.002, 1), kiste((0.2, 0.5, 0.09), (0.78, 0, 1.75), ORANGE, 0.04, 3)]
    t += radkasten(-1.2, 0.41, 0.728) + radkasten(1.4, 0.41, 0.728)
    fertig("transporter", t)
    t = []  # Leiter und Kupferrohre auf dem Träger
    for y in (-0.42, -0.08):
        t.append(kiste((2.7, 0.035, 0.07), (-0.35, y, 1.86), CHROM, 0.01, 2))
    for i in range(10):
        t.append(drehteil([(0, -0.17), (0.018, -0.17), (0.018, 0.17), (0, 0.17)], (-1.55 + i * 0.27, -0.25, 1.86), CHROM, "vorn", 8))
    for i, r in enumerate((0.05, 0.05, 0.035, 0.035)):
        t.append(drehteil([(r * 0.7, -1.25), (r, -1.25), (r, 1.25), (r * 0.7, 1.25)], (-0.35, 0.16 + i * 0.105, 1.815 + r), KUPFER if i < 2 else REFLEX, "x", 14))
    for x in (-1.3, -0.35, 0.6):
        t.append(kiste((0.05, 1.24, 0.03), (x, 0, 1.81), DUNKEL, 0.01, 1))
    fertig("dachlast", t)


def auto():
    t = [profil([(-1.72, 0.32), (-1.77, 0.6), (-1.7, 0.9), (0.72, 0.94), (1.52, 0.83), (1.74, 0.66), (1.77, 0.32)], 1.62, LACK, 0.1, 4),
         profil([(-1.76, 0.24), (-1.79, 0.46), (1.8, 0.46), (1.77, 0.24)], 1.58, DUNKEL, 0.06, 2),
         profil([(-1.52, 0.88), (-1.2, 1.4), (0.12, 1.42), (0.84, 0.9)], 1.42, SCHEIBE, 0.07, 3),
         profil([(-1.24, 1.34), (-1.16, 1.46), (0.06, 1.48), (0.22, 1.36)], 1.4, LACK, 0.045, 3)]
    for s in (-1, 1):
        y = s * 0.7
        t += [kiste((0.075, 0.05, 0.54), (-0.42, y, 1.14), LACK, 0.02, 2, rx(s * 3)), kiste((0.075, 0.06, 0.82), (0.5, s * 0.685, 1.16), LACK, 0.02, 2, ry(-54)),
              kiste((0.09, 0.06, 0.62), (-1.35, s * 0.685, 1.14), LACK, 0.02, 2, ry(32)),
              kiste((0.012, 0.012, 0.42), (0.52, s * 0.808, 0.7), DUNKEL, 0.002, 1), kiste((0.012, 0.012, 0.42), (-0.42, s * 0.808, 0.7), DUNKEL, 0.002, 1),
              kiste((0.14, 0.028, 0.03), (-0.22, s * 0.815, 0.82), CHROM, 0.01, 2), kiste((0.14, 0.028, 0.03), (-1.02, s * 0.815, 0.82), CHROM, 0.01, 2),
              kiste((0.1, 0.14, 0.11), (0.56, s * 0.86, 1.0), LACK, 0.035, 3),
              kiste((0.12, 0.34, 0.14), (1.68, s * 0.56, 0.68), LICHT, 0.045, 3)]
    t += [kiste((0.04, 0.6, 0.08), (1.755, 0, 0.64), DUNKEL, 0.015, 2), kiste((0.02, 0.4, 0.1), (1.805, 0, 0.38), REFLEX, 0.006, 1),
          kiste((0.02, 0.4, 0.1), (-1.79, 0, 0.56), REFLEX, 0.006, 1)]
    t += radkasten(-1.12, 0.42, 0.812) + radkasten(1.12, 0.42, 0.812)
    fertig("auto", t)


# ------------------------------------------------------------ Möbel
def stuhl(teile, ort, grad):
    """Stuhl, Lehne zeigt nach +y vor der Drehung."""
    d = rz(grad)
    st = [polster((0.46, 0.44, 0.07), (0, 0, 0.44), STOFF, 0.015, 0.03), kiste((0.46, 0.44, 0.035), (0, 0, 0.39), HOLZ, 0.012, 2)]
    for x in (-1, 1):
        st.append(rohr([(x * 0.19, 0.2, 0), (x * 0.19, 0.2, 0.45), (x * 0.18, 0.25, 0.9)], 0.02, HOLZ, 8, 0.08))
        st.append(drehteil([(0, 0), (0.014, 0), (0.022, 0.39), (0, 0.39)], (x * 0.19, -0.17, 0), HOLZ, "z", 10))
    for z in (0.62, 0.74, 0.86):
        st.append(kiste((0.38, 0.022, 0.06), (0, 0.215 + (z - 0.45) * 0.11, z), HOLZ, 0.01, 2))
    for o in st:
        form(o, ort=ort, drehung=d)
    teile += st


def esstisch():
    """Vier Kacheln (3,2 × 3,2), Ursprung = Mitte."""
    t = [drehteil([(0, 0.62), (1.06, 0.62), (1.13, 0.64), (1.15, 0.665), (1.13, 0.69), (1.1, 0.7), (0, 0.7)], (0, 0, 0), HOLZ, "z", 56, 40),
         drehteil([(0, 0), (0.5, 0), (0.48, 0.05), (0.2, 0.1), (0.13, 0.25), (0.13, 0.45), (0.26, 0.62), (0, 0.62)], (0, 0, 0), HOLZ, "z", 28, 45)]
    for i in range(6):
        w = 60 * i + 30
        stuhl(t, tuple(rz(w) @ Vector((0, 1.2, 0))), w)
        if i in (0, 2, 3, 5):  # Gedecke
            p = rz(w) @ Vector((0, 0.8, 0.7))
            t += [drehteil([(0, 0), (0.1, 0), (0.17, 0.022), (0.175, 0.028), (0.1, 0.014), (0, 0.012)], tuple(p), WEISS, "z", 26, 50),
                  drehteil([(0, 0), (0.035, 0), (0.048, 0.1), (0.042, 0.1), (0.03, 0.012), (0, 0.012)], tuple(rz(w + 20) @ Vector((0, 0.62, 0.7))), BLAU, "z", 16, 50)]
    # Läufer, Obstschale, Vase
    t += [kiste((0.42, 1.5, 0.008), (0, 0, 0.703), CREME, 0.003, 1, rz(20)),
          drehteil([(0, 0), (0.1, 0), (0.2, 0.07), (0.24, 0.12), (0.225, 0.12), (0.18, 0.075), (0.08, 0.02), (0, 0.02)], (0.02, -0.1, 0.705), MESSING, "z", 28, 50)]
    for x, y, z, m in ((-0.06, -0.14, 0.78, ROT), (0.1, -0.1, 0.785, ORANGE), (0.0, 0.0, 0.785, GELB), (0.03, -0.08, 0.86, ROT), (0.08, -0.2, 0.78, BLATT)):
        t.append(kugel(0.068, (x, y, z), m, seg=14))
    vx, vy = -0.18, 0.32
    t.append(drehteil([(0, 0), (0.05, 0), (0.075, 0.06), (0.06, 0.13), (0.03, 0.18), (0.04, 0.21), (0, 0.2)], (vx, vy, 0.705), TUERKIS, "z", 18, 60))
    for i in range(6):
        a = i * 1.05
        k = (vx + 0.09 * math.cos(a), vy + 0.09 * math.sin(a), 1.06 + 0.04 * (i % 3))
        t += [rohr([(vx, vy, 0.88), (vx + 0.03 * math.cos(a), vy + 0.03 * math.sin(a), 0.98), k], 0.006, BLATT, 5, 0.02), kugel(0.045, k, (BLUETE, GELB, CREME)[i % 3], (1, 1, 0.7), 10)]
    fertig("esstisch", t)


def badewanne():
    """Freistehende Wanne mit Armatur, Matte und Hocker mit Handtuch; Wand bei y = +0,8."""
    t = []
    w = drehteil([(0, 0.06), (0.4, 0.06), (0.52, 0.12), (0.6, 0.3), (0.64, 0.52), (0.68, 0.55), (0.67, 0.58), (0.62, 0.575), (0.58, 0.5), (0.54, 0.3), (0.4, 0.17), (0, 0.16)], (0, 0, 0), WEISS, "z", 44, 60)
    t.append(form(w, (1.13, 0.72, 1), (0, 0.2, 0)))
    t.append(form(drehteil([(0, 0.44), (0.57, 0.44), (0, 0.446)], (0, 0, 0), WASSER, "z", 40), (1.13, 0.72, 1), (0, 0.2, 0)))
    for i, (x, y, r) in enumerate(((-0.42, 0.24, 0.07), (-0.34, 0.12, 0.09), (-0.28, 0.3, 0.08), (-0.2, 0.18, 0.06), (-0.46, 0.1, 0.05), (-0.18, 0.02, 0.05), (-0.36, 0.38, 0.055))):
        t.append(kugel(r, (x, y, 0.45), KUNSTSTOFF, (1, 1, 0.7), 12))
    for sx in (-1, 1):
        for sy in (-1, 1):
            t.append(drehteil([(0, 0), (0.035, 0), (0.05, 0.05), (0.03, 0.12), (0, 0.12)], (sx * 0.4, 0.2 + sy * 0.24, 0), MESSING, "z", 12))
    t += [rohr([(0.45, 0.74, 0), (0.45, 0.74, 0.86), (0.45, 0.45, 0.86), (0.45, 0.45, 0.76)], 0.022, MESSING, 12, 0.08),
          drehteil([(0, -0.09), (0.03, -0.09), (0.03, 0.09), (0, 0.09)], (0.45, 0.74, 0.68), MESSING, "x", 12)]
    t.append(polster((0.95, 0.42, 0.03), (0, -0.56, 0.015), DECKE, 0.004, 0.014))
    t.append(kugel(0.05, (-0.12, 0.3, 0.485), GELB, (1, 1.2, 0.8), 12))  # Badeente
    t += [kugel(0.034, (-0.12, 0.27, 0.54), GELB, seg=10), kugel(0.013, (-0.12, 0.235, 0.538), ORANGE, (1.2, 1.2, 0.6), 8)]
    fertig("badewanne", t)


def waschmaschine():
    y = 0.34
    t = [kiste((0.92, 0.86, 0.94), (0, y, 0.5), KUNSTSTOFF, 0.045, 4), kiste((0.94, 0.88, 0.04), (0, y, 0.975), KUNSTSTOFF, 0.015, 2),
         kiste((0.86, 0.02, 0.15), (0, y - 0.432, 0.865), GRAU, 0.012, 2), kiste((0.22, 0.02, 0.09), (-0.28, y - 0.44, 0.865), KUNSTSTOFF, 0.01, 2),
         kiste((0.2, 0.02, 0.07), (0.28, y - 0.44, 0.865), LCD, 0.008, 1), drehteil([(0, 0), (0.055, 0), (0.048, 0.04), (0, 0.045)], (0.03, y - 0.435, 0.865), CHROM, "vorn", 20),
         drehteil([(0.2, 0), (0.3, 0), (0.31, 0.02), (0.28, 0.05), (0.23, 0.055), (0.2, 0.03)], (0, y - 0.428, 0.45), CHROM, "vorn", 36, 40),
         drehteil([(0.225, 0.02), (0.17, 0.055), (0.09, 0.075), (0, 0.08)], (0, y - 0.428, 0.45), SCHEIBE, "vorn", 30, 80), kiste((0.04, 0.05, 0.12), (0.285, y - 0.47, 0.45), GRAU, 0.012, 2)]
    # Wäschekorb obenauf, Waschmittel
    t.append(form(drehteil([(0, 0), (0.22, 0), (0.29, 0.22), (0.3, 0.24), (0.275, 0.24), (0.21, 0.02), (0, 0.02)], (0, 0, 0), KORB, "z", 30, 50), (1, 0.85, 1), (-0.12, y + 0.05, 0.995)))
    for x, yy, z, m in ((-0.22, 0.0, 1.2, BLAU), (-0.03, 0.08, 1.22, CREME), (-0.12, -0.08, 1.23, DECKE), (-0.1, 0.12, 1.25, ROT)):
        t.append(polster((0.24, 0.2, 0.12), (x, y + 0.03 + yy, z), m, 0.02, 0.05, rz(x * 300) @ rx(12)))
    t += [kiste((0.13, 0.09, 0.24), (0.32, y + 0.12, 1.11), TUERKIS, 0.025, 3), drehteil([(0, 0), (0.03, 0), (0.03, 0.05), (0, 0.05)], (0.32, y + 0.12, 1.23), ORANGE, "z", 14)]
    fertig("waschmaschine", t)


def schrank():
    y, b, h = 0.5, 1.42, 1.2
    t = [kiste((b, 0.56, h - 0.12), (0, y, 0.12 + (h - 0.12) / 2), EICHE, 0.018, 2), kiste((b + 0.06, 0.6, 0.05), (0, y - 0.01, h + 0.015), EICHE, 0.015, 2)]
    for sx in (-1, 1):
        for yy in (y - 0.2, y + 0.2):
            t.append(drehteil([(0, 0), (0.024, 0), (0.036, 0.13), (0, 0.13)], (sx * (b / 2 - 0.1), yy, 0), HOLZ, "z", 10))
        t += [kiste((b / 2 - 0.035, 0.025, h - 0.2), (sx * b / 4, y - 0.285, 0.12 + (h - 0.12) / 2), KUNSTSTOFF, 0.01, 2),
              kiste((b / 2 - 0.17, 0.02, h - 0.38), (sx * b / 4, y - 0.296, 0.12 + (h - 0.12) / 2), CREME, 0.008, 2),
              drehteil([(0, 0), (0.012, 0), (0.026, 0.03), (0.02, 0.045), (0, 0.05)], (sx * 0.06, y - 0.298, 0.68), MESSING, "vorn", 14)]
    for i, m in enumerate((CREME, TUERKIS, DECKE)):
        t.append(polster((0.42, 0.34, 0.085), (-0.36, y, h + 0.085 + i * 0.08), m, 0.008, 0.035))
    t.append(form(drehteil([(0, 0), (0.16, 0), (0.19, 0.16), (0.17, 0.16), (0.14, 0.02), (0, 0.02)], (0, 0, 0), KORB, "z", 24, 50), (1.2, 0.8, 1), (0.34, y, h + 0.04)))
    fertig("schrank", t)


def blatt(laenge, breite, ort, grad_z, grad_kipp, material):
    """Gebogenes Blatt mit Mittelrippe, Stielansatz im Ursprung, zeigt nach +y."""
    bm = bmesh.new()
    n, reihen = 7, []
    for i in range(n + 1):
        s = i / n
        w = breite * math.sin(math.pi * min(1, s * 0.93 + 0.05)) ** 0.7 / 2
        z = 0.12 * laenge * math.sin(math.pi * s * 0.9) - 0.16 * laenge * s * s
        reihen.append([bm.verts.new((k * w, s * laenge, z + (0.18 * w if k else 0))) for k in (-1, -0.5, 0, 0.5, 1)])
    for a, b in zip(reihen, reihen[1:]):
        for k in range(4):
            bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
    oben = list(bm.faces)
    d = bmesh.ops.duplicate(bm, geom=oben)["geom"]
    f2 = [f for f in d if isinstance(f, bmesh.types.BMFace)]
    bmesh.ops.translate(bm, vec=(0, 0, -0.006), verts=[v for v in d if isinstance(v, bmesh.types.BMVert)])
    me = bpy.data.meshes.new("blatt")
    bmesh.ops.recalc_face_normals(bm, faces=oben)
    if oben[0].normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=oben)
    bmesh.ops.recalc_face_normals(bm, faces=f2)
    if f2[0].normal.z > 0:
        bmesh.ops.reverse_faces(bm, faces=f2)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("blatt", me)
    bpy.context.scene.collection.objects.link(ob)
    mw.material_geben(ob, material)
    mw.glatt(ob, 80)
    return form(ob, ort=ort, drehung=rz(grad_z) @ rx(grad_kipp))


def pflanze():
    t = [drehteil([(0, 0), (0.2, 0), (0.27, 0.34), (0.29, 0.35), (0.29, 0.4), (0.25, 0.4), (0.24, 0.36), (0, 0.36)], (0, 0, 0), WEISS, "z", 28, 45),
         drehteil([(0, 0.37), (0.25, 0.37), (0, 0.385)], (0, 0, 0), ERDE, "z", 20)]
    for i in range(13):
        a, hoch = i * 137.5, 0.62 + 0.42 * ((i * 5) % 13) / 13
        aus = 0.08 + 0.16 * ((i * 7) % 13) / 13
        p = rz(a) @ Vector((0, aus, hoch))
        t.append(rohr([(0.03 * math.sin(i), 0.03 * math.cos(i), 0.36), tuple(rz(a) @ Vector((0, aus * 0.4, hoch * 0.8))), tuple(p)], 0.011, BLATT, 6, 0.08))
        t.append(blatt(0.4 - 0.1 * (i % 3) / 2, 0.27 - 0.05 * (i % 2), tuple(p), a, 34 - 60 * (hoch - 0.62), (BLATT, LAUB2)[i % 3 == 0]))
    fertig("pflanze", t)


def rauchmelder():
    """Ursprung = Mitte, hängt an der Decke (nach unten offen), Durchmesser 0,56 (überzeichnet, damit man ihn sieht)."""
    t = [drehteil([(0, 0.05), (0.26, 0.05), (0.28, 0.035), (0.28, 0.0), (0.262, -0.012), (0.255, -0.05), (0.225, -0.075), (0.09, -0.09), (0, -0.092)], (0, 0, 0), KUNSTSTOFF, "z", 40, 40)]
    for i in range(20):
        a = 18 * i
        t.append(kiste((0.045, 0.012, 0.03), tuple(rz(a) @ Vector((0, -0.257, -0.03))), DUNKEL, 0.004, 1, rz(a)))
    t += [drehteil([(0.05, 0.055), (0.075, 0.055), (0.07, 0.07), (0.05, 0.07)], (0, 0, 0), GRAU, "z", 24), drehteil([(0, 0.05), (0.2, 0.05), (0.19, 0.075), (0, 0.08)], (0, 0, 0), KUNSTSTOFF, "z", 32),
          drehteil([(0, 0.078), (0.05, 0.078), (0.044, 0.09), (0, 0.092)], (0, 0, 0), ROT, "z", 20)]
    fertig("rauchmelder", t)


def fenster():
    """Fenster in einer 0,36 dicken Wand, Außenseite -y; oben auf Wandhöhe 0,8 abgeschnitten."""
    t = []
    for s in (-1, 1):
        y = s * 0.17
        t += [kiste((1.0, 0.07, 0.07), (0, y, 0.33), KUNSTSTOFF, 0.012, 2), kiste((0.06, 0.06, 0.5), (0, y, 0.57), KUNSTSTOFF, 0.01, 2)]
        for x in (-0.47, 0.47):
            t.append(kiste((0.08, 0.07, 0.52), (x, y, 0.56), KUNSTSTOFF, 0.012, 2))
        t += [kiste((0.88, 0.03, 0.46), (0, s * 0.172, 0.58), FGLAS, 0.004, 1), kiste((1.12, 0.16, 0.035), (0, s * 0.24, 0.285), KUNSTSTOFF, 0.012, 2)]
    fertig("fenster", t)
    t = [kiste((0.86, 0.17, 0.15), (0, -0.29, 0.37), TON, 0.02, 2), kiste((0.8, 0.12, 0.02), (0, -0.29, 0.445), ERDE, 0.004, 1)]
    for i in range(11):
        x = -0.36 + i * 0.072
        t.append(kugel(0.05, (x, -0.29 + 0.03 * (-1) ** i, 0.475), BLATT, (1, 1, 0.8), 8))
        if i % 2 == 0:
            t.append(kugel(0.045, (x + 0.02, -0.31, 0.53 + 0.02 * (i % 3)), (BLUETE, GELB, CREME)[(i // 2) % 3], (1, 1, 0.8), 10))
    fertig("blumenkasten", t)


def deko():
    # Bücherregal an der Wand, Tiefe 0,34
    y, b = WAND - 0.18, 1.3
    t = [kiste((0.04, 0.34, 1.15), (s * b / 2, y, 0.575), EICHE, 0.01, 2) for s in (-1, 1)]
    t += [kiste((b, 0.33, 0.035), (0, y, z), EICHE, 0.008, 2) for z in (0.06, 0.42, 0.78, 1.14)] + [kiste((b, 0.02, 1.1), (0, y + 0.155, 0.58), EICHE, 0.004, 1)]
    farben = (ROT, TUERKIS, CREME, BLAU, DECKE, DUNKEL, ORANGE, NAHT)
    for f, z in enumerate((0.08, 0.44, 0.8)):
        x, i = -b / 2 + 0.05, f * 3
        while x < b / 2 - 0.28 + 0.1 * f - (0.2 if f == 1 else 0):
            d = 0.035 + 0.012 * ((i * 7) % 4)
            ho = 0.22 + 0.02 * ((i * 5) % 4)
            t.append(kiste((d, 0.2, ho), (x + d / 2, y - 0.03, z + ho / 2), farben[(i * 3 + f) % 8], 0.006, 1))
            x += d + 0.004
            i += 1
    t += [kugel(0.09, (0.45, y - 0.03, 0.55), MESSING, seg=18), drehteil([(0, 0), (0.07, 0), (0.09, 0.12), (0, 0.11)], (-0.42, y, 1.16), WEISS, "z", 18)]
    for i in range(7):
        t.append(blatt(0.24, 0.09, (-0.42, y, 1.27), i * 51, 40 - 12 * (i % 2), BLATT))
    t += [drehteil([(0, 0), (0.07, 0), (0.05, 0.03), (0.015, 0.05), (0.015, 0.16), (0, 0.16)], (0.38, y, 1.16), MESSING, "z", 16),
          drehteil([(0.15, 0.14), (0.09, 0.3), (0.085, 0.3), (0.145, 0.14)], (0.38, y, 1.16), CREME, "z", 24, 40), kugel(0.045, (0.38, y, 1.36), LICHT, seg=10)]
    fertig("regal", t)
    # Garderobe mit Bank, Jacken und Schuhen
    y = WAND - 0.03
    t = [kiste((1.35, 0.04, 0.16), (0, y, 1.12), EICHE, 0.012, 2), kiste((1.3, 0.36, 0.05), (0, y - 0.17, 0.4), EICHE, 0.015, 2), polster((1.2, 0.32, 0.07), (0, y - 0.17, 0.455), STOFF, 0.008, 0.03)]
    for s in (-1, 1):
        t += [kiste((0.05, 0.34, 0.38), (s * 0.6, y - 0.17, 0.19), EICHE, 0.01, 2), kiste((0.05, 0.04, 1.2), (s * 0.6, y, 0.6), EICHE, 0.01, 2)]
    for i, m in enumerate((None, ROT, GELB, None)):
        x = -0.48 + i * 0.32
        t += [rohr([(x, y - 0.01, 1.12), (x, y - 0.09, 1.1), (x, y - 0.1, 1.15)], 0.012, MESSING, 8, 0.02), kugel(0.02, (x, y - 0.1, 1.155), MESSING, seg=8)]
        if m:
            t += [polster((0.32, 0.14, 0.52), (x, y - 0.11, 0.83), m, 0.02, 0.06), polster((0.1, 0.12, 0.44), (x - 0.18, y - 0.1, 0.83), m, 0.0, 0.045, ry(8)), polster((0.1, 0.12, 0.44), (x + 0.18, y - 0.1, 0.83), m, 0.0, 0.045, ry(-8))]
    for i, m in enumerate((SCHUH, SCHUH, ROT, ROT, BLAU, BLAU)):
        x = -0.45 + i * 0.13 + 0.07 * (i // 2)
        t += [polster((0.1, 0.24, 0.09), (x, y - 0.19, 0.06), m, 0.006, 0.04), kiste((0.105, 0.25, 0.02), (x, y - 0.19, 0.012), REFLEX, 0.008, 1)]
    fertig("garderobe", t)
    # Hundekorb und Napf
    ring = [(0.36 + 0.09 * math.cos(a), 0.1 + 0.1 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(13)]]
    t = [form(drehteil(ring, (0, 0, 0), KORB, "z", 32, 70), (1.15, 0.9, 1)), form(kugel(0.34, (0, 0, 0), STOFF, (1.15, 0.9, 0.2), 24), ort=(0, 0, 0.09)),
         rohr([(-0.12, 0.03, 0.18), (0.08, -0.05, 0.18)], 0.02, CREME, 8), kugel(0.032, (-0.13, 0.055, 0.18), CREME, seg=8), kugel(0.032, (-0.14, 0.01, 0.18), CREME, seg=8), kugel(0.032, (0.09, -0.02, 0.18), CREME, seg=8), kugel(0.032, (0.09, -0.075, 0.18), CREME, seg=8)]
    fertig("hundekorb", t)
    # Stehlampe
    t = [drehteil([(0, 0), (0.17, 0), (0.16, 0.025), (0.02, 0.04), (0.014, 0.06), (0.014, 1.35), (0, 1.35)], (0, 0, 0), MESSING, "z", 24, 40),
         drehteil([(0.25, 1.25), (0.17, 1.58), (0.162, 1.58), (0.24, 1.25)], (0, 0, 0), CREME, "z", 32, 40), kugel(0.07, (0, 0, 1.4), LICHT, seg=12)]
    fertig("stehlampe", t)


# ------------------------------------------------------------ Garten und Straße
def krone(blobs, saat):
    """Laubkrone aus knubbeligen Ballen; jeder zweite heller, das ergibt Tiefe."""
    t = []
    for i, (x, y, z, r) in enumerate(blobs):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts:
            c = v.co
            w = (math.sin(5.1 * c.x + saat + i) * math.sin(4.7 * c.y + 2 * i) * math.sin(5.3 * c.z + saat) * 0.16
                 + math.sin(11 * c.x + i) * math.sin(12 * c.y + saat) * math.sin(10 * c.z + i) * 0.09)
            v.co = c * (1 + w)
        t.append(form(neu("ballen", bm, LAUB2 if i % 2 else LAUB, 80), (r, r, r * 0.9), (x, y, z)))
    return t


def garten():
    st = [(0, 0), (0.2, 0), (0.13, 0.12), (0.1, 0.4), (0.085, 1.0), (0.05, 1.5), (0, 1.5)]
    fertig("baum1", [drehteil(st, (0, 0, 0), STAMM, "z", 12, 70), rohr([(0, 0, 0.8), (0.2, 0, 1.05), (0.45, 0, 1.5)], 0.045, STAMM, 8, 0.1), rohr([(0, 0, 0.7), (-0.15, 0.1, 1.0), (-0.4, 0.2, 1.4)], 0.04, STAMM, 8, 0.1)]
           + krone([(0, 0, 1.75, 0.68), (0.5, -0.1, 1.6, 0.46), (-0.48, 0.12, 1.55, 0.48), (0.08, -0.45, 1.5, 0.45), (-0.05, 0.45, 1.62, 0.46), (0.25, -0.2, 2.2, 0.46), (-0.25, 0.1, 2.15, 0.42)], 1.0))
    fertig("baum2", [drehteil([(r * 0.85, z * 1.15) for r, z in st], (0, 0, 0), STAMM, "z", 12, 70)]
           + krone([(0, 0, 1.3, 0.55), (0.3, -0.12, 1.65, 0.44), (-0.28, 0.1, 1.75, 0.46), (0.05, -0.12, 2.1, 0.46), (-0.02, 0.05, 2.55, 0.34), (0.02, -0.38, 1.45, 0.36)], 2.7))
    fertig("busch", krone([(0, 0, 0.24, 0.42), (0.34, -0.1, 0.18, 0.3), (-0.3, -0.06, 0.16, 0.3)], 4.0)
           + [kugel(0.04, (x, y, z), BLUETE, seg=8) for x, y, z in ((0.1, -0.35, 0.36), (-0.12, -0.3, 0.45), (0.36, -0.36, 0.25), (-0.36, -0.28, 0.3), (0.0, -0.1, 0.66), (0.25, -0.2, 0.47), (-0.28, 0.0, 0.46))])
    # Bank, 1,5 breit, Lehne hinten (+y)
    t = []
    for i in range(3):
        t.append(kiste((1.5, 0.12, 0.04), (0, -0.15 + i * 0.14, 0.45), HOLZ, 0.012, 2))
        if i < 2:
            t.append(kiste((1.5, 0.035, 0.11), (0, 0.23 + 0.03 * i, 0.62 + i * 0.15), HOLZ, 0.012, 2, rx(-10)))
    for s in (-1, 1):
        t += [rohr([(s * 0.6, -0.2, 0), (s * 0.6, -0.17, 0.42), (s * 0.6, 0.18, 0.42), (s * 0.6, 0.3, 0.86)], 0.025, GUMMI, 8, 0.06), rohr([(s * 0.6, 0.25, 0), (s * 0.6, 0.18, 0.42)], 0.025, GUMMI, 8)]
    fertig("bank", t)


figur()
hund()
rad()
transporter()
auto()
esstisch()
badewanne()
waschmaschine()
schrank()
pflanze()
rauchmelder()
fenster()
deko()
garten()
bpy.ops.object.camera_add(location=(0, -7, 5), rotation=(math.radians(55), 0, 0))  # Pflicht der Werkstatt, im Spiel ungenutzt
mw.kamera(bpy.context.object)
