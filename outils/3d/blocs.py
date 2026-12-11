"""Matières et formes des blocs pour le moteur 3D du site (aucune texture du jeu : couleurs et motifs dessinés par nous).

Chaque bloc du jeu (nom sans « minecraft: » ni état) est rendu par :
- une matière (couleur, seconde couleur, motif peint par le shader, drapeaux) ;
- une forme : liste de boîtes en 1/16 de bloc, chacune avec sa matière (ou une matière par face).

Les noms « nemelio:… » sont des blocs inventés pour la scène d'accueil (épave de l'Élio, cristaux d'élio).
"""

# ------------------------------------------------------------------ motifs peints par le shader (voir assets/js/3d/moteur.js)
UNI, PLANCHES, BRIQUES, ECORCE, CERNES, FEUILLES, PAVE, MINERAI, SABLE, CRISTAL, TOILE, EAU, HERBE, TERRE, NEIGE, METAL = range(16)

# drapeaux
EMET, TRANSLUCIDE, VAGUE, BRISE, HERBE_COTE, NUAGE, COULEE, PLANTE = 1, 2, 4, 8, 16, 32, 64, 128


def h(c):
    c = c.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


class Matiere:
    def __init__(self, nom, couleur, couleur2=None, motif=UNI, drapeaux=0, bruit=10):
        self.nom, self.c1, self.c2 = nom, h(couleur), h(couleur2 or couleur)
        self.motif, self.drapeaux, self.bruit = motif, drapeaux, bruit


M = {}


def mat(nom, couleur, couleur2=None, motif=UNI, drapeaux=0, bruit=10):
    M[nom] = Matiere(nom, couleur, couleur2, motif, drapeaux, bruit)
    return nom


