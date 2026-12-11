/* Nemelio · accueil : branche les scènes 3D (scenes.js) sur la page.
   Tout le texte est déjà dans la page (rendu par outils/construire.py) : ce script ne fait qu'animer.
   Sans WebGL 2, les scènes restent cachées et les images de secours (affiche, photos du jeu) suffisent. */
import { webglDisponible, mouvementReduit } from "./3d/moteur.js";
import { monterAccueil, monterIle, monterVitrine, monterCamp } from "./3d/scenes.js";

const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const N = window.Nemelio || {};
const GL = webglDisponible();
const estMobile = () => matchMedia("(max-width: 760px)").matches;
if (!GL) document.documentElement.classList.add("sans-3d");

function quandProche(el, f, marge = "70% 0px") {
  if (!el) return;
  const io = new IntersectionObserver((e) => { if (e.some((x) => x.isIntersecting)) { io.disconnect(); f(); } }, { rootMargin: marge });
  io.observe(el);
}
const vivante = (scene, vue) => { vue.premiereImage = () => scene.classList.add("vivante"); };
const presser = (liste, choisi) => liste.forEach((b) => b.setAttribute("aria-pressed", String(b === choisi)));
const echec = (scene) => (err) => { console.warn("3D :", err); scene && scene.classList.add("en-panne"); };

/* ------------------------------------------------------------------ ouverture */
const ciel = $('[data-scene="accueil"]');
if (GL && ciel) {
  const demarrer = () => monterAccueil($("canvas", ciel), { mobile: estMobile(), qualite: estMobile() ? .8 : 1 }).then((s) => {
    vivante(ciel, s.vue);
    if (matchMedia("(pointer: fine)").matches) addEventListener("pointermove", (e) => s.viser(e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1), { passive: true });
    const section = ciel.closest(".ciel");
    const suivre = () => { const r = section.getBoundingClientRect(); s.sortie(Math.min(1, Math.max(0, -r.top / r.height))); };
    addEventListener("scroll", suivre, { passive: true }); suivre();
  }).catch(echec(ciel));
  // l'affiche s'affiche d'abord ; la 3D démarre quand la page a fini de charger, sans gêner le premier affichage
  const lancer = () => ("requestIdleCallback" in window ? requestIdleCallback(demarrer, { timeout: 2000 }) : setTimeout(demarrer, 400));
  if (document.readyState === "complete") lancer(); else addEventListener("load", lancer, { once: true });
}

/* ------------------------------------------------------------------ îles de départ */
const sIle = $('[data-scene="ile"]'), boutonsIle = $$("[data-ile]"), photo = $("[data-photo-ile]");
const ALT = { "ile-classique": "L'île classique en jeu : un coffre, des fleurs, un ruisseau et un chêne",
  "ile-sable": "L'île de sable en jeu, de nuit : cactus fleuris, terre cuite et canne à sucre",
  "ile-neige": "L'île enneigée en jeu, de nuit : blocs de glace, neige et sapin" };
let ctrlIle = null;
function choisirIle(b) {
  presser(boutonsIle, b);
  ctrlIle?.choisir(b.dataset.ile).catch(echec(sIle));
  if (!photo) return;
  const p = b.dataset.photo, img = $("img", photo);
  if (!p) { photo.hidden = true; return; }
  photo.hidden = false; photo.classList.add("change");
  setTimeout(() => { img.onload = () => photo.classList.remove("change"); img.src = `/assets/img/jeu/${p}-640.webp`; img.alt = ALT[p] || ""; }, 180);
}
boutonsIle.forEach((b) => b.addEventListener("click", () => choisirIle(b)));
if (GL && sIle) quandProche(sIle, () => {
  ctrlIle = monterIle($("canvas", sIle)); vivante(sIle, ctrlIle.vue);
  const b = boutonsIle.find((x) => x.getAttribute("aria-pressed") === "true") || boutonsIle[0];
  ctrlIle.choisir(b.dataset.ile).catch(echec(sIle));
});

