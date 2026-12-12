/* Nemelio · les scènes 3D du site, montées sur le moteur maison (moteur.js).
   Chaque fonction reçoit un <canvas> et renvoie de quoi piloter la scène depuis la page.
   Les données viennent de /assets/3d/ : scènes en blocs (.nvz = NVX1 compressé en gzip, générées par outils/3d/) et modèles (.json + .png). */
import { Vue, Blocs, Modele, Particules, Nuages, chargerBin, lireNVX, chargerModele, mouvementReduit } from "./moteur.js";

const R3D = "/assets/3d/";
const lisse = (a, b, k) => a + (b - a) * k;
const blocs = async (nom, opts) => new Blocs(lireNVX(await chargerBin(R3D + nom + ".nvz")), opts);
const modele = async (nom, opts) => new Modele(await chargerModele(R3D + "modeles/" + nom), opts);

/* ------------------------------------------------------------------ ouverture : Brise-Voile et l'épave
   mobile : île en haut de l'écran (le texte est dessous) ; sinon île à droite (le texte est à gauche). */
export async function monterAccueil(canvas, { mobile = false, qualite = 1 } = {}) {
  const vue = new Vue(canvas, { ambiance: "crepuscule", ciel: true, fov: mobile ? 38 : 30, qualite });
  const [ile, a, b, c, chouette] = await Promise.all([
    blocs("accueil"), blocs("ilot-a"), blocs("ilot-b"), blocs("ilot-c"),
    modele("chouette_encre", { animation: "plane", echelle: 2.2 / 16 }).catch(() => null),
  ]);
  a.position = [-44, 10, -34]; b.position = [36, -10, 10]; b.echelle = 1.1; c.position = [-34, -16, 20];
  if (mobile) { a.position = [-30, 18, -40]; b.position = [26, -12, 4]; c.position = [-24, -22, 16]; }
  for (const o of [a, b, c, ile]) vue.ajouter(o);
  vue.ajouter(new Nuages({ centre: [0, -38, 0], cellule: 9, hauteur: 3, largeur: 320, profondeur: 280, seuil: .58 }));
  vue.ajouter(new Particules({ nombre: 90, centre: [0, 6, 0], etendue: [60, 1, 60], haut: 26, taille: 46 }));
  const H = ile.taille[1];
  if (chouette) vue.ajouter(chouette);
  const etat = { px: 0, py: 0, cx: 0, cy: 0, sortie: 0 };
  vue.decalage = mobile ? [0, .34] : [.34, -.02];
  vue.avantRendu = (t) => {
    etat.cx = lisse(etat.cx, etat.px, .045); etat.cy = lisse(etat.cy, etat.py, .045);
    const az = .62 + Math.sin(t * .05) * .1 + etat.cx * .12, s = etat.sortie;
    const dist = H * (mobile ? 3.1 : 2.2) * (1 + s * .2), haut = H * (mobile ? .95 : .62) + etat.cy * 6 + s * 26;
    vue.cam.oeil = [Math.sin(az) * dist, haut, Math.cos(az) * dist];
    vue.cam.cible = [0, H * .42 + s * 6 + Math.sin(t * .4) * .25, 0];
    vue.amb.brume = [dist * 1.05, dist * 2.8];   // la brume suit le recul : l'île reste nette, le lointain se fond
    ile.position[1] = Math.sin(t * .5) * .35;
    a.position[1] = (mobile ? 18 : 10) + Math.sin(t * .6 + 1) * .8; b.position[1] = -10 + Math.sin(t * .45 + 2) * .7; c.position[1] = (mobile ? -22 : -16) + Math.sin(t * .7 + 3) * .6;
    if (chouette) {
      const w = t * .28, R = 24;
      chouette.position = [Math.cos(w) * R + 4, H + 8 + Math.sin(w * 2) * 1.6, Math.sin(w) * R];
      chouette.rotation = -w - Math.PI;
    }
  };
  return {
    vue,
    viser(x, y) { etat.px = x; etat.py = y; },
    sortie(p) { etat.sortie = p; if (mouvementReduit.matches) vue.redessiner(); },
  };
}