# ------------------------------------------------------------------ palette (tons du jeu, adoucis vers la charte)
mat("herbe", "#79B24C", "#7A5634", HERBE, HERBE_COTE, 14)
mat("herbe_neige", "#F2F6F7", "#7A5634", NEIGE, HERBE_COTE, 6)
mat("podzol", "#6A4524", "#6E4A2E", TERRE, HERBE_COTE, 12)
mat("terre", "#7A5634", "#5F4127", TERRE, 0, 14)
mat("terre_grossiere", "#6E4E33", "#4E3622", TERRE, 0, 16)
mat("terre_labouree", "#4F3520", "#3B2717", TERRE, 0, 10)
mat("pierre", "#7D7B77", "#6A6864", UNI, 0, 10)
mat("andesite", "#8A8987", "#73726F", SABLE, 0, 12)
mat("andesite_polie", "#8E908E", "#7A7C7A", UNI, 0, 6)
mat("pierre_lisse", "#A3A19D", "#8B8985", UNI, 0, 5)
mat("pave", "#6F6D69", "#4F4D4A", PAVE, 0, 14)
mat("pave_moussu", "#6F6D69", "#557A3C", PAVE, 0, 14)
mat("briques_pierre", "#7A7874", "#5F5D5A", BRIQUES, 0, 8)
mat("socle", "#3A3836", "#232120", PAVE, 0, 18)
mat("gravier", "#867F7A", "#5E5752", SABLE, 0, 22)
mat("sable", "#E2D196", "#CDB97A", SABLE, 0, 10)
mat("gres", "#DCC78C", "#C4AD70", BRIQUES, 0, 6)
mat("gres_rouge", "#B8642D", "#9B5022", BRIQUES, 0, 6)
mat("terre_cuite_orange", "#A3552B", "#8C4723", UNI, 0, 6)
mat("charbon", "#7D7B77", "#262422", MINERAI, 0, 10)
mat("fer", "#7D7B77", "#D9B293", MINERAI, 0, 10)
mat("lapis", "#7D7B77", "#2E5BBF", MINERAI, 0, 10)
mat("chene_planches", "#A27C49", "#86643A", PLANCHES, 0, 8)
mat("chene_ecorce", "#6B5232", "#4F3C24", ECORCE, 0, 10)
mat("chene_cernes", "#A27C49", "#7E5F37", CERNES, 0, 8)
mat("pale_planches", "#DACCB9", "#BFAE98", PLANCHES, 0, 6)
mat("pale_ecorce", "#5C5550", "#46403B", ECORCE, 0, 10)
mat("pale_cernes", "#D6C7B2", "#B9A893", CERNES, 0, 6)
mat("sapin_planches", "#6E4D2F", "#563B23", PLANCHES, 0, 8)
mat("sapin_ecorce", "#3E2C1B", "#2C1F13", ECORCE, 0, 10)
mat("sapin_cernes", "#6E4D2F", "#4F3620", CERNES, 0, 8)
mat("acacia_planches", "#B9632F", "#9A4F23", PLANCHES, 0, 8)
mat("acacia_ecorce", "#6A6259", "#554E47", ECORCE, 0, 10)
mat("acacia_cernes", "#B9632F", "#93502A", CERNES, 0, 8)
mat("feuilles_chene", "#3E7A2C", "#2C5A1F", FEUILLES, BRISE, 22)
mat("feuilles_jungle", "#3C8A29", "#2A651C", FEUILLES, BRISE, 22)
mat("feuilles_sapin", "#2F5C37", "#203F26", FEUILLES, BRISE, 22)
mat("feuilles_pales", "#8E9C84", "#6F7C67", FEUILLES, BRISE, 18)
mat("feuilles_acacia", "#5E8A2C", "#42651D", FEUILLES, BRISE, 22)
mat("eau", "#3D8FD1", "#7CC3F0", EAU, TRANSLUCIDE | VAGUE, 6)
mat("lave", "#E8701F", "#FFC24A", EAU, EMET | COULEE, 10)
mat("neige", "#F4F7F8", "#DDE6EA", NEIGE, 0, 5)
mat("glace", "#A9CBF5", "#D8E8FB", CRISTAL, TRANSLUCIDE, 6)
mat("glace_tassee", "#8DB4EB", "#AFCBF2", CRISTAL, 0, 6)
mat("glace_bleue", "#73A6EE", "#9CC1F4", CRISTAL, 0, 6)
mat("paille", "#C9A23A", "#9E7C23", ECORCE, 0, 10)
mat("citrouille", "#D9822A", "#B5651B", ECORCE, 0, 8)
mat("citrouille_lanterne", "#F4A63C", "#FFE08A", ECORCE, EMET, 8)
mat("melon", "#6E9E2E", "#4F7A1E", ECORCE, 0, 10)
mat("cactus", "#4F8030", "#3A6322", ECORCE, PLANTE, 10)
mat("coffre", "#A2722E", "#7A5220", PLANCHES, 0, 8)
mat("tonneau", "#7A5633", "#5A3E23", PLANCHES, 0, 8)
mat("etabli", "#9A6A3A", "#6E4A28", PLANCHES, 0, 8)
mat("haut_fourneau", "#5E5E5C", "#3E3E3C", BRIQUES, 0, 8)
mat("fer_metal", "#B9BCC0", "#8A8F94", METAL, 0, 6)
mat("tapis_rouge", "#A32823", "#851F1B", TOILE, 0, 6)
mat("briques", "#975D4A", "#7A4636", BRIQUES, 0, 8)
mat("tige_verte", "#4E8A2E", "#3A6B22", UNI, PLANTE, 10)
mat("herbe_touffe", "#6DA845", "#4F8A30", UNI, PLANTE | BRISE, 14)
mat("fougere", "#4F8A38", "#3A6B28", UNI, PLANTE | BRISE, 12)
mat("buisson_mort", "#8A6A3E", "#6B5030", UNI, PLANTE, 10)
mat("ble", "#D9B44A", "#B8932E", UNI, PLANTE | BRISE, 12)
mat("canne", "#8DC260", "#6E9E48", ECORCE, PLANTE, 8)
mat("fleur_rouge", "#D23A2E", "#A82820", UNI, PLANTE, 6)
mat("fleur_rose", "#EFA2C0", "#D07BA0", UNI, PLANTE, 6)
mat("fleur_jaune", "#F4D23A", "#D9B21E", UNI, PLANTE, 6)
mat("fleur_bleue", "#5AB4E8", "#3A90C8", UNI, PLANTE, 6)
mat("fleur_blanche", "#F2EFE6", "#D7D2C4", UNI, PLANTE, 6)
mat("fleur_violette", "#B27AD8", "#8E58B8", UNI, PLANTE, 6)
mat("champi_rouge", "#C8352E", "#F2EFE6", UNI, PLANTE, 6)
mat("champi_brun", "#9A7350", "#7A5638", UNI, PLANTE, 6)
mat("nenuphar", "#2F7A2C", "#24611F", FEUILLES, PLANTE, 12)
mat("toile_araignee", "#E6E6E6", "#E6E6E6", UNI, PLANTE | TRANSLUCIDE, 0)
mat("torche_bois", "#7A5633", "#5A3E23", UNI, 0, 6)
mat("flamme", "#FFD25A", "#FFF2B0", UNI, EMET, 4)
mat("flamme_ame", "#6FE7F2", "#C8FBFF", UNI, EMET, 4)
mat("flamme_redstone", "#FF4A3A", "#FFB0A0", UNI, EMET, 4)
mat("rail", "#8A8F94", "#6B4A2E", METAL, 0, 6)
mat("pot", "#8C4B30", "#6E3A24", UNI, 0, 8)
mat("lueur_luciole", "#E8F27A", "#FFFFD0", UNI, EMET | PLANTE, 4)
mat("fleur_cactus", "#F08AB0", "#D06890", UNI, PLANTE, 6)