/* ------------------------------------------------------------------ Profondeurs : donjon du jour (bascule à 5 h, heure de Paris) */
function jourDonjon(decalage = 0) {
  const parts = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Paris", weekday: "short", hour: "numeric", hourCycle: "h23" }).formatToParts(new Date());
  const j = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"].indexOf(parts.find((p) => p.type === "weekday").value);
  const h = +parts.find((p) => p.type === "hour").value;
  return (((h < 5 ? j - 1 : j) + decalage) % 7 + 7) % 7;
}
const jours = $$(".semaine li");
if (jours.length) {
  const auj = jours[jourDonjon()], dem = jours[jourDonjon(1)];
  auj.classList.add("aujourdhui-j");
  const carte = $("[data-aujourdhui]");
  if (carte && auj.dataset.aile) {
    $("[data-aile-nom]", carte).textContent = auj.dataset.nom;
    $("[data-aile-accroche]", carte).textContent = auj.dataset.accroche || "";
    carte.style.setProperty("--teinte", auj.style.getPropertyValue("--teinte"));
    $("[data-demain]", carte).textContent = (dem.dataset.nom ? "Demain : " + dem.dataset.nom + " · " : "") + "nouveau tirage chaque matin à 5 h";
  }
}

/* ------------------------------------------------------------------ bestiaire */
const sMob = $('[data-scene="mob"]'), fiche = $("[data-fiche-mob]"), boutonsAile = $$("[data-aile-choix]");
let ctrlMob = null;
function choisirMob(b) {
  presser($$(".mob"), b);
  const teinte = getComputedStyle(b).getPropertyValue("--teinte").trim() || "#B48EE0";
  if (fiche) {
    $("[data-f-nom]", fiche).textContent = b.dataset.nom; $("[data-f-pv]", fiche).textContent = b.dataset.pv;
    $("[data-f-niveau]", fiche).textContent = b.dataset.niveau; $("[data-f-truc]", fiche).textContent = b.dataset.truc;
    fiche.style.setProperty("--teinte", teinte);
    fiche.classList.remove("change"); void fiche.offsetWidth; fiche.classList.add("change");
  }
  sMob?.style.setProperty("--teinte", teinte);
  ctrlMob?.montrer("mob_" + b.dataset.mob).catch(echec(sMob));
}
$$(".mob").forEach((b) => b.addEventListener("click", () => choisirMob(b)));
function choisirAile(b, avecMob = true) {
  presser(boutonsAile, b);
  $$(".niveaux").forEach((n) => { n.hidden = n.dataset.aile !== b.dataset.aileChoix; });
  if (avecMob) { const premier = $(`.niveaux[data-aile="${b.dataset.aileChoix}"] .mob`); if (premier) choisirMob(premier); }
}
boutonsAile.forEach((b) => b.addEventListener("click", () => choisirAile(b)));
// on ouvre le bestiaire sur le monde du jour
const ailleDuJour = jours.length && jours[jourDonjon()].dataset.aile;
const boutonDuJour = boutonsAile.find((b) => b.dataset.aileChoix === ailleDuJour);
if (boutonDuJour) choisirAile(boutonDuJour);
if (GL && sMob) quandProche(sMob, () => {
  ctrlMob = monterVitrine($("canvas", sMob), { ambiance: "profondeurs", couleurs: ["#B48EE0", "#3CC8BE", "#6E5AA0"] }); vivante(sMob, ctrlMob.vue);
  const b = $('.mob[aria-pressed="true"]') || $(".mob"); if (b) ctrlMob.montrer("mob_" + b.dataset.mob).catch(echec(sMob));
});