/* ------------------------------------------------------------------ îles de départ : assemblage bloc par bloc, à faire tourner */
export function monterIle(canvas) {
  const vue = new Vue(canvas, { ambiance: "jour", ciel: false, fov: 26 });
  const etat = { objet: null, debut: 0, rot: .6, vitesse: 0, tire: false, R: 20, cy: 8 };
  vue.avantRendu = (t, dt) => {
    if (!etat.tire) { etat.rot += dt * .22 + etat.vitesse; etat.vitesse *= .94; }
    const o = etat.objet;
    if (o) {
      o.rotation = etat.rot;
      if (etat.debut === null) etat.debut = t;
      o.assemble = mouvementReduit.matches ? 1 : Math.min(1, (t - etat.debut) / 2.6);
    }
    const d = etat.R / Math.tan(vue.fov / 2) * 1.08;
    vue.cam.oeil = [0, etat.cy + d * .42, d * .92]; vue.cam.cible = [0, etat.cy, 0];
  };
  // glisser pour tourner (souris, doigt) ; le défilement vertical reste au navigateur (touch-action: pan-y)
  let x0 = 0, dernier = 0;
  canvas.addEventListener("pointerdown", (e) => { etat.tire = true; x0 = e.clientX; dernier = 0; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", (e) => { if (!etat.tire) return; const dx = e.clientX - x0; x0 = e.clientX; dernier = dx * .012; etat.rot += dernier; vue.redessiner(); });
  const lacher = () => { if (etat.tire) { etat.tire = false; etat.vitesse = dernier * .6; } };
  canvas.addEventListener("pointerup", lacher); canvas.addEventListener("pointercancel", lacher);
  return {
    vue,
    async choisir(nom) {
      const o = await blocs("iles/" + nom, { assemble: 0, chute: 16 });
      if (etat.objet) vue.retirer(etat.objet);
      vue.ajouter(o); etat.objet = o; etat.debut = null;
      const [w, h, p] = o.taille; etat.R = Math.max(Math.hypot(w, p) * .5, h * .62); etat.cy = h * .42;
      vue.redessiner();
    },
  };
}

/* ------------------------------------------------------------------ vitrine : un seul modèle mis en scène (bestiaire, compagnons) */
export function monterVitrine(canvas, { ambiance = "vitrine", couleurs = ["#3CC8BE", "#9DF0E6"], tourne = true, hauteurVue = 1.25 } = {}) {
  const vue = new Vue(canvas, { ambiance, ciel: false, fov: 24 });
  const poussiere = vue.ajouter(new Particules({ nombre: 60, centre: [0, 0, 0], etendue: [5, 1, 5], haut: 4, taille: 26, couleurs }));
  const etat = { m: null, debut: 0, taille: 1, base: 0, rot: 0, procedural: false, demande: 0 };
  vue.avantRendu = (t, dt) => {
    const m = etat.m; if (!m) return;
    if (etat.debut === null) etat.debut = t;
    const e = mouvementReduit.matches ? 1 : Math.min(1, (t - etat.debut) / .9), f = 1 - Math.pow(1 - e, 3);
    m.alpha = f; m.eclat = (1 - f) * .8;
    const bob = etat.procedural ? Math.sin(t * 2.1) * etat.taille * .03 : 0;
    m.position = [0, etat.base - (1 - f) * etat.taille * .25 + bob, 0];
    etat.rot = tourne ? etat.rot + dt * (etat.procedural ? .5 : .18) : Math.sin(t * .4) * .45;
    m.rotation = etat.rot;
    const T = etat.taille, d = T * hauteurVue / Math.tan(vue.fov / 2);
    vue.cam.oeil = [0, T * .62, d]; vue.cam.cible = [0, T * .46, 0];
  };
  return {
    vue,
    get modele() { return etat.m; },
    async montrer(nom, { animation = "idle", echelle = 1 / 16 } = {}) {
      const demande = ++etat.demande;
      const m = await modele(nom, { animation, echelle });
      if (demande !== etat.demande) return null;   // un autre choix est arrivé entre-temps
      if (etat.m) vue.retirer(etat.m);
      const b = m.bornes(), h = (b.max[1] - b.min[1]) * echelle, w = Math.max(b.max[0] - b.min[0], b.max[2] - b.min[2]) * echelle;
      etat.taille = Math.max(h, w * .8, .6); etat.base = -b.min[1] * echelle;
      etat.procedural = !m.j.animations.length; etat.debut = null;
      if (!tourne) etat.rot = 0;
      poussiere.etendue = [etat.taille * 2.2, 1, etat.taille * 2.2]; poussiere.haut = etat.taille * 1.6;
      vue.ajouter(m); etat.m = m; vue.redessiner();
      return m;
    },
  };
}

/* ------------------------------------------------------------------ le camp : les naufragés alignés sur le pont, la caméra glisse vers celui qu'on écoute */
export async function monterCamp(canvas, noms, { mobile = false } = {}) {
  const vue = new Vue(canvas, { ambiance: "crepuscule", ciel: false, fov: mobile ? 34 : 26 });
  const pont = await blocs("camp");
  vue.ajouter(pont);
  const sol = 1 - pont.d.bornes.min[1];   // dessus du plancher (y = 0 dans outils/3d/scene_accueil.py)
  const ecart = 3.4, x0 = -ecart * (noms.length - 1) / 2;
  const gens = await Promise.all(noms.map((n, i) => modele(n, { animation: "idle", position: [x0 + i * ecart, sol, .9 + (i % 2) * .7] }).catch(() => null)));
  gens.forEach((g) => g && vue.ajouter(g));
  // hauteur de chaque tête (Grelot le farfadet est bien plus petit qu'un naufragé)
  const hauts = gens.map((g) => (g ? Math.max(1, g.bornes().max[1] * g.echelle) : 2));
  const etat = { i: 0, cx: x0 };
  vue.avantRendu = (t) => {
    const cible = x0 + etat.i * ecart;
    etat.cx = lisse(etat.cx, cible, mouvementReduit.matches ? 1 : .05);
    const recul = mobile ? 11 : 15;
    vue.cam.oeil = [etat.cx * .85, sol + 2.3, recul]; vue.cam.cible = [etat.cx, sol + 1.55, 0];
    gens.forEach((g, k) => { if (g) g.rotation = Math.atan2(vue.cam.oeil[0] - g.position[0], vue.cam.oeil[2] - g.position[2]) * (k === etat.i ? 1 : .35); });
  };
  return {
    vue, gens,
    choisir(i) { etat.i = i; vue.redessiner(); },
    /** Point au-dessus de la tête du naufragé i, en pixels du canevas. */
    tete(i) { const g = gens[i]; return g ? vue.projeter([g.position[0], g.position[1] + hauts[i] + .25, g.position[2]]) : null; },
  };
}