# Blocs inventés pour la scène de l'Élio (charte 7.6)
mat("coque", "#4A3524", "#3A2A1E", PLANCHES, 0, 10)
mat("coque_claire", "#5E4632", "#4A3524", PLANCHES, 0, 10)
mat("pont", "#8C6B4A", "#74573A", PLANCHES, 0, 8)
mat("toile_voile", "#EDE3CC", "#D6C6A2", TOILE, BRISE, 8)
mat("toile_ombre", "#D6C6A2", "#A8936B", TOILE, BRISE, 8)
mat("laiton", "#C48D3F", "#F2CB7E", METAL, 0, 6)
mat("corde", "#9C7A45", "#7A5E33", ECORCE, 0, 10)
mat("ronce", "#2F4527", "#22331C", FEUILLES, BRISE, 22)
mat("ronce_claire", "#557A3C", "#3E5C2C", FEUILLES, BRISE, 22)
mat("baie", "#8E2B3F", "#B23A52", UNI, 0, 8)
mat("elio", "#3CC8BE", "#9DF0E6", CRISTAL, EMET, 8)
mat("elio_sombre", "#1C7C83", "#3CC8BE", CRISTAL, EMET, 8)
mat("lanterne", "#F2CB7E", "#FFF1C2", METAL, EMET, 4)
mat("nuage", "#FFFFFF", "#E8EEF4", UNI, NUAGE, 0)
mat("amethyste", "#9A6ACB", "#C9A2F0", CRISTAL, 0, 8)
mat("amethyste_eclat", "#B48EE0", "#E4D0FA", CRISTAL, EMET, 6)
mat("pierre_noire", "#2E2A2E", "#221F22", PAVE, 0, 14)
mat("magma", "#8A2E14", "#F2702A", PAVE, EMET, 12)
mat("bibliotheque", "#6E4D2F", "#2E5B8A", PLANCHES, 0, 8)
mat("pierre_sombre", "#4A4B52", "#393A40", PAVE, 0, 12)

# ------------------------------------------------------------------ formes (boîtes en 1/16 de bloc)
P = 16


def boite(x0, y0, z0, x1, y1, z1, m):
    """m : nom de matière, ou dict {direction: matière, 'reste': matière}. Directions : +x -x +y -y +z -z."""
    return (x0, y0, z0, x1, y1, z1, m)


def plein(m):
    return [boite(0, 0, 0, P, P, P, m)]


def rondin(ecorce, cernes, axe="y"):
    faces = {"reste": ecorce}
    if axe == "y": faces.update({"+y": cernes, "-y": cernes})
    if axe == "x": faces.update({"+x": cernes, "-x": cernes})
    if axe == "z": faces.update({"+z": cernes, "-z": cernes})
    return [boite(0, 0, 0, P, P, P, faces)]


