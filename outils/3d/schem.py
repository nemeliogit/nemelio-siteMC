"""Lecture d'un schéma WorldEdit (.schem, format Sponge v2 ou v3) vers un Monde de voxels.py."""
import nbt
from voxels import Monde


def lire_schem(chemin):
    racine = nbt.lire(chemin)
    s = racine.get("Schematic", racine)
    largeur, hauteur, longueur = s["Width"], s["Height"], s["Length"]
    blocs = s.get("Blocks", s)
    palette = {v: k for k, v in blocs["Palette"].items()}
    donnees = blocs.get("Data", s.get("BlockData"))
    valeurs, i = [], 0
    while i < len(donnees):
        v = dec = 0
        while True:
            octet = donnees[i]; i += 1
            v |= (octet & 0x7F) << dec; dec += 7
            if not octet & 0x80: break
        valeurs.append(v)
    m = Monde()
    for index, v in enumerate(valeurs):
        nom = palette[v]
        if nom.startswith("minecraft:air"): continue
        y = index // (largeur * longueur); reste = index % (largeur * longueur)
        z = reste // largeur; x = reste % largeur
        m.pose(x, y, z, nom)
    return m, (largeur, hauteur, longueur)
