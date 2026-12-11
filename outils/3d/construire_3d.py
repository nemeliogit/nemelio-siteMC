"""Régénère toute la 3D du site (rien à installer d'autre que PyYAML pour les mobs).

    python outils/3d/construire_3d.py [chemin du dépôt nemelio-skyblock]

- Îles de départ : sources/3d/iles/*.schem (builds du serveur, copiés depuis nemelio-skyblock/schematics)
  -> assets/3d/iles/<nom>.nvz, assemblées bloc par bloc sur la page (ordre « couches »).
- Scène d'accueil et îlots : dessinés par outils/3d/scene_accueil.py -> assets/3d/accueil.nvz, ilot-*.nvz.
- Avec le dépôt nemelio-skyblock : modèles animés (modeles/bettermodel/*.bbmodel) et mobs du bestiaire
  (config du plugin + pack) -> assets/3d/modeles/.
"""
import os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", ".."))
sys.path.insert(0, ICI)
import schem, voxels

def iles():
    src = os.path.join(RACINE, "sources", "3d", "iles"); dst = os.path.join(RACINE, "assets", "3d", "iles")
    os.makedirs(dst, exist_ok=True)
    for f in sorted(os.listdir(src)):
        if f.endswith(".schem"):
            monde, _ = schem.lire_schem(os.path.join(src, f))
            print("île", f, "repères isolés enlevés :", monde.garder_principal())
            print("île", f, voxels.ecrire(os.path.join(dst, f[:-6] + ".nvz"), monde))

if __name__ == "__main__":
    iles()
    subprocess.run([sys.executable, os.path.join(ICI, "scene_accueil.py")], check=True)
    if len(sys.argv) > 1:
        sky = sys.argv[1]
        subprocess.run([sys.executable, os.path.join(ICI, "modeles.py"), os.path.join(sky, "modeles", "bettermodel")], check=True)
        subprocess.run([sys.executable, os.path.join(ICI, "mobs.py"), sky], check=True)
    else:
        print("(modèles et mobs non régénérés : donner le chemin du dépôt nemelio-skyblock)")