def dalle(m, etat):
    t = etat.get("type", "bottom")
    if t == "double": return plein(m)
    if t == "top": return [boite(0, 8, 0, P, P, P, m)]
    return [boite(0, 0, 0, P, 8, P, m)]


def escalier(m, etat):
    haut = etat.get("half") == "top"
    base = boite(0, 8, 0, P, P, P, m) if haut else boite(0, 0, 0, P, 8, P, m)
    y0, y1 = (0, 8) if haut else (8, 16)
    f = etat.get("facing", "north")
    marche = {"north": (0, y0, 0, P, y1, 8), "south": (0, y0, 8, P, y1, P),
              "east": (8, y0, 0, P, y1, P), "west": (0, y0, 0, 8, y1, P)}[f]
    return [base, boite(*marche, m)]


def barriere(m, etat, poteau=4, haut=16, epais=2):
    a, b = 8 - poteau // 2, 8 + poteau // 2
    r = [boite(a, 0, a, b, haut, b, m)]
    for cote, (x0, z0, x1, z1) in {"north": (7, 0, 9, a), "south": (7, b, 9, P), "east": (b, 7, P, 9), "west": (0, 7, a, 9)}.items():
        v = etat.get(cote, "false")
        if v not in ("false", "none"):
            hh = 14 if v != "low" else 12
            r.append(boite(x0, 12 - epais, z0, x1, 12, z1, m) if epais == 2 else boite(x0, 0, z0, x1, hh, z1, m))
            if epais == 2: r.append(boite(x0, 6, z0, x1, 8, z1, m))
    return r


def muret(m, etat):
    r = [boite(4, 0, 4, 12, 16, 12, m)]
    for cote, (x0, z0, x1, z1) in {"north": (5, 0, 11, 4), "south": (5, 12, 11, 16), "east": (12, 5, 16, 11), "west": (0, 5, 4, 11)}.items():
        v = etat.get(cote, "none")
        if v != "none": r.append(boite(x0, 0, z0, x1, 14 if v == "low" else 16, z1, m))
    return r


def touffes(m, hauteur=8, n=3, graine=0):
    pos = [(3, 4), (9, 10), (11, 3), (5, 11), (8, 7)][:n]
    return [boite(x, 0, z, x + 2, hauteur - (i * 2) % 4, z + 2, m) for i, (x, z) in enumerate(pos)]


def fleur(tete, tige="tige_verte", h=10):
    return [boite(7, 0, 7, 9, h - 3, 9, tige), boite(6, h - 3, 6, 10, h, 10, tete)]


def torche_murale(flamme, etat):
    f = etat.get("facing", "north")
    dx, dz = {"north": (0, 5), "south": (0, -5), "east": (-5, 0), "west": (5, 0)}[f]
    return [boite(7 + dx, 3, 7 + dz, 9 + dx, 11, 9 + dz, "torche_bois"), boite(7 + dx, 11, 7 + dz, 9 + dx, 13, 9 + dz, flamme)]


def contre_mur(m, etat, epais=1):
    f = etat.get("facing", "north")
    return [{"north": boite(0, 0, 16 - epais, P, P, P, m), "south": boite(0, 0, 0, P, P, epais, m),
             "east": boite(0, 0, 0, epais, P, P, m), "west": boite(16 - epais, 0, 0, P, P, P, m)}[f]]


def trappe(m, etat):
    if etat.get("open") == "true": return contre_mur(m, etat, 3)
    return [boite(0, 13, 0, P, P, P, m)] if etat.get("half") == "top" else [boite(0, 0, 0, P, 3, P, m)]


def bouton(m, etat):
    face, f = etat.get("face", "wall"), etat.get("facing", "north")
    if face == "floor": return [boite(5, 0, 6, 11, 2, 10, m)]
    if face == "ceiling": return [boite(5, 14, 6, 11, 16, 10, m)]
    return [{"north": boite(5, 6, 14, 11, 10, 16, m), "south": boite(5, 6, 0, 11, 10, 2, m),
             "east": boite(0, 6, 5, 2, 10, 11, m), "west": boite(14, 6, 5, 16, 10, 11, m)}[f]]