/* ------------------------------------------------------------------ compagnons */
const sComp = $('[data-scene="compagnon"]'), boutonsComp = $$("[data-compagnon]");
let ctrlComp = null;
function choisirCompagnon(b) {
  presser(boutonsComp, b);
  $$("[data-fiche]").forEach((f) => { f.hidden = f.dataset.fiche !== b.dataset.compagnon; });
  sComp?.style.setProperty("--teinte", b.style.getPropertyValue("--teinte"));
  ctrlComp?.montrer(b.dataset.modele).catch(echec(sComp));
}
boutonsComp.forEach((b) => b.addEventListener("click", () => choisirCompagnon(b)));
$("[data-caresser]")?.addEventListener("click", () => {
  const m = ctrlComp?.modele;
  if (m && !m.jouer("caresse", { puis: "idle", boucle: false })) m.jouer("talent", { puis: "idle", boucle: false });
  if (mouvementReduit.matches || !sComp) return;
  for (let k = 0; k < 7; k++) {
    const c = document.createElement("span"); c.className = "coeurs-volants";
    c.style.left = 42 + Math.random() * 16 + "%"; c.style.top = 40 + Math.random() * 14 + "%";
    c.style.setProperty("--dx", (Math.random() * 80 - 40) + "px"); c.style.animationDelay = k * 70 + "ms";
    sComp.appendChild(c); setTimeout(() => c.remove(), 1700);
  }
});
if (GL && sComp) quandProche(sComp, () => {
  ctrlComp = monterVitrine($("canvas", sComp), { ambiance: "vitrine", tourne: false, hauteurVue: 1.05 }); vivante(sComp, ctrlComp.vue);
  const b = boutonsComp.find((x) => x.getAttribute("aria-pressed") === "true") || boutonsComp[0];
  if (b) ctrlComp.montrer(b.dataset.modele).catch(echec(sComp));
});

/* ------------------------------------------------------------------ le camp : un naufragé parle, la caméra glisse vers lui */
const sCamp = $('[data-scene="camp"]'), boutonsN = $$("[data-naufrage]");
const bulle = $("[data-bulle]"), queue = $("[data-bulle-queue]");
let ctrlCamp = null, auto = true, courant = 0, frappe = null, finParole = null;
const lignes = boutonsN.map(() => -1);
function parler(i, parUtilisateur) {
  courant = i; presser(boutonsN, boutonsN[i]);
  const b = boutonsN[i], bulles = JSON.parse(b.dataset.bulles || "[]");
  if (!bulles.length || !bulle) return;
  lignes[i] = (lignes[i] + 1) % bulles.length;
  const texte = bulles[lignes[i]], nom = b.childNodes[0].textContent;
  $("[data-bulle-nom]", bulle).textContent = nom;
  const vis = $("[data-bulle-texte]", bulle), sr = $("[data-bulle-sr]", bulle);
  sr.textContent = parUtilisateur ? texte : "";
  clearInterval(frappe); clearTimeout(finParole);
  bulle.classList.remove("vu"); queue.classList.remove("vu");
  requestAnimationFrame(() => { bulle.classList.add("vu"); queue.classList.add("vu"); });
  if (mouvementReduit.matches) vis.textContent = texte;
  else { let n = 0; vis.textContent = ""; frappe = setInterval(() => { vis.textContent = texte.slice(0, ++n); if (n >= texte.length) clearInterval(frappe); }, 24); }
  if (ctrlCamp) {
    ctrlCamp.choisir(i);
    const g = ctrlCamp.gens[i];
    if (g) { g.jouer("salut", { puis: "parler", boucle: false }); finParole = setTimeout(() => g.jouer("idle"), 1800 + texte.length * 30); }
  }
}
boutonsN.forEach((b, i) => b.addEventListener("click", () => { auto = false; parler(i, true); }));
if (sCamp && !GL) sCamp.hidden = true;
if (GL && sCamp) quandProche(sCamp, () => {
  monterCamp($("canvas", sCamp), boutonsN.map((b) => b.dataset.modele), { mobile: estMobile() }).then((c) => {
    ctrlCamp = c; vivante(sCamp, c.vue);
    const avant = c.vue.avantRendu;
    c.vue.avantRendu = (t, dt) => {
      avant(t, dt);
      const p = c.tete(courant);
      if (p && bulle) { bulle.style.left = p[0] + "px"; bulle.style.top = p[1] + "px"; queue.style.left = p[0] + "px"; queue.style.top = p[1] + "px"; }
    };
    parler(courant, false);
    if (!mouvementReduit.matches) setInterval(() => { if (auto && c.vue.visible && !document.hidden) parler((courant + 1) % boutonsN.length, false); }, 7000);
  }).catch(echec(sCamp));
});
