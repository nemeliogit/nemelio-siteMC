/* Fabrique les affiches de secours (images affichées avant la 3D ou sans WebGL) et l'image de partage.
   Usage, depuis la racine du site, avec un petit serveur local lancé :  python3 -m http.server 8642
     node outils/affiches/generer.js http://localhost:8642
   Il faut Node et Playwright (npm i playwright) ; Pillow (python3 -m pip install pillow) convertit en WebP. */
const { chromium } = require("playwright");
const { execFileSync } = require("child_process");
const path = require("path");
const base = process.argv[2] || "http://localhost:8642";
const SORTIE = path.join(__dirname, "..", "..", "assets", "img", "affiches");
const travaux = [
  // [scène, largeur, hauteur, échelle, nom, fond transparent, format] ; l'image de partage va dans assets/img/partage-v2.jpg
  ["accueil", 1600, 900, 1, "accueil-1600"], ["accueil", 1000, 563, 1, "accueil-1000"], ["accueil", 1600, 900, 1.5, "accueil-2400"],
  ["accueil-mobile", 360, 780, 1.5, "accueil-tel-540"], ["accueil-mobile", 360, 780, 2, "accueil-tel-720"], ["accueil-mobile", 360, 780, 3, "accueil-tel-1080"],
  ["ilot-a", 320, 400, 2, "ilot-a", true], ["ilot-b", 260, 330, 2, "ilot-b", true], ["ilot-c", 220, 300, 2, "ilot-c", true],
  ["partage", 1200, 630, 1, "../partage-v2", false, "jpg"],
];
(async () => {
  const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  for (const [scene, w, h, dpr, nom, transparent, format] of travaux) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dpr });
    await p.goto(`${base}/outils/affiches/affiche.html?scene=${scene}`);
    await p.waitForFunction(() => document.title === "pret", null, { timeout: 60000 });
    const png = path.join(SORTIE, nom + ".png");
    await p.screenshot({ path: png, omitBackground: !!transparent });
    if (format === "jpg") {
      execFileSync("python3", ["-c", "import sys,os;from PIL import Image;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2],quality=86,optimize=True,progressive=True);os.remove(sys.argv[1])", png, png.replace(/\.png$/, ".jpg")]);
    } else if (format !== "png") {
      execFileSync("python3", ["-c", "import sys;from PIL import Image;im=Image.open(sys.argv[1]);im.save(sys.argv[2],quality=int(sys.argv[3]),method=6);import os;os.remove(sys.argv[1])", png, png.replace(/\.png$/, ".webp"), transparent ? "88" : "80"]);
    }
    console.log("écrit", nom); await p.close();
  }
  await b.close();
})();