ESSENCES = {"oak": "chene", "pale_oak": "pale", "spruce": "sapin", "acacia": "acacia", "jungle": "chene", "birch": "pale", "dark_oak": "sapin"}
FEUILLES_ESS = {"oak": "feuilles_chene", "jungle": "feuilles_jungle", "spruce": "feuilles_sapin", "pale_oak": "feuilles_pales", "acacia": "feuilles_acacia", "birch": "feuilles_chene"}


def forme(nom, etat):
    """Renvoie la liste des boîtes d'un bloc, ou None (air, ou bloc ignoré)."""
    n = nom.split(":", 1)[1] if ":" in nom else nom
    simples = {
        "grass_block": "herbe", "dirt": "terre", "coarse_dirt": "terre_grossiere", "podzol": "podzol", "stone": "pierre",
        "andesite": "andesite", "polished_andesite": "andesite_polie", "cobblestone": "pave", "mossy_cobblestone": "pave_moussu",
        "infested_cobblestone": "pave", "infested_chiseled_stone_bricks": "briques_pierre", "bedrock": "socle", "gravel": "gravier",
        "sand": "sable", "sandstone": "gres", "cut_sandstone": "gres", "chiseled_sandstone": "gres", "red_sandstone": "gres_rouge",
        "orange_terracotta": "terre_cuite_orange", "coal_ore": "charbon", "iron_ore": "fer", "lapis_ore": "lapis",
        "snow_block": "neige", "ice": "glace", "packed_ice": "glace_tassee", "blue_ice": "glace_bleue",
        "crafting_table": "etabli", "blast_furnace": "haut_fourneau", "barrel": "tonneau", "melon": "melon",
        "carved_pumpkin": "citrouille", "pumpkin": "citrouille", "jack_o_lantern": "citrouille_lanterne", "bricks": "briques",
        "stone_bricks": "briques_pierre", "amethyst_block": "amethyste", "blackstone": "pierre_noire", "magma_block": "magma",
        "bookshelf": "bibliotheque", "deepslate": "pierre_sombre", "cobbled_deepslate": "pierre_sombre",
    }
    if n in ("air", "cave_air", "void_air", "structure_void", "barrier", "light"): return None
    if n in simples:
        m = simples[n]
        if n == "grass_block" and etat.get("snowy") == "true": m = "herbe_neige"
        return plein(m)
    if n == "farmland": return [boite(0, 0, 0, P, 15, P, "terre_labouree")]
    if n == "hay_block": return rondin("paille", "paille", etat.get("axis", "y"))
    if n.endswith("_planks"): return plein(ESSENCES.get(n[:-7], "chene") + "_planches")
    for suff in ("_log", "_wood"):
        if n.endswith(suff):
            e = ESSENCES.get(n[: -len(suff)], "chene")
            return rondin(e + "_ecorce", e + "_cernes" if suff == "_log" else e + "_ecorce", etat.get("axis", "y"))
    if n.endswith("_leaves"): return plein(FEUILLES_ESS.get(n[:-7], "feuilles_chene"))
    if n.endswith("_slab"):
        base = n[:-5]
        m = {"pale_oak": "pale_planches", "oak": "chene_planches", "spruce": "sapin_planches", "acacia": "acacia_planches",
             "cobblestone": "pave", "stone": "pierre_lisse", "smooth_stone": "pierre_lisse", "brick": "briques",
             "cut_red_sandstone": "gres_rouge", "red_sandstone": "gres_rouge", "sandstone": "gres"}.get(base, "pierre")
        return dalle(m, etat)
    if n.endswith("_stairs"):
        base = n[:-7]
        m = {"pale_oak": "pale_planches", "oak": "chene_planches", "spruce": "sapin_planches", "acacia": "acacia_planches",
             "cobblestone": "pave", "stone": "pierre"}.get(base, "pierre")
        return escalier(m, etat)
    if n.endswith("_fence"):
        e = ESSENCES.get(n[:-6], "chene")
        return barriere(e + "_planches", etat)
    if n.endswith("_wall") and "torch" not in n and "sign" not in n:
        m = {"cobblestone": "pave", "mossy_cobblestone": "pave_moussu", "red_sandstone": "gres_rouge"}.get(n[:-5], "pave")
        return muret(m, etat)
    if n == "iron_bars": return barriere("fer_metal", etat, poteau=2, epais=16)
    if n.endswith("_trapdoor"): return trappe(ESSENCES.get(n[:-9], "chene") + "_planches", etat)
    if n.endswith("_button"): return bouton("pierre" if n.startswith("stone") else ESSENCES.get(n[:-7], "chene") + "_planches", etat)
    if n == "ladder": return contre_mur("chene_planches", etat, 1)
    if n in ("wall_torch", "soul_wall_torch", "redstone_wall_torch"):
        return torche_murale({"wall_torch": "flamme", "soul_wall_torch": "flamme_ame", "redstone_wall_torch": "flamme_redstone"}[n], etat)
    if n in ("torch", "soul_torch", "redstone_torch"):
        fl = {"torch": "flamme", "soul_torch": "flamme_ame", "redstone_torch": "flamme_redstone"}[n]
        return [boite(7, 0, 7, 9, 8, 9, "torche_bois"), boite(7, 8, 7, 9, 10, 9, fl)]
    if n == "lantern": return [boite(5, 0, 5, 11, 7, 11, "lanterne"), boite(6, 7, 6, 10, 9, 10, "fer_metal")]
    if n == "chest": return [boite(1, 0, 1, 15, 14, 15, "coffre"), boite(7, 7, 0, 9, 11, 1, "fer_metal")]
    if n.endswith("_carpet"): return [boite(0, 0, 0, P, 1, P, "tapis_rouge")]
    if n in ("rail", "detector_rail", "powered_rail"): return [boite(0, 0, 0, P, 1, P, "rail")]
    if n == "lily_pad": return [boite(1, 0, 1, 15, 1, 15, "nenuphar")]
    if n.endswith("_sign"): return [boite(7, 0, 7, 9, 9, 9, "chene_ecorce"), boite(1, 8, 7, 15, 16, 9, ESSENCES.get(n[:-5], "chene") + "_planches")]
    if n.startswith("potted_"): return [boite(5, 0, 5, 11, 6, 11, "pot"), boite(7, 6, 7, 9, 12, 9, "tige_verte"), boite(5, 10, 5, 11, 14, 11, "feuilles_chene")]
    if n == "snow":
        couches = int(etat.get("layers", "1"))
        return [boite(0, 0, 0, P, 2 * couches, P, "neige")]
    if n == "water":
        niv = int(etat.get("level", "0"))
        hh = 14 if niv == 0 else max(2, 14 - niv * 2) if niv < 8 else 16
        return [boite(0, 0, 0, P, hh, P, "eau")]
    if n == "lava": return [boite(0, 0, 0, P, 14, P, "lave")]
    if n == "cactus": return [boite(1, 0, 1, 15, 16, 15, "cactus")]
    if n == "cactus_flower": return [boite(4, 0, 4, 12, 4, 12, "fleur_cactus")]
    if n == "sugar_cane": return [boite(3, 0, 3, 5, 16, 5, "canne"), boite(10, 0, 4, 12, 16, 6, "canne"), boite(6, 0, 10, 8, 16, 12, "canne")]
    if n in ("short_grass", "grass"): return touffes("herbe_touffe", 7)
    if n == "tall_grass": return touffes("herbe_touffe", 16 if etat.get("half") == "lower" else 10, 4)
    if n in ("fern", "large_fern"): return touffes("fougere", 8, 4)
    if n == "dead_bush": return touffes("buisson_mort", 9, 3)
    if n == "firefly_bush": return touffes("fougere", 10, 4) + [boite(8, 11, 4, 9, 12, 5, "lueur_luciole"), boite(4, 9, 10, 5, 10, 11, "lueur_luciole")]
    if n == "wheat": return touffes("ble", 4 + 2 * int(etat.get("age", "7")) // 2 + 4, 5)
    if n in ("carrots", "potatoes"): return touffes("tige_verte", 3 + int(etat.get("age", "0")), 5)
    if n in ("pumpkin_stem", "melon_stem", "attached_pumpkin_stem"): return [boite(7, 0, 7, 9, 10, 9, "tige_verte")]
    fleurs = {"poppy": "fleur_rouge", "red_tulip": "fleur_rouge", "rose_bush": "fleur_rouge", "pink_tulip": "fleur_rose",
              "dandelion": "fleur_jaune", "blue_orchid": "fleur_bleue", "azure_bluet": "fleur_blanche", "oxeye_daisy": "fleur_blanche",
              "allium": "fleur_violette"}
    if n in fleurs:
        if n == "rose_bush":
            return touffes("fougere", 14, 4) if etat.get("half") == "lower" else fleur("fleur_rouge", "fougere", 9)
        return fleur(fleurs[n])
    if n == "red_mushroom": return [boite(7, 0, 7, 9, 4, 9, "fleur_blanche"), boite(5, 4, 5, 11, 7, 11, "champi_rouge")]
    if n == "brown_mushroom": return [boite(7, 0, 7, 9, 3, 9, "fleur_blanche"), boite(5, 3, 5, 11, 5, 11, "champi_brun")]
    if n == "cobweb": return None
    # ---- blocs inventés pour la scène
    if n in ("coque", "coque_claire", "pont", "toile_voile", "toile_ombre", "laiton", "ronce", "ronce_claire", "elio",
             "elio_sombre", "amethyste", "nuage"):
        return plein(n)
    if n == "corde": return [boite(7, 0, 7, 9, 16, 9, "corde")]
    if n == "racine": return [boite(7, 0, 7, 9, 16, 9, "ronce"), boite(5, 4, 8, 7, 9, 10, "ronce_claire")]
    if n == "garde_corps_x": return [boite(0, 0, 7, 16, 2, 9, "coque_claire"), boite(0, 9, 7, 16, 11, 9, "coque_claire"), boite(7, 2, 7, 9, 9, 9, "coque_claire")]
    if n == "garde_corps_z": return [boite(7, 0, 0, 9, 2, 16, "coque_claire"), boite(7, 9, 0, 9, 11, 16, "coque_claire"), boite(7, 2, 7, 9, 9, 9, "coque_claire")]
    if n == "hublot": return [boite(0, 0, 0, 16, 16, 16, {"reste": "coque", "+z": "elio_sombre", "-z": "elio_sombre"})]
    if n == "mat_couche_x": return [boite(0, 4, 4, 16, 12, 12, "coque_claire")]
    if n == "mat_couche_z": return [boite(4, 4, 0, 12, 12, 16, "coque_claire")]
    if n == "corde_x": return [boite(0, 7, 7, 16, 9, 9, "corde")]
    if n == "corde_z": return [boite(7, 7, 0, 9, 9, 16, "corde")]
    if n == "baie": return [boite(6, 0, 6, 10, 4, 10, "baie")]
    if n == "eclat_elio": return [boite(6, 0, 6, 10, 9, 10, "elio"), boite(4, 0, 8, 7, 5, 11, "elio_sombre"), boite(9, 0, 4, 12, 6, 7, "elio")]
    if n == "eclat_amethyste": return [boite(6, 0, 6, 10, 10, 10, "amethyste_eclat"), boite(3, 0, 8, 6, 5, 11, "amethyste_eclat")]
    if n == "mat": return [boite(4, 0, 4, 12, 16, 12, "coque_claire")]
    if n == "vergue": return [boite(0, 6, 6, 16, 10, 10, "coque_claire")]
    if n == "lanterne_elio": return [boite(5, 2, 5, 11, 9, 11, "elio"), boite(4, 9, 4, 12, 11, 12, "laiton"), boite(4, 0, 4, 12, 2, 12, "laiton")]
    if n == "toile_fine_x": return [boite(0, 0, 7, 16, 16, 9, "toile_voile")]
    if n == "toile_fine_z": return [boite(7, 0, 0, 9, 16, 16, "toile_voile")]
    if n == "lanterne": return [boite(5, 0, 5, 11, 7, 11, "lanterne"), boite(6, 7, 6, 10, 9, 10, "fer_metal")]
    return "inconnu"


def lire_etat(nom_complet):
    """minecraft:oak_fence[east=true,...] -> ("minecraft:oak_fence", {"east": "true", ...})"""
    if "[" not in nom_complet: return nom_complet, {}
    nom, reste = nom_complet.split("[", 1)
    etat = dict(p.split("=", 1) for p in reste.rstrip("]").split(",") if "=" in p)
    return nom, etat
